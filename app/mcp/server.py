from sqlalchemy import text
from app.mcp.snowflake_engine import create_snowflake_engine
from app.mcp.sql_builder import build_sql


from app.mcp.snowflake_connection import get_snowflake_connection
from app.mcp.sql_builder import build_sql
from app.semantic.semantic_model import SEMANTIC_MODEL


class SnowflakeMCPServer:
    def run_analytics(self, intent):
        sql = build_sql(intent, SEMANTIC_MODEL)
        print("🧾 SQL GENERATED:\n", sql)

        conn = get_snowflake_connection()
        cur = conn.cursor()

        try:
            cur.execute(sql)
            columns = [c[0].lower() for c in cur.description]
            rows = cur.fetchall()
            return [dict(zip(columns, row)) for row in rows]
        finally:
            cur.close()
            conn.close()



# class SnowflakeMCPServer:
#     def __init__(self):
#         self.engine = create_snowflake_engine()

#     def run_analytics(self, intent):
#         sql = build_sql(intent)
#         print("🧾 SQL:\n", sql)

#         with self.engine.connect() as conn:
#             rows = conn.execute(text(sql)).fetchall()

#         return [dict(r._mapping) for r in rows]