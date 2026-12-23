
import os
from pathlib import Path
from datetime import date, datetime, timedelta
from decimal import Decimal

import psycopg2
from dotenv import load_dotenv


# =========================================================
# 1. CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


# =========================================================
# 2. DATABASE CONNECTION
# =========================================================

def get_db_connection():
    """Create a PostgreSQL connection."""

    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5433"),
        dbname=os.getenv("DB_NAME", "vexere"),
        user=os.getenv("POSTGRES_USER", "vexere_admin"),
        password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=5
    )


# =========================================================
# 3. SHARED QUERY UTILITIES
# =========================================================

def normalize_value(value):
    """Convert database values into JSON-friendly values."""

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    return value


def execute_query(query, params=None, fetch_one=False):
    """
    Execute a predefined SQL query safely.

    SQL parameters are passed separately to psycopg2.
    """

    connection = None

    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute(query, params or ())

            if fetch_one:
                row = cursor.fetchone()

                if row is None:
                    return {
                        "success": True,
                        "data": None
                    }

                columns = [desc[0] for desc in cursor.description]

                data = {
                    column: normalize_value(value)
                    for column, value in zip(columns, row)
                }

                return {
                    "success": True,
                    "data": data
                }

            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]

            data = [
                {
                    column: normalize_value(value)
                    for column, value in zip(columns, row)
                }
                for row in rows
            ]

            return {
                "success": True,
                "count": len(data),
                "data": data
            }

    except Exception as e:
        print(f"Database query error: {e}")

        return {
            "success": False,
            "message": "Không thể truy vấn dữ liệu Analytics."
        }

    finally:
        if connection is not None:
            connection.close()


def validate_date_range(start_date=None, end_date=None):
    """Validate optional ISO date parameters."""

    try:
        start = date.fromisoformat(start_date) if start_date else None
        end = date.fromisoformat(end_date) if end_date else None

        if start and end and start > end:
            raise ValueError("start_date must not be after end_date.")

        return start, end

    except (ValueError, TypeError):
        raise ValueError(
            "Ngày phải có định dạng YYYY-MM-DD "
            "và start_date không được sau end_date."
        )


def build_date_filter(column, start_date=None, end_date=None):
    """Build parameterized date conditions for predefined SQL."""

    conditions = []
    params = []

    if start_date:
        conditions.append(f"{column} >= %s")
        params.append(start_date)

    if end_date:
        conditions.append(f"{column} < %s")
        params.append(end_date)

    return conditions, params


# =========================================================
# 4. EXECUTIVE KPIs
# =========================================================

def get_executive_kpis(start_date=None, end_date=None):
    """
    Retrieve executive KPIs within an optional date range.

    Date attribution:
      - Events are filtered by fact_events.event_time.
      - Orders are filtered by fact_orders.first_event_time.

    When no dates are provided, the function returns all-time KPIs.
    """

    start, end = validate_date_range(start_date, end_date)

    event_conditions = []
    order_conditions = []
    event_params = []
    order_params = []

    if start:
        event_conditions.append("event_time >= %s")
        event_params.append(start)
        order_conditions.append("first_event_time >= %s")
        order_params.append(start)

    if end:
        end_exclusive = datetime.combine(
            end + timedelta(days=1),
            datetime.min.time()
        )
        event_conditions.append("event_time < %s")
        event_params.append(end_exclusive)
        order_conditions.append("first_event_time < %s")
        order_params.append(end_exclusive)

    # SQL placeholder order follows event_metrics first, then order_metrics.
    params = event_params + order_params

    event_where = (
        "WHERE " + " AND ".join(event_conditions)
        if event_conditions else ""
    )
    order_where = (
        "WHERE " + " AND ".join(order_conditions)
        if order_conditions else ""
    )

    query = f"""
        WITH event_metrics AS (
            SELECT
                COUNT(*) AS total_events,
                COUNT(DISTINCT NULLIF(TRIM(device_id), ''))
                    AS unique_devices
            FROM analytics.fact_events
            {event_where}
        ),
        order_metrics AS (
            SELECT
                COUNT(*) AS total_orders,
                COUNT(*) FILTER (
                    WHERE is_successful IS TRUE
                ) AS successful_orders,
                ROUND(
                    COUNT(*) FILTER (
                        WHERE is_successful IS TRUE
                    )::numeric * 100.0
                    / NULLIF(COUNT(*), 0),
                    2
                ) AS successful_order_rate,
                COUNT(*) FILTER (
                    WHERE has_server_cancel IS TRUE
                ) AS server_cancel_orders,
                COUNT(*) FILTER (
                    WHERE is_successful IS TRUE
                      AND has_checkout IS NOT TRUE
                ) AS successful_without_checkout
            FROM analytics.fact_orders
            {order_where}
        )
        SELECT
            e.total_events,
            e.unique_devices,
            o.total_orders,
            o.successful_orders,
            o.successful_order_rate,
            o.server_cancel_orders,
            o.successful_without_checkout
        FROM event_metrics e
        CROSS JOIN order_metrics o;
    """

    return execute_query(query, params, fetch_one=True)


# =========================================================
# 5. DAILY PERFORMANCE
# =========================================================

def get_daily_performance(start_date=None, end_date=None):
    """
    Retrieve daily performance within an optional date range.
    """

    start, end = validate_date_range(start_date, end_date)

    conditions = []
    params = []

    if start:
        conditions.append("event_date >= %s")
        params.append(start)

    if end:
        conditions.append("event_date <= %s")
        params.append(end)

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    query = f"""
        SELECT
            event_date,
            total_events,
            unique_devices,
            total_orders,
            successful_orders,
            cancelled_orders,
            booking_success_rate
        FROM analytics.vw_daily_overview
        {where_clause}
        ORDER BY event_date ASC;
    """

    return execute_query(query, params)


# =========================================================
# 6. EVENT DISTRIBUTION
# =========================================================

def get_event_distribution(start_date=None, end_date=None):
    """
    Analyze event distribution within an optional date range.
    """

    start, end = validate_date_range(start_date, end_date)

    conditions = []
    params = []

    if start:
        conditions.append("event_time >= %s")
        params.append(start)

    if end:
        conditions.append("event_time < %s")
        params.append(datetime.combine(end + timedelta(days=1), datetime.min.time()))

    # Use an exclusive upper bound at midnight after end_date.
    if end:
        params[-1] = datetime.combine(
            end + __import__("datetime").timedelta(days=1),
            datetime.min.time()
        )

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    query = f"""
        SELECT
            event_name,
            COUNT(*) AS total_events,
            COUNT(DISTINCT device_id) AS unique_devices,
            ROUND(
                COUNT(*) * 100.0 /
                NULLIF(SUM(COUNT(*)) OVER (), 0),
                2
            ) AS event_percentage
        FROM analytics.fact_events
        {where_clause}
        GROUP BY event_name
        ORDER BY total_events DESC;
    """

    return execute_query(query, params)


# =========================================================
# 7. ROUTE ANALYTICS
# =========================================================

def get_route_analytics(
    start_date=None,
    end_date=None,
    limit=10
):
    """
    Analyze popular routes within an optional date range.
    """

    start, end = validate_date_range(start_date, end_date)

    if not isinstance(limit, int) or not 1 <= limit <= 100:
        return {
            "success": False,
            "message": "limit phải là số nguyên từ 1 đến 100."
        }

    conditions = [
        "trip_from_station_code IS NOT NULL",
        "trip_to_station_code IS NOT NULL"
    ]

    params = []

    if start:
        conditions.append("event_time >= %s")
        params.append(start)

    if end:
        conditions.append("event_time < %s")
        params.append(datetime.combine(end + timedelta(days=1), datetime.min.time()))

    where_clause = "WHERE " + " AND ".join(conditions)

    query = f"""
        SELECT
            trip_from_station_code,
            trip_from_station_name,
            trip_to_station_code,
            trip_to_station_name,
            COUNT(*) AS total_events,
            COUNT(DISTINCT device_id) AS unique_devices,
            COUNT(DISTINCT order_id) AS unique_orders
        FROM analytics.fact_events
        {where_clause}
        GROUP BY
            trip_from_station_code,
            trip_from_station_name,
            trip_to_station_code,
            trip_to_station_name
        ORDER BY total_events DESC
        LIMIT %s;
    """

    params.append(limit)

    return execute_query(query, params)


# =========================================================
# 8. FUNNEL ANALYSIS
# =========================================================

def get_funnel_analysis(start_date=None, end_date=None):
    """
    Analyze the sequential booking funnel by session.

    Returns:
        - Sessions at each funnel step
        - Step-to-step conversion rate
        - Step-to-step drop-off rate
        - Overall funnel conversion rate
    """

    start, end = validate_date_range(start_date, end_date)

    conditions = []
    params = []

    # Filter sessions by the date of route view.
    if start:
        conditions.append("route_view_time >= %s")
        params.append(start)

    if end:
        conditions.append("route_view_time < %s")
        params.append(
            datetime.combine(
                end + timedelta(days=1),
                datetime.min.time()
            )
        )

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    query = f"""
        SELECT
            COUNT(*) AS total_sessions,

            COUNT(*) FILTER (
                WHERE step_1 = 1
            ) AS step_1_sessions,

            COUNT(*) FILTER (
                WHERE step_2 = 1
            ) AS step_2_sessions,

            COUNT(*) FILTER (
                WHERE step_3 = 1
            ) AS step_3_sessions,

            COUNT(*) FILTER (
                WHERE step_4 = 1
            ) AS step_4_sessions,

            COUNT(*) FILTER (
                WHERE step_5 = 1
            ) AS step_5_sessions,

            COUNT(*) FILTER (
                WHERE step_6 = 1
            ) AS step_6_sessions

        FROM analytics.vw_session_funnel
        {where_clause};
    """

    result = execute_query(
        query,
        params,
        fetch_one=True
    )

    if not result["success"]:
        return result

    raw = result["data"]

    if raw is None:
        return {
            "success": True,
            "data": None,
            "message": "Không có dữ liệu Funnel."
        }

    step_names = [
        "route_view",
        "trip_select",
        "seat_select",
        "payment_method_select",
        "checkout",
        "payment_result"
    ]

    step_labels = [
        "Xem danh sách chuyến",
        "Chọn chuyến",
        "Chọn ghế",
        "Chọn phương thức thanh toán",
        "Checkout",
        "Kết quả thanh toán"
    ]

    steps = []

    previous_count = None

    for index, (name, label) in enumerate(
        zip(step_names, step_labels),
        start=1
    ):
        current_count = raw[f"step_{index}_sessions"]

        if index == 1:
            conversion_rate = 100.0 if current_count > 0 else 0.0
            drop_off_rate = 0.0
        else:
            conversion_rate = (
                round(current_count * 100.0 / previous_count, 2)
                if previous_count else 0.0
            )

            drop_off_rate = round(
                100.0 - conversion_rate,
                2
            ) if previous_count else 0.0

        steps.append({
            "step": index,
            "name": name,
            "label": label,
            "sessions": current_count,
            "conversion_rate": conversion_rate,
            "drop_off_rate": drop_off_rate
        })

        previous_count = current_count

    first_step = raw["step_1_sessions"]
    last_step = raw["step_6_sessions"]

    overall_conversion = (
        round(last_step * 100.0 / first_step, 2)
        if first_step else 0.0
    )

    return {
        "success": True,
        "data": {
            "date_range": {
                "start_date": start.isoformat() if start else None,
                "end_date": end.isoformat() if end else None
            },
            "total_sessions": raw["total_sessions"],
            "overall_conversion_rate": overall_conversion,
            "steps": steps
        }
    }

