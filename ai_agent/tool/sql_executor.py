
from ai_agent.tools.product_analytics import get_db_connection
from ai_agent.tools.sql_guard import validate_sql
from ai_agent.tools.product_analytics import (
    get_db_connection,
    normalize_value
)


MAX_ROWS = 500
STATEMENT_TIMEOUT_MS = 5000


def execute_readonly_sql(sql: str) -> dict:
    """
    Validate and execute an approved read-only SQL query.
    """

    # Step 1: Validate SQL.
    validation = validate_sql(sql)

    if not validation["valid"]:
        return {
            "success": False,
            "stage": "validation",
            "message": validation["message"]
        }

    safe_sql = validation["sql"]

    connection = None

    try:
        # Step 2: Connect to PostgreSQL.
        connection = get_db_connection()

        # Step 3: Start a read-only transaction.
        connection.set_session(readonly=True)

        with connection.cursor() as cursor:

            # Step 4: Limit query execution time.
            cursor.execute(
                "SELECT set_config('statement_timeout', %s, true)",
                (f"{STATEMENT_TIMEOUT_MS}ms",)
            )

            # Step 5: Execute validated SQL.
            cursor.execute(safe_sql)

            columns = [
                description[0]
                for description in cursor.description
            ]

            # Step 6: Fetch at most MAX_ROWS + 1.
            rows = cursor.fetchmany(MAX_ROWS + 1)

            truncated = len(rows) > MAX_ROWS
            rows = rows[:MAX_ROWS]

            data = [
                {
                    column: normalize_value(value)
                    for column, value in zip(columns, row)
                }
                for row in rows
            ]

            return {
                "success": True,
                "row_count": len(data),
                "truncated": truncated,
                "data": data
            }

    except Exception as e:
        print(f"SQL execution error: {e}")

        return {
            "success": False,
            "stage": "execution",
            "message": "Không thể thực thi truy vấn SQL."
        }

    finally:
        if connection is not None:
            connection.rollback()
            connection.close()
