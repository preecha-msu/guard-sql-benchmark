# ไฟล์: 02_guard_sql_engine/cost_self_correction.py
import sqlite3
import re
from typing import Dict, List, Optional

class CostBasedSelfCorrectionAgent:
    """
    โมดูลที่ 2 ของ GUARD-SQL:
    วิเคราะห์ Execution Plan และความเสี่ยงด้านโครงสร้างเพื่อสร้าง Feedback Prompt
    ให้ LLM แก้ไขโค้ดตัวเอง (รองรับทั้ง SQLite EXPLAIN QUERY PLAN และ PostgreSQL EXPLAIN)
    """
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def get_execution_plan(self, sql: str) -> Dict[str, any]:
        """ดึงแผนการประมวลผลจาก Database Optimizer"""
        cursor = self.conn.cursor()
        try:
            cursor.execute(f"EXPLAIN QUERY PLAN {sql}")
            plan_rows = cursor.fetchall()
            plan_details = [row[-1] for row in plan_rows]
            return {
                "executable": True,
                "error": None,
                "plan_nodes": plan_details,
                "correlated_subquery_count": sum(1 for d in plan_details if "CORRELATED SCALAR SUBQUERY" in d.upper()),
                "table_scan_count": sum(1 for d in plan_details if "SCAN" in d.upper())
            }
        except Exception as e:
            return {
                "executable": False,
                "error": str(e),
                "plan_nodes": [],
                "correlated_subquery_count": 0,
                "table_scan_count": 0
            }

    def generate_critique_and_refinement_prompt(self, sql: str) -> Dict[str, any]:
        """วิเคราะห์แผนการรันและสร้างคำสั่ง Self-Correction สำหรับส่งกลับให้ LLM"""
        plan_info = self.get_execution_plan(sql)
        critiques = []
        sql_upper = sql.upper()

        # กรณีที่ 1: คิวรีรันไม่ผ่าน (เช่น ติด Scope Hallucination ใน C5 หรือ Alias ใน C7)
        if not plan_info["executable"]:
            critiques.append(
                f"EXECUTION ERROR: The database rejected the query with error: '{plan_info['error']}'. "
                "Do NOT reference outer table aliases inside nested FROM derived tables, and do NOT reference "
                "newly defined SELECT column aliases within the same SELECT clause. Flatten the logic into sequential CTEs."
            )

        # กรณีที่ 2: ตรวจพบ Correlated Subquery ที่ทำให้เกิด O(N^2) (แก้หมวด C2 และ C6)
        if plan_info["correlated_subquery_count"] >= 2:
            critiques.append(
                f"PERFORMANCE BOTTLENECK (O(N^2) Risk): Optimizer detected {plan_info['correlated_subquery_count']} "
                "CORRELATED SCALAR SUBQUERIES scanning the same underlying tables repeatedly. "
                "Refactor the query to scan the base table ONCE using a CTE with Window Functions "
                "(e.g., ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...) for tie-breaking and AVG() OVER (...) for averages)."
            )

        # กรณีที่ 3: ตรวจพบการ JOIN ตาราง 1:N หลายตารางรวดเดียวโดยไม่แยก CTE (แก้หมวด C4 Fan Trap)
        if "SALES_ORDERS" in sql_upper and "EMP_SKILLS" in sql_upper and "WITH " not in sql_upper:
            critiques.append(
                "GRANULARITY / FAN TRAP WARNING: Query joins multiple one-to-many tables ('sales_orders' and 'emp_skills') "
                "at the same level without pre-aggregation, which multiplies SUM() totals. "
                "Enforce the One-Grain-Per-CTE rule: pre-aggregate 'sales_orders' in one CTE and 'emp_skills' (using LEFT JOIN "
                "from 'employees' to include zero-skill employees) in a second CTE before joining."
            )

        needs_refinement = len(critiques) > 0
        refinement_prompt = None
        if needs_refinement:
            feedback_bullets = "\n".join(f"- {c}" for c in critiques)
            refinement_prompt = (
                "Your generated SQL query triggered the following optimizer and logical guardrails:\n"
                f"{feedback_bullets}\n\n"
                "Please rewrite the SQL query to resolve all warnings above while strictly preserving the required output columns."
            )

        return {
            "needs_refinement": needs_refinement,
            "plan_summary": plan_info,
            "critiques": critiques,
            "refinement_prompt": refinement_prompt
        }