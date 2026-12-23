from datetime import date
from typing import Optional

from ai_agent.tools.product_analytics import execute_query


# =========================================================
# SHARED VALIDATION
# =========================================================

def _validate_date_range(
    start_date: Optional[str],
    end_date: Optional[str]
) -> Optional[dict]:
    """Validate optional YYYY-MM-DD dates and their order."""
    for field_name, value in (("start_date", start_date), ("end_date", end_date)):
        if value in (None, ""):
            continue
        if not isinstance(value, str):
            return {"success": False, "message": f"{field_name} phải có định dạng YYYY-MM-DD."}
        try:
            date.fromisoformat(value)
        except ValueError:
            return {"success": False, "message": f"{field_name} không hợp lệ; định dạng yêu cầu YYYY-MM-DD."}

    if start_date and end_date and date.fromisoformat(start_date) > date.fromisoformat(end_date):
        return {"success": False, "message": "start_date không được lớn hơn end_date."}

    return None


def _date_filter_sql(alias: str = "sp") -> str:
    """Filter by review publication/creation date, not collection date."""
    return f"""
        AND (%s::date IS NULL OR {alias}.created_at >= %s::date)
        AND (%s::date IS NULL OR {alias}.created_at < (%s::date + INTERVAL '1 day'))
    """


def _date_filter_params(start_date: Optional[str], end_date: Optional[str]) -> tuple:
    start = start_date or None
    end = end_date or None
    return (start, start, end, end)


# =========================================================
# 1. SOCIAL LISTENING OVERVIEW
# =========================================================

def get_social_listening_overview(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> dict:
    """Retrieve review/rating/ABSA overview by platform for a review-date range."""
    error = _validate_date_range(start_date, end_date)
    if error:
        return error

    query = f"""
        WITH filtered_posts AS (
            SELECT sp.post_id, sp.platform, sp.rating
            FROM processed.social_posts sp
            WHERE 1 = 1
            {_date_filter_sql('sp')}
        ),
        absa_by_post AS (
            SELECT
                absa.post_id,
                MAX(absa.processing_status) AS processing_status
            FROM processed.social_post_absa absa
            GROUP BY absa.post_id
        ),
        aspect_posts AS (
            SELECT DISTINCT a.post_id
            FROM processed.social_post_aspects a
        )
        SELECT
            fp.platform,
            COUNT(DISTINCT fp.post_id) AS total_reviews,
            ROUND(AVG(fp.rating), 2) AS avg_rating,
            COUNT(DISTINCT fp.post_id) FILTER (WHERE fp.rating <= 2) AS low_rating_reviews,
            COUNT(DISTINCT fp.post_id) FILTER (WHERE fp.rating = 3) AS neutral_rating_reviews,
            COUNT(DISTINCT fp.post_id) FILTER (WHERE fp.rating >= 4) AS high_rating_reviews,
            COUNT(DISTINCT fp.post_id) FILTER (WHERE absa.processing_status = 'completed') AS completed_reviews,
            COUNT(DISTINCT fp.post_id) FILTER (WHERE absa.processing_status = 'needs_review') AS needs_review,
            COUNT(DISTINCT fp.post_id) FILTER (
                WHERE absa.processing_status = 'completed' AND ap.post_id IS NULL
            ) AS completed_without_aspects
        FROM filtered_posts fp
        LEFT JOIN absa_by_post absa ON absa.post_id = fp.post_id
        LEFT JOIN aspect_posts ap ON ap.post_id = fp.post_id
        GROUP BY fp.platform
        ORDER BY total_reviews DESC;
    """
    return execute_query(query, _date_filter_params(start_date, end_date))


# =========================================================
# 2. ASPECT-BASED SENTIMENT ANALYSIS
# =========================================================

def get_social_aspect_analysis(
    platform: str = "",
    limit: int = 100,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> dict:
    """Aggregate aspect sentiment only from reviews in the requested date range."""
    error = _validate_date_range(start_date, end_date)
    if error:
        return error
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        return {"success": False, "message": "limit phải từ 1 đến 100."}

    query = f"""
        SELECT
            a.aspect,
            a.sentiment,
            sp.platform,
            COUNT(*) AS total_mentions,
            COUNT(DISTINCT a.post_id) AS total_reviews
        FROM processed.social_post_aspects a
        JOIN processed.social_posts sp ON sp.post_id = a.post_id
        WHERE (%s = '' OR sp.platform = %s)
        {_date_filter_sql('sp')}
        GROUP BY a.aspect, a.sentiment, sp.platform
        ORDER BY total_mentions DESC
        LIMIT %s;
    """
    params = (platform, platform) + _date_filter_params(start_date, end_date) + (limit,)
    return execute_query(query, params)


# =========================================================
# 3. PLATFORM COMPARISON
# =========================================================

def get_social_platform_comparison(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> dict:
    """Compare review ratings and aspect sentiment by platform for a date range."""
    error = _validate_date_range(start_date, end_date)
    if error:
        return error

    query = f"""
        WITH filtered_posts AS (
            SELECT sp.post_id, sp.platform, sp.rating
            FROM processed.social_posts sp
            WHERE 1 = 1
            {_date_filter_sql('sp')}
        ),
        review_metrics AS (
            SELECT
                platform,
                COUNT(DISTINCT post_id) AS total_reviews,
                ROUND(AVG(rating), 2) AS avg_rating,
                COUNT(DISTINCT post_id) FILTER (WHERE rating <= 2) AS low_rating,
                COUNT(DISTINCT post_id) FILTER (WHERE rating = 3) AS neutral_rating,
                COUNT(DISTINCT post_id) FILTER (WHERE rating >= 4) AS high_rating
            FROM filtered_posts
            GROUP BY platform
        ),
        sentiment_metrics AS (
            SELECT
                fp.platform,
                COUNT(*) FILTER (WHERE a.sentiment = 'Negative') AS negative_mentions,
                COUNT(*) FILTER (WHERE a.sentiment = 'Neutral') AS neutral_mentions,
                COUNT(*) FILTER (WHERE a.sentiment = 'Positive') AS positive_mentions,
                COUNT(*) FILTER (WHERE a.sentiment = 'Mixed') AS mixed_mentions
            FROM filtered_posts fp
            JOIN processed.social_post_aspects a ON a.post_id = fp.post_id
            GROUP BY fp.platform
        )
        SELECT
            r.platform,
            r.total_reviews,
            r.avg_rating,
            r.low_rating,
            r.neutral_rating,
            r.high_rating,
            COALESCE(s.negative_mentions, 0) AS negative_mentions,
            COALESCE(s.neutral_mentions, 0) AS neutral_mentions,
            COALESCE(s.positive_mentions, 0) AS positive_mentions,
            COALESCE(s.mixed_mentions, 0) AS mixed_mentions
        FROM review_metrics r
        LEFT JOIN sentiment_metrics s ON s.platform = r.platform
        ORDER BY r.total_reviews DESC;
    """
    return execute_query(query, _date_filter_params(start_date, end_date))


# =========================================================
# 4. CUSTOMER REVIEW DETAILS
# =========================================================

def get_social_review_details(
    platform: str = "",
    processing_status: str = "",
    limit: int = 20,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> dict:
    """Retrieve individual reviews and ABSA evidence for a review-date range."""
    error = _validate_date_range(start_date, end_date)
    if error:
        return error
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        return {"success": False, "message": "limit phải từ 1 đến 100."}

    query = f"""
        SELECT
            sp.post_id,
            sp.platform,
            sp.author,
            sp.original_content,
            sp.normalized_content,
            sp.created_at,
            sp.rating,
            absa.processing_status,
            absa.retry_count,
            absa.model_version,
            COALESCE(
                jsonb_agg(jsonb_build_object(
                    'aspect', a.aspect,
                    'sentiment', a.sentiment,
                    'evidence', a.evidence
                )) FILTER (WHERE a.id IS NOT NULL),
                '[]'::jsonb
            ) AS aspect_details
        FROM processed.social_posts sp
        LEFT JOIN processed.social_post_absa absa ON absa.post_id = sp.post_id
        LEFT JOIN processed.social_post_aspects a ON a.post_id = sp.post_id
        WHERE (%s = '' OR sp.platform = %s)
          AND (%s = '' OR absa.processing_status = %s)
          {_date_filter_sql('sp')}
        GROUP BY
            sp.post_id, sp.platform, sp.author, sp.original_content,
            sp.normalized_content, sp.created_at, sp.rating,
            absa.processing_status, absa.retry_count, absa.model_version
        ORDER BY sp.created_at DESC NULLS LAST
        LIMIT %s;
    """
    params = (
        platform, platform,
        processing_status, processing_status,
    ) + _date_filter_params(start_date, end_date) + (limit,)
    return execute_query(query, params)
