import json
import time
from datetime import datetime, timezone

from google_play_scraper import reviews, Sort

APP_ID = "com.vexere.vexere"
LANG = "vi"
COUNTRY = "vn"

# Lay review tu ngay nay tro di.
START_DATE = datetime(2026, 3, 1, tzinfo=timezone.utc)

# So review yeu cau moi lan goi API; tiep tuc bang continuation token.
PAGE_SIZE = 100
REQUEST_DELAY_SECONDS = 0.5


def get_review_date(review):
    value = review.get("at")
    if value is None:
        return None

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def crawl_google_play_reviews():
    all_reviews = []
    seen_ids = set()
    continuation_token = None
    page = 0
    reached_start_date = False

    while True:
        page += 1
        print(f"Fetching Google Play page {page}...")

        try:
            batch, next_token = reviews(
                APP_ID,
                lang=LANG,
                country=COUNTRY,
                sort=Sort.NEWEST,
                count=PAGE_SIZE,
                continuation_token=continuation_token
            )
        except Exception as exc:
            print(f"Error fetching page {page}: {exc}")
            break

        if not batch:
            print("No more reviews returned.")
            break

        batch_dates = []

        for review in batch:
            review_date = get_review_date(review)
            if review_date is None:
                print("Warning: review has no valid date; skipping it.")
                continue

            batch_dates.append(review_date)

            if review_date < START_DATE:
                reached_start_date = True
                continue

            review_id = review.get("reviewId")
            if not review_id or review_id in seen_ids:
                continue

            seen_ids.add(review_id)
            all_reviews.append(review)

        print(
            f"Page {page}: received {len(batch)}, "
            f"kept {sum(1 for item in batch_dates if item >= START_DATE)} "
            "within requested date range."
        )

        # Sort NEWEST: khi da gap review cu hon moc thi da di qua khoang can lay.
        if reached_start_date:
            print(f"Reached reviews older than {START_DATE.date()}; stopping.")
            break

        if not next_token:
            print("No continuation token; pagination finished.")
            break

        continuation_token = next_token
        time.sleep(REQUEST_DELAY_SECONDS)

    all_reviews.sort(
        key=lambda item: get_review_date(item) or START_DATE,
        reverse=True
    )

    output_file = "google_play_reviews.json"
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_reviews, file, ensure_ascii=False, indent=4, default=str)

    print(f"\nCollected: {len(all_reviews)} Google Play reviews")
    if all_reviews:
        dates = [get_review_date(item) for item in all_reviews]
        print("Earliest review:", min(dates).isoformat())
        print("Latest review:", max(dates).isoformat())
    print("Requested start date:", START_DATE.date())
    print(f"Saved to {output_file}")


if __name__ == "__main__":
    crawl_google_play_reviews()
