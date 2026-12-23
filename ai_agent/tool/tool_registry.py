from ai_agent.tools.product_analytics import (
    get_executive_kpis,
    get_daily_performance,
    get_event_distribution,
    get_route_analytics,
    get_funnel_analysis,
)

from ai_agent.tools.sql_executor import execute_readonly_sql

from ai_agent.tools.social_listening import (
    get_social_listening_overview,
    get_social_aspect_analysis,
    get_social_platform_comparison,
    get_social_review_details,
)


def executive_kpis_tool(
    start_date: str = "",
    end_date: str = ""
) -> dict:
    """
    Retrieve Vexere business performance KPIs.
    Filter events by event_time and orders by first_event_time.
    Use YYYY-MM-DD format. Empty dates mean all available time.
    """
    print(
        "[TOOL CALLED] executive_kpis_tool "
        f"start_date={start_date!r}, end_date={end_date!r}"
    )
    return get_executive_kpis(
        start_date=start_date or None,
        end_date=end_date or None
    )


def daily_performance_tool(
    start_date: str = "",
    end_date: str = ""
) -> dict:
    """
    Get daily performance between two dates.
    Use YYYY-MM-DD format. Empty dates mean an unbounded date.
    """
    print(
        "[TOOL CALLED] daily_performance_tool "
        f"start_date={start_date!r}, end_date={end_date!r}"
    )
    return get_daily_performance(
        start_date=start_date or None,
        end_date=end_date or None
    )


def event_distribution_tool(
    start_date: str = "",
    end_date: str = ""
) -> dict:
    """
    Get event distribution between two dates.
    Use YYYY-MM-DD format. Empty dates mean an unbounded date.
    """
    print(
        "[TOOL CALLED] event_distribution_tool "
        f"start_date={start_date!r}, end_date={end_date!r}"
    )
    return get_event_distribution(
        start_date=start_date or None,
        end_date=end_date or None
    )


def route_analytics_tool(
    start_date: str = "",
    end_date: str = "",
    limit: int = 10
) -> dict:
    """
    Get the most popular train routes within a date range.
    Use YYYY-MM-DD format. Empty dates mean an unbounded date.
    Limit must be between 1 and 100.
    """
    print(
        "[TOOL CALLED] route_analytics_tool "
        f"start_date={start_date!r}, end_date={end_date!r}, limit={limit}"
    )
    return get_route_analytics(
        start_date=start_date or None,
        end_date=end_date or None,
        limit=limit
    )


def query_analytics_sql(sql: str) -> dict:
    """
    Execute a read-only SQL query against approved
    Vexere analytics tables and views.
    """
    print("[TOOL CALLED] query_analytics_sql")
    return execute_readonly_sql(sql)


def funnel_analysis_tool(
    start_date: str = "",
    end_date: str = ""
) -> dict:
    """
    Analyze the sequential train booking funnel by session.
    Returns session counts, conversion rates and drop-off rates.
    Use YYYY-MM-DD format. Empty dates mean all available time.
    """
    print(
        "[TOOL CALLED] funnel_analysis_tool "
        f"start_date={start_date!r}, end_date={end_date!r}"
    )
    return get_funnel_analysis(
        start_date=start_date or None,
        end_date=end_date or None
    )


# =========================================================
# SOCIAL LISTENING
# Dates filter reviews by their original publication/creation
# timestamp: processed.social_posts.created_at.
# =========================================================

def social_listening_overview_tool(
    start_date: str = "",
    end_date: str = ""
) -> dict:
    """
    Retrieve customer feedback metrics by platform, including
    review volume, ratings and ABSA processing status.
    Filter by review created_at using YYYY-MM-DD dates.
    Empty dates mean all available time.
    """
    print(
        "[TOOL CALLED] social_listening_overview_tool "
        f"start_date={start_date!r}, end_date={end_date!r}"
    )
    return get_social_listening_overview(
        start_date=start_date or None,
        end_date=end_date or None
    )


def social_aspect_analysis_tool(
    platform: str = "",
    start_date: str = "",
    end_date: str = "",
    limit: int = 100
) -> dict:
    """
    Analyze customer sentiment by aspect within a review date range.
    Platform: google_play, app_store or empty string for all.
    Filter by review created_at using YYYY-MM-DD dates.
    Empty dates mean all available time. Limit must be 1 to 100.
    """
    print(
        "[TOOL CALLED] social_aspect_analysis_tool "
        f"platform={platform!r}, start_date={start_date!r}, "
        f"end_date={end_date!r}, limit={limit}"
    )
    return get_social_aspect_analysis(
        platform=platform or "",
        start_date=start_date or None,
        end_date=end_date or None,
        limit=limit
    )


def social_platform_comparison_tool(
    start_date: str = "",
    end_date: str = ""
) -> dict:
    """
    Compare customer feedback and sentiment across platforms
    within a review date range.
    Filter by review created_at using YYYY-MM-DD dates.
    Empty dates mean all available time.
    """
    print(
        "[TOOL CALLED] social_platform_comparison_tool "
        f"start_date={start_date!r}, end_date={end_date!r}"
    )
    return get_social_platform_comparison(
        start_date=start_date or None,
        end_date=end_date or None
    )


def social_review_details_tool(
    platform: str = "",
    processing_status: str = "",
    start_date: str = "",
    end_date: str = "",
    limit: int = 20
) -> dict:
    """
    Retrieve individual customer reviews and ABSA evidence.
    Platform: google_play, app_store or empty string for all.
    Processing status: completed, needs_review or empty string.
    Filter by review created_at using YYYY-MM-DD dates.
    Empty dates mean all available time. Limit must be 1 to 100.
    """
    print(
        "[TOOL CALLED] social_review_details_tool "
        f"platform={platform!r}, processing_status={processing_status!r}, "
        f"start_date={start_date!r}, end_date={end_date!r}, limit={limit}"
    )
    return get_social_review_details(
        platform=platform or "",
        processing_status=processing_status or "",
        start_date=start_date or None,
        end_date=end_date or None,
        limit=limit
    )


ANALYTICS_TOOLS = [
    executive_kpis_tool,
    daily_performance_tool,
    event_distribution_tool,
    route_analytics_tool,
    funnel_analysis_tool,
    query_analytics_sql,

    # Social Listening
    social_listening_overview_tool,
    social_aspect_analysis_tool,
    social_platform_comparison_tool,
    social_review_details_tool,
]
