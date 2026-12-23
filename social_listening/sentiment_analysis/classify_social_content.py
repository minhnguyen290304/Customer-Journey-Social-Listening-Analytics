"""
Content classification for Vexere social listening.

Current data sources:
- Google Play app reviews
- Apple App Store app reviews

Design principles:
- Classification is separate from sentiment analysis.
- App-store reviews are treated as customer feedback by source type.
- Short reviews such as "ok" remain customer_feedback; they are low-information,
  not automatically irrelevant.
- Do not infer seeding from positive wording alone.
- Brand-owned requires an explicitly configured official author/account.
- Ambiguous cases are marked needs_review rather than force-labeled.

Run from project root:
    py classify_social_content.py --preview
    py classify_social_content.py
    py classify_social_content.py --force
"""

import argparse
import os
import re
from collections import Counter
from typing import Dict, Optional, Tuple

import psycopg2
from dotenv import load_dotenv


VALID_CATEGORIES = {
    "customer_feedback",
    "organic_discussion",
    "promotional",
    "seeding",
    "brand_owned",
    "irrelevant",
}

# Keep this list empty until official Vexere account identifiers are verified.
# Add exact author handles/usernames only when supported by reliable source data.
BRAND_OWNED_AUTHORS = {
    # "official_vexere_account",
}

PROMOTIONAL_PATTERNS = [
    r"\b(mua ngay|đặt ngay|đăng ký ngay|săn sale|khuyến mãi|ưu đãi|giảm giá)\b",
    r"\b(mã giảm giá|voucher|freeship|flash sale|sale sốc)\b",
    r"\b(inbox|ib|liên hệ ngay)\b.{0,40}\b(đặt|mua|nhận|tư vấn)\b",
]

# These are weak signals only. They never establish seeding on their own.
POSSIBLE_SEEDING_PATTERNS = [
    r"\b(mọi người nên dùng|mọi người thử đi|rất đáng để trải nghiệm)\b",
    r"\b(app uy tín số 1|dịch vụ tuyệt vời nhất)\b",
]

IRRELEVANT_PATTERNS = [
    r"^(test|asdf|qwerty|12345+|.)$",
]

VEXERE_CONTEXT_TERMS = [
    "vexere", "vé xe", "đặt vé", "nhà xe", "chuyến xe", "xe khách",
    "tài xế", "ghế", "hoàn tiền", "hủy vé", "huỷ vé", "thanh toán",
    "đón", "trả khách", "bến xe", "app", "ứng dụng", "cskh",
    "chăm sóc khách hàng", "mã otp", "đăng nhập",
]


def normalize_author(author: Optional[str]) -> str:
    return (author or "").strip().casefold()


def contains_any(text: str, patterns) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def classify_record(row: Dict) -> Tuple[str, str, float, str, bool]:
    platform = (row.get("platform") or "").strip().casefold()
    source_type = (row.get("source_type") or "").strip().casefold()
    author = normalize_author(row.get("author"))
    content = (row.get("normalized_content") or "").strip()
    text = content.casefold()

    # 1. Verified official account only. Never infer from wording.
    if author and author in {a.casefold() for a in BRAND_OWNED_AUTHORS}:
        return (
            "brand_owned", "metadata_rule", 0.99,
            "Tác giả khớp danh sách tài khoản Vexere chính thức đã xác minh.",
            False,
        )

    # 2. App-store review source is strong evidence of customer feedback.
    # Keep short ratings/reviews as customer_feedback, not irrelevant.
    if source_type == "app_review" or platform in {"google_play", "app_store"}:
        if not text:
            return (
                "customer_feedback", "source_rule", 0.80,
                "Nguồn là đánh giá ứng dụng; nội dung trống nên cần kiểm tra thêm.",
                True,
            )
        return (
            "customer_feedback", "source_rule", 0.96,
            "Review đến từ Google Play/App Store; đây là phản hồi/đánh giá của người dùng. "
            "Phân loại nội dung không phụ thuộc vào rating hay sentiment.",
            False,
        )

    # From this point onward, records are expected to be social posts/comments.
    # Use conservative rules because text alone cannot prove coordinated seeding.
    if not text:
        return (
            "irrelevant", "rule_based", 0.75,
            "Không có nội dung văn bản để xác định chủ đề.",
            True,
        )

    if contains_any(text, PROMOTIONAL_PATTERNS):
        return (
            "promotional", "rule_based", 0.78,
            "Có cụm từ mang tính chào bán, kêu gọi đặt/mua hoặc quảng bá ưu đãi; cần xác minh ngữ cảnh.",
            True,
        )

    if contains_any(text, POSSIBLE_SEEDING_PATTERNS):
        return (
            "seeding", "weak_signal_rule", 0.55,
            "Có cách diễn đạt khuyến nghị/quảng bá, nhưng chưa đủ bằng chứng xác định seeding; cần kiểm tra tài khoản và lịch sử đăng.",
            True,
        )

    if not any(term in text for term in VEXERE_CONTEXT_TERMS):
        return (
            "irrelevant", "keyword_rule", 0.72,
            "Không tìm thấy dấu hiệu liên quan đến Vexere, đặt vé hoặc dịch vụ vận tải trong nội dung.",
            True,
        )

    # For social posts, feedback requires a first-person experience or a clear
    # service/app issue. Otherwise retain as organic discussion.
    feedback_signals = [
        "mình đặt", "tôi đặt", "đã đặt", "mình đi", "tôi đi",
        "trải nghiệm", "không nhận được", "bị huỷ", "bị hủy",
        "hoàn tiền", "lỗi", "không đăng nhập", "không thanh toán",
        "không hỗ trợ", "nhân viên", "tài xế", "đánh giá",
    ]
    if any(signal in text for signal in feedback_signals):
        return (
            "customer_feedback", "keyword_rule", 0.80,
            "Nội dung có dấu hiệu phản ánh trải nghiệm hoặc vấn đề dịch vụ.",
            False,
        )

    return (
        "organic_discussion", "keyword_rule", 0.70,
        "Nội dung có liên quan đến Vexere/vận tải nhưng chưa thể hiện rõ phản ánh trải nghiệm cá nhân.",
        True,
    )


def get_connection():
    load_dotenv()
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        dbname=os.getenv("DB_NAME", "vexere"),
        user=os.getenv("POSTGRES_USER") or os.getenv("DB_USER"),
        password=os.getenv("POSTGRES_PASSWORD") or os.getenv("DB_PASSWORD"),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Show classification results without updating the database.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Reclassify all records, including previously classified records.",
    )
    args = parser.parse_args()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                SELECT raw_id, platform, source_type, author, normalized_content
                FROM processed.social_posts
            """
            if not args.force:
                query += " WHERE content_category IS NULL"
            query += " ORDER BY raw_id"

            cur.execute(query)
            rows = cur.fetchall()

            print(f"Records selected: {len(rows)}")
            if not rows:
                print("No records need classification.")
                return

            counts = Counter()
            review_count = 0
            updates = []

            for raw_id, platform, source_type, author, normalized_content in rows:
                row = {
                    "platform": platform,
                    "source_type": source_type,
                    "author": author,
                    "normalized_content": normalized_content,
                }
                category, method, confidence, reason, needs_review = classify_record(row)
                counts[category] += 1
                review_count += int(needs_review)
                updates.append((
                    category, method, confidence, reason, needs_review, raw_id
                ))

            print("\nClassification summary:")
            for category in sorted(VALID_CATEGORIES):
                print(f"  {category}: {counts.get(category, 0)}")
            print(f"  needs_review: {review_count}")

            print("\nSample results:")
            for item in updates[:15]:
                category, method, confidence, reason, needs_review, raw_id = item
                print(
                    f"  raw_id={raw_id} | {category} | "
                    f"confidence={confidence:.3f} | needs_review={needs_review}"
                )
                print(f"    {reason}")

            if args.preview:
                conn.rollback()
                print("\nPREVIEW ONLY: database was not updated.")
                return

            update_sql = """
                UPDATE processed.social_posts
                SET content_category = %s,
                    classification_method = %s,
                    classification_confidence = %s,
                    classification_reason = %s,
                    needs_review = %s,
                    processed_at = CURRENT_TIMESTAMP
                WHERE raw_id = %s
            """
            cur.executemany(update_sql, updates)
            conn.commit()
            print(f"\nSuccessfully classified {len(updates)} records.")

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
