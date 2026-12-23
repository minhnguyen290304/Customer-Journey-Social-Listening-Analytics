
import os
import re
import psycopg2

from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5433"),
    "database": os.getenv("DB_NAME", "vexere"),
    "user": os.getenv("POSTGRES_USER"),
    "password": os.getenv("POSTGRES_PASSWORD")
}


def clean_text(text):
    if not text:
        return ""

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    # Lowercase
    text = text.lower()

    return text.strip()


def preprocess():
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # Select only raw records not yet present in processed table
    select_sql = """
        SELECT
            r.id,
            r.platform,
            r.source_type,
            r.post_id,
            r.author,
            r.content,
            r.created_at,
            r.rating,
            r.likes,
            r.comments,
            r.shares,
            r.language
        FROM raw.social_posts r
        LEFT JOIN processed.social_posts p
            ON p.raw_id = r.id
        WHERE p.raw_id IS NULL
        ORDER BY r.id;
    """

    insert_sql = """
        INSERT INTO processed.social_posts (
            raw_id,
            platform,
            source_type,
            post_id,
            author,
            original_content,
            cleaned_content,
            created_at,
            rating,
            likes,
            comments,
            shares,
            language,
            is_valid
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (raw_id)
        DO UPDATE SET
            original_content = EXCLUDED.original_content,
            cleaned_content = EXCLUDED.cleaned_content,
            processed_at = CURRENT_TIMESTAMP;
    """

    try:
        cursor.execute(select_sql)
        rows = cursor.fetchall()

        print(f"New raw records found: {len(rows)}")

        if not rows:
            print("No new records need preprocessing.")
            conn.commit()
            return

        values = []

        for row in rows:
            (
                raw_id, platform, source_type, post_id,
                author, content, created_at, rating,
                likes, comments, shares, language
            ) = row

            cleaned = clean_text(content)
            is_valid = bool(cleaned.strip())

            values.append((
                raw_id,
                platform,
                source_type,
                post_id,
                author,
                content,
                cleaned,
                created_at,
                rating,
                likes,
                comments,
                shares,
                language,
                is_valid
            ))

        cursor.executemany(insert_sql, values)

        conn.commit()

        print(f"Processed records: {len(values)}")
        print("Incremental preprocessing completed successfully.")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    preprocess()
