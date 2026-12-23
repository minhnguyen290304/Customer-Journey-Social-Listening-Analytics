import json
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests

APP_ID = "1183279479"
COUNTRY = "vn"

# Lay review tu ngay nay tro di (tinh theo ngay dang/cap nhat review).
START_DATE = datetime(2026, 3, 1, tzinfo=timezone.utc)

# RSS endpoint cu cua Apple co gioi han phan trang.
# Tang page limit khong dong nghia Apple se cung cap du lich su.
MAX_PAGES = 10
REQUEST_TIMEOUT = 30
REQUEST_DELAY_SECONDS = 1


def get_label(entry, key, default=None):
    value = entry.get(key, {})
    if isinstance(value, dict):
        return value.get("label", default)
    return default


def parse_review_date(value):
    if not value:
        return None

    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)


def crawl_app_store_reviews():
    all_reviews = []
    seen_ids = set()
    reached_start_date = False
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    for page in range(1, MAX_PAGES + 1):
        url = (
            f"https://itunes.apple.com/{COUNTRY}/rss/customerreviews/"
            f"page={page}/id={APP_ID}/sortby=mostrecent/json"
        )

        print(f"Fetching App Store page {page}...")

        try:
            response = session.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()
        except (requests.RequestException, ValueError) as exc:
            print(f"Error fetching page {page}: {exc}")
            break

        entries = data.get("feed", {}).get("entry", [])
        if isinstance(entries, dict):
            entries = [entries]

        if not entries:
            print("No entries returned; stopping pagination.")
            break

        page_review_dates = []

        for entry in entries:
            rating = get_label(entry, "im:rating")
            if rating is None:
                continue  # Entry gioi thieu app, khong phai review.

            created_at = get_label(entry, "updated")
            review_date = parse_review_date(created_at)
            if review_date:
                page_review_dates.append(review_date)
                if review_date < START_DATE:
                    reached_start_date = True
                    continue
            else:
                print("Warning: review has no parseable date; skipping it.")
                continue

            review_id = get_label(entry, "id")
            if not review_id or review_id in seen_ids:
                continue

            seen_ids.add(review_id)
            all_reviews.append({
                "reviewId": review_id,
                "author": get_label(
                    entry.get("author", {}),
                    "name",
                    "Anonymous"
                ),
                "rating": int(rating),
                "title": get_label(entry, "title", ""),
                "content": get_label(entry, "content", ""),
                "created_at": created_at,
                "app_version": get_label(entry, "im:version"),
                "vote_count": int(get_label(entry, "im:voteCount", "0"))
            })

        # RSS duoc sap xep moi nhat truoc; neu trang da cham moc thi dung.
        if reached_start_date:
            print(f"Reached reviews older than {START_DATE.date()}; stopping.")
            break

        if page_review_dates and min(page_review_dates) < START_DATE:
            break

        time.sleep(REQUEST_DELAY_SECONDS)

    all_reviews.sort(
        key=lambda item: parse_review_date(item["created_at"]) or START_DATE,
        reverse=True
    )

    output_file = "app_store_reviews.json"
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_reviews, file, ensure_ascii=False, indent=4)

    print(f"\nCollected: {len(all_reviews)} App Store reviews")
    if all_reviews:
        dates = [parse_review_date(item["created_at"]) for item in all_reviews]
        print("Earliest review:", min(dates).isoformat())
        print("Latest review:", max(dates).isoformat())
    print("Requested start date:", START_DATE.date())
    print(f"Saved to {output_file}")
    print(
        "Note: Apple RSS may expose only a limited recent history. "
        "If the earliest returned review is later than the requested "
        "start date, the endpoint did not provide the full requested history."
    )


if __name__ == "__main__":
    crawl_app_store_reviews()
