"""
Vietnamese text normalization for Vexere Social Listening.

Usage:
    py normalize_vietnamese.py --test
    py normalize_vietnamese.py --preview
    py normalize_vietnamese.py
    py normalize_vietnamese.py --force

Default: process rows where normalized_content IS NULL.
--force: recompute all rows after changing normalization rules.
"""

import argparse
import logging
import os
import re
import sys
import unicodedata
from collections import Counter
from typing import Dict, Tuple

import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5433"),
    "database": os.getenv("DB_NAME", "vexere"),
    "user": os.getenv("POSTGRES_USER"),
    "password": os.getenv("POSTGRES_PASSWORD"),
}

LOG_FILE = "normalize_vietnamese.log"

# Conservative dictionary: ambiguous abbreviations such as "tk", "sp",
# "m", and context-dependent misspellings are intentionally excluded.
SLANG_MAP: Dict[str, str] = {
    "ko": "không",
    "kh": "không",
    "khum": "không",
    "hong": "không",
    "hông": "không",
    "k": "không",
    "dc": "được",
    "đc": "được",
    "mik": "mình",
    "mk": "mình",
    "mn": "mọi người",
    "ntn": "như thế nào",
    "ib": "nhắn tin",
}

def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

def _build_slang_pattern(slang_map: Dict[str, str]) -> re.Pattern:
    alternatives = sorted(slang_map.keys(), key=len, reverse=True)
    pattern = r"(?<!\w)(" + "|".join(
        re.escape(word) for word in alternatives
    ) + r")(?!\w)"
    return re.compile(pattern, flags=re.IGNORECASE | re.UNICODE)

SLANG_PATTERN = _build_slang_pattern(SLANG_MAP)

def normalize_text(text: str) -> Tuple[str, Counter]:
    """Normalize a review while preserving emoji, emoticons, punctuation and negation."""
    if text is None:
        return "", Counter()

    text = unicodedata.normalize("NFC", str(text))
    text = re.sub(r"\s+", " ", text).strip()
    text = text.lower()
    replacements = Counter()

    def replace_token(match: re.Match) -> str:
        key = match.group(1).lower()
        replacements[key] += 1
        return SLANG_MAP[key]

    text = SLANG_PATTERN.sub(replace_token, text)
    text = re.sub(r"\s+", " ", text).strip()
    return text, replacements

def run_tests() -> None:
    test_cases = [
        ("mik không đăng nhập dc", "mình không đăng nhập được"),
        ("app này ko tốt", "app này không tốt"),
        ("k nhận dc otp", "không nhận được otp"),
        ("không hoàn tiền 😭", "không hoàn tiền 😭"),
        ("dịch vụ quá tệ 😡!!!", "dịch vụ quá tệ 😡!!!"),
        ("Rất hài lòng :))", "rất hài lòng :))"),
        ("tk bị trừ tiền", "tk bị trừ tiền"),
        ("không thể đổi vé???", "không thể đổi vé???"),
        ("  mik   đặt vé  ", "mình đặt vé"),
        ("kooooo", "kooooo"),
    ]

    failed = 0
    for source, expected in test_cases:
        actual, _ = normalize_text(source)
        if actual != expected:
            failed += 1
            print(f"FAIL: {source!r}")
            print(f"  expected: {expected!r}")
            print(f"  actual:   {actual!r}")

    if failed:
        raise SystemExit(f"{failed}/{len(test_cases)} tests failed.")
    print(f"All {len(test_cases)} normalization tests passed.")

def validate_db_config() -> None:
    missing = [
        key for key in ("user", "password", "database")
        if not DB_CONFIG.get(key)
    ]
    if missing:
        raise RuntimeError(
            "Missing .env configuration: POSTGRES_USER, "
            "POSTGRES_PASSWORD, and DB_NAME must be set."
        )

def process_database(preview: bool = False, force: bool = False) -> None:
    validate_db_config()
    conn = psycopg2.connect(**DB_CONFIG)
    replacements_total = Counter()
    rows_processed = 0
    rows_changed = 0
    samples = []

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    ALTER TABLE processed.social_posts
                    ADD COLUMN IF NOT EXISTS normalized_content TEXT;
                """)

                if force:
                    cursor.execute("""
                        SELECT raw_id, cleaned_content
                        FROM processed.social_posts
                        ORDER BY raw_id;
                    """)
                else:
                    cursor.execute("""
                        SELECT raw_id, cleaned_content
                        FROM processed.social_posts
                        WHERE normalized_content IS NULL
                        ORDER BY raw_id;
                    """)

                rows = cursor.fetchall()

                for raw_id, cleaned_content in rows:
                    normalized, replacements = normalize_text(cleaned_content)
                    rows_processed += 1
                    replacements_total.update(replacements)

                    if normalized != (cleaned_content or ""):
                        rows_changed += 1

                    if len(samples) < 10:
                        samples.append((raw_id, cleaned_content, normalized))

                    if not preview:
                        cursor.execute("""
                            UPDATE processed.social_posts
                            SET normalized_content = %s
                            WHERE raw_id = %s;
                        """, (normalized, raw_id))

        if preview:
            logging.info("PREVIEW ONLY: database was not updated.")

        logging.info("Rows selected: %s", rows_processed)
        logging.info("Rows whose text changed: %s", rows_changed)
        logging.info("Token replacements: %s", sum(replacements_total.values()))
        if replacements_total:
            logging.info(
                "Replacement counts: %s",
                dict(sorted(replacements_total.items()))
            )

        for raw_id, before, after in samples:
            logging.info(
                "Sample raw_id=%s | before=%r | after=%r",
                raw_id, before, after
            )

        if not preview:
            logging.info("Database normalization completed successfully.")
        elif not rows_processed:
            logging.info("No rows need processing.")

    except Exception:
        conn.rollback()
        logging.exception("Normalization failed; transaction rolled back.")
        raise
    finally:
        conn.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true",
                        help="Run unit tests without connecting to PostgreSQL.")
    parser.add_argument("--preview", action="store_true",
                        help="Preview changes without updating the database.")
    parser.add_argument("--force", action="store_true",
                        help="Recompute all rows, including already normalized rows.")
    args = parser.parse_args()

    configure_logging()

    if args.test:
        run_tests()
    else:
        process_database(preview=args.preview, force=args.force)

if __name__ == "__main__":
    main()
