
import sqlglot
from sqlglot import exp


# =========================================================
# 1. ALLOWED DATABASE OBJECTS
# =========================================================

ALLOWED_SCHEMA = "analytics"

ALLOWED_TABLES = {
    "fact_events",
    "fact_orders",
    "product_performance_daily",
    "customer_experience_daily",
    "customer_sentiment_daily",
    "customer_aspects_daily",
    "anomaly_events",
    "ai_reports",
}

ALLOWED_VIEWS = {
    "vw_daily_events",
    "vw_daily_overview",
    "vw_device_analytics",
    "vw_event_distribution",
    "vw_executive_kpis",
    "vw_order_summary",
    "vw_route_analytics",
    "vw_session_funnel",
    "vw_sessionized_events",
    "vw_social_aspect_analysis",
    "vw_social_listening_overview",
    "vw_social_platform_comparison",
    "vw_social_review_details",
    "v_anomaly_candidates",
}


# =========================================================
# 2. SQL VALIDATION
# =========================================================

def validate_sql(sql: str) -> dict:
    """
    Validate AI-generated SQL before database execution.

    Only SELECT queries against approved analytics objects
    are allowed.
    """

    if not isinstance(sql, str) or not sql.strip():
        return {
            "valid": False,
            "message": "SQL query không được để trống."
        }

    if len(sql) > 10000:
        return {
            "valid": False,
            "message": "SQL query vượt quá giới hạn độ dài."
        }

    try:
        statements = sqlglot.parse(sql, read="postgres")

        if len(statements) != 1 or statements[0] is None:
            return {
                "valid": False,
                "message": "Chỉ cho phép một SQL statement."
            }

        tree = statements[0]

        # Only SELECT or SELECT-based CTE queries.
        if not isinstance(tree, exp.Query):
            return {
                "valid": False,
                "message": "Chỉ cho phép SELECT queries."
            }

        # Reject SELECT INTO.
        if any(tree.find_all(exp.Into)):
            return {
                "valid": False,
                "message": "SELECT INTO không được phép."
            }

        # Reject locking clauses such as FOR UPDATE.
        if any(tree.find_all(exp.Lock)):
            return {
                "valid": False,
                "message": "Không cho phép khóa dữ liệu."
            }

        
        # Collect CTE aliases.
        cte_names = {
            cte.alias_or_name.lower()
            for cte in tree.find_all(exp.CTE)
        }

        # Validate all referenced tables and views.
        for table in tree.find_all(exp.Table):

            table_name = table.name.lower()
            schema_name = table.db.lower() if table.db else None
            catalog_name = table.catalog.lower() if table.catalog else None

            # CTE references are temporary query aliases,
            # not physical database tables.
            if (
                table_name in cte_names
                and schema_name is None
                and catalog_name is None
            ):
                continue

            if catalog_name:
                return {
                    "valid": False,
                    "message": "Không cho phép truy cập database khác."
                }

            if schema_name != ALLOWED_SCHEMA:
                return {
                    "valid": False,
                    "message": (
                        f"Không được truy cập schema: "
                        f"{schema_name or 'không xác định'}"
                    )
                }

            allowed_objects = ALLOWED_TABLES | ALLOWED_VIEWS

            if table_name not in allowed_objects:
                return {
                    "valid": False,
                    "message": (
                        f"Không được truy cập bảng hoặc View: {table_name}"
                    )
                }


        return {
            "valid": True,
            "message": "SQL hợp lệ.",
            "sql": tree.sql(dialect="postgres")
        }

    except Exception as e:
        return {
            "valid": False,
            "message": f"SQL không hợp lệ: {str(e)}"
        }
