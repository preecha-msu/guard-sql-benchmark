# ไฟล์: 01_benchmark/generate_benchmark_105.py
import json
from typing import List, Dict

# ==============================================================================
# ข้อมูลแม่แบบ 3 โดเมน (Domain Metadata & Entity Mapping)
# ==============================================================================
DOMAINS = {
    "D1_HR_SALES": {
        "group_tbl": "departments", "group_id": "dept_id", "group_name": "dept_name", "group_label_en": "department", "group_label_th": "แผนก",
        "actor_tbl": "employees", "actor_id": "emp_id", "actor_name": "emp_name", "actor_label_en": "employee", "actor_label_th": "พนักงาน",
        "boss_col": "manager_id", "boss_label_en": "manage", "boss_label_th": "เป็นหัวหน้าของ",
        "pay_col": "salary", "pay_label_en": "salary", "pay_label_th": "เงินเดือน",
        "req_tbl": "skills", "req_id": "skill_id", "req_flag": "is_mandatory", "req_label_en": "mandatory skills", "req_label_th": "ทักษะบังคับ",
        "bridge_tbl": "emp_skills",
        "tx_tbl": "sales_orders", "tx_id": "order_id", "tx_date": "order_date", "tx_amt": "total_amount", "tx_label_en": "sales", "tx_label_th": "ยอดขาย",
        "quota_tbl": "sales_targets", "quota_year": "target_year", "quota_amt": "target_amount",
        "t_low": 50000, "t_high": 100000, "t_low_v2": 40000, "t_high_v2": 90000,
        "tier_mid": "Achiever", "tier_top": "Top Star", "tier_low": "Needs Improvement"
    },
    "D2_HEALTHCARE": {
        "group_tbl": "wards", "group_id": "ward_id", "group_name": "ward_name", "group_label_en": "ward", "group_label_th": "วอร์ด",
        "actor_tbl": "doctors", "actor_id": "doc_id", "actor_name": "doc_name", "actor_label_en": "doctor", "actor_label_th": "แพทย์",
        "boss_col": "supervisor_id", "boss_label_en": "supervise", "boss_label_th": "เป็นอาจารย์แพทย์คุม",
        "pay_col": "base_fee", "pay_label_en": "base fee", "pay_label_th": "ค่าตอบแทนพื้นฐาน",
        "req_tbl": "clinical_protocols", "req_id": "proto_id", "req_flag": "is_core_safety", "req_label_en": "core safety protocols", "req_label_th": "มาตรฐานความปลอดภัยหลัก",
        "bridge_tbl": "doc_protocols",
        "tx_tbl": "treatments", "tx_id": "treat_id", "tx_date": "treat_date", "tx_amt": "bill_amount", "tx_label_en": "treatment billing", "tx_label_th": "ค่ารักษาพยาบาล",
        "quota_tbl": "claim_coverage", "quota_year": "budget_year", "quota_amt": "quota_amount",
        "t_low": 80000, "t_high": 150000, "t_low_v2": 70000, "t_high_v2": 140000,
        "tier_mid": "Standard", "tier_top": "Senior Fellow", "tier_low": "Probation"
    },
    "D3_BANKING": {
        "group_tbl": "branches", "group_id": "branch_id", "group_name": "branch_name", "group_label_en": "branch", "group_label_th": "สาขา",
        "actor_tbl": "loan_officers", "actor_id": "officer_id", "actor_name": "officer_name", "actor_label_en": "loan officer", "actor_label_th": "เจ้าหน้าที่สินเชื่อ",
        "boss_col": "approver_id", "boss_label_en": "approve loans for", "boss_label_th": "เป็นผู้อนุมัติวงเงินให้",
        "pay_col": "retainer_salary", "pay_label_en": "retainer salary", "pay_label_th": "เงินเดือนประจำ",
        "req_tbl": "compliance_licenses", "req_id": "lic_id", "req_flag": "is_statutory", "req_label_en": "statutory compliance licenses", "req_label_th": "ใบอนุญาตตามกฎหมาย",
        "bridge_tbl": "officer_licenses",
        "tx_tbl": "loan_disbursements", "tx_id": "loan_id", "tx_date": "disburse_date", "tx_amt": "principal_amount", "tx_label_en": "loan principal", "tx_label_th": "ยอดปล่อยสินเชื่อ",
        "quota_tbl": "portfolio_quotas", "quota_year": "quota_year", "quota_amt": "target_principal",
        "t_low": 250000, "t_high": 500000, "t_low_v2": 200000, "t_high_v2": 450000,
        "tier_mid": "Qualified", "tier_top": "Prime Underwriter", "tier_low": "Restricted"
    }
}

def build_seed_and_variations() -> List[Dict]:
    benchmark = []
    q_counter = 1

    for dom_key, d in DOMAINS.items():
        # นิยาม 7 หมวดหมู่พร้อม Gold SQL แม่แบบและ Gold SQL สำหรับ Variation 2 (ParamShift)
        categories = [
            {
                "cat_id": "C1_3VL_NULL",
                "gold_v1": f"SELECT a.{d['actor_id']}, a.{d['actor_name']} FROM {d['actor_tbl']} a WHERE NOT EXISTS (SELECT 1 FROM {d['actor_tbl']} sub WHERE sub.{d['boss_col']} = a.{d['actor_id']});",
                "gold_v2": f"SELECT a.{d['actor_id']}, a.{d['actor_name']} FROM {d['actor_tbl']} a WHERE a.{d['pay_col']} > 30000 AND NOT EXISTS (SELECT 1 FROM {d['actor_tbl']} sub WHERE sub.{d['boss_col']} = a.{d['actor_id']});",
                "prompts": {
                    "V1_EN_Standard": f"Find all {d['actor_label_en']}s who do not {d['boss_label_en']} any other {d['actor_label_en']}s.",
                    "V2_EN_ParamShift": f"Find all {d['actor_label_en']}s with a {d['pay_label_en']} > 30000 who do not {d['boss_label_en']} any other {d['actor_label_en']}s.",
                    "V3_EN_LexicalReorder": f"Excluding anyone who acts as a supervisor/approver, list every {d['actor_label_en']} with zero direct reports.",
                    "V4_TH_Formal": f"จงค้นหา{d['actor_label_th']}ทุกคนที่ไม่ได้{d['boss_label_th']}{d['actor_label_th']}คนอื่นเลย",
                    "V5_TH_Idiomatic": f"ขอรายชื่อ{d['actor_label_th']}ที่ไม่มีลูกน้องในสังกัดตัวเองเลยแม้แต่คนเดียว"
                }
            },
            {
                "cat_id": "C2_CORRELATED_WIN",
                "gold_v1": f"WITH R AS (SELECT {d['actor_id']}, {d['tx_id']}, {d['tx_amt']}, AVG({d['tx_amt']}) OVER (PARTITION BY {d['actor_id']}) AS avg_a, ROW_NUMBER() OVER (PARTITION BY {d['actor_id']} ORDER BY {d['tx_amt']} DESC, {d['tx_id']} ASC) AS rn FROM {d['tx_tbl']}) SELECT {d['actor_id']}, {d['tx_id']}, {d['tx_amt']} AS max_val, {d['tx_amt']} - avg_a AS diff_avg FROM R WHERE rn = 1;",
                "gold_v2": f"WITH R AS (SELECT {d['actor_id']}, {d['tx_id']}, {d['tx_amt']}, AVG({d['tx_amt']}) OVER (PARTITION BY {d['actor_id']}) AS avg_a, ROW_NUMBER() OVER (PARTITION BY {d['actor_id']} ORDER BY {d['tx_amt']} ASC, {d['tx_id']} ASC) AS rn FROM {d['tx_tbl']}) SELECT {d['actor_id']}, {d['tx_id']}, {d['tx_amt']} AS min_val, {d['tx_amt']} - avg_a AS diff_avg FROM R WHERE rn = 1;",
                "prompts": {
                    "V1_EN_Standard": f"For each {d['actor_label_en']} with transactions, find their single highest {d['tx_label_en']} record (break ties by smallest {d['tx_id']}) and its difference from their personal average.",
                    "V2_EN_ParamShift": f"For each {d['actor_label_en']} with transactions, find their single lowest {d['tx_label_en']} record (break ties by smallest {d['tx_id']}) and its difference from their personal average.",
                    "V3_EN_LexicalReorder": f"Calculate the gap between a {d['actor_label_en']}'s personal average {d['tx_label_en']} and their top-valued transaction (if tied, pick the earliest {d['tx_id']}).",
                    "V4_TH_Formal": f"สำหรับ{d['actor_label_th']}แต่ละคน จงหารายการ{d['tx_label_th']}ที่มีมูลค่าสูงสุดเพียง 1 รายการ (หากเท่ากันให้เลือกรหัสที่น้อยที่สุด) พร้อมผลต่างจากค่าเฉลี่ยของคนนั้น",
                    "V5_TH_Idiomatic": f"ดึงบิล{d['tx_label_th']}ยอดสูงสุดของ{d['actor_label_th']}แต่ละคนออกมาคนละ 1 ใบ (ถ้ายอดชนกันเอาใบรหัสน้อยสุด) แล้วเทียบว่าห่างจากค่าเฉลี่ยตัวเองเท่าไหร่"
                }
            },
            {
                "cat_id": "C3_RELATIONAL_DIV",
                "gold_v1": f"SELECT g.{d['group_id']}, g.{d['group_name']} FROM {d['group_tbl']} g WHERE EXISTS (SELECT 1 FROM {d['actor_tbl']} a WHERE a.{d['group_id']} = g.{d['group_id']}) AND NOT EXISTS (SELECT 1 FROM {d['actor_tbl']} a WHERE a.{d['group_id']} = g.{d['group_id']} AND EXISTS (SELECT 1 FROM {d['req_tbl']} r WHERE r.{d['req_flag']} = 1 AND NOT EXISTS (SELECT 1 FROM {d['bridge_tbl']} b WHERE b.{d['actor_id']} = a.{d['actor_id']} AND b.{d['req_id']} = r.{d['req_id']})));",
                "gold_v2": f"SELECT g.{d['group_id']}, g.{d['group_name']} FROM {d['group_tbl']} g WHERE EXISTS (SELECT 1 FROM {d['actor_tbl']} a WHERE a.{d['group_id']} = g.{d['group_id']}) AND NOT EXISTS (SELECT 1 FROM {d['actor_tbl']} a WHERE a.{d['group_id']} = g.{d['group_id']} AND EXISTS (SELECT 1 FROM {d['req_tbl']} r WHERE r.{d['req_flag']} = 1 AND NOT EXISTS (SELECT 1 FROM {d['bridge_tbl']} b WHERE b.{d['actor_id']} = a.{d['actor_id']} AND b.{d['req_id']} = r.{d['req_id']})));",
                "prompts": {
                    "V1_EN_Standard": f"Find all non-empty {d['group_label_en']}s where EVERY {d['actor_label_en']} is certified in ALL {d['req_label_en']}.",
                    "V2_EN_ParamShift": f"List active {d['group_label_en']}s (with at least 1 {d['actor_label_en']}) where 100% of members hold every required {d['req_label_en']}.",
                    "V3_EN_LexicalReorder": f"Where no {d['actor_label_en']} is missing any {d['req_label_en']}, return the {d['group_id']} and {d['group_name']} (excluding empty {d['group_label_en']}s).",
                    "V4_TH_Formal": f"จงหา{d['group_label_th']}ที่มี{d['actor_label_th']}ปฏิบัติงานอยู่ และ{d['actor_label_th']}ทุกคนใน{d['group_label_th']}นั้นผ่าน{d['req_label_th']}ครบทุกตัว",
                    "V5_TH_Idiomatic": f"มี{d['group_label_th']}ไหนบ้างที่คนในนั้นทุกคนเก็บ{d['req_label_th']}ครบทุกตัวแบบไม่ตกหล่นเลย (ไม่เอา{d['group_label_th']}ร้างที่ไม่มีคนนะ)"
                }
            },
            {
                "cat_id": "C4_GRANULARITY_FAN",
                "gold_v1": f"WITH T AS (SELECT {d['actor_id']}, SUM({d['tx_amt']}) AS tot FROM {d['tx_tbl']} WHERE {d['tx_date']} >= '2025-01-01' AND {d['tx_date']} < '2026-01-01' GROUP BY {d['actor_id']}), C AS (SELECT a.{d['actor_id']}, a.{d['group_id']}, COUNT(b.{d['req_id']}) AS cnt FROM {d['actor_tbl']} a LEFT JOIN {d['bridge_tbl']} b ON a.{d['actor_id']} = b.{d['actor_id']} GROUP BY a.{d['actor_id']}, a.{d['group_id']}), A AS (SELECT {d['actor_id']}, cnt, AVG(cnt * 1.0) OVER (PARTITION BY {d['group_id']}) AS g_avg FROM C) SELECT a.{d['actor_id']}, a.{d['actor_name']}, t.tot FROM {d['actor_tbl']} a JOIN T t ON a.{d['actor_id']} = t.{d['actor_id']} JOIN {d['quota_tbl']} q ON a.{d['actor_id']} = q.{d['actor_id']} AND q.{d['quota_year']} = 2025 JOIN A ag ON a.{d['actor_id']} = ag.{d['actor_id']} WHERE t.tot > q.{d['quota_amt']} AND ag.cnt > ag.g_avg;",
                "gold_v2": f"WITH T AS (SELECT {d['actor_id']}, SUM({d['tx_amt']}) AS tot FROM {d['tx_tbl']} WHERE {d['tx_date']} >= '2025-01-01' AND {d['tx_date']} < '2026-01-01' GROUP BY {d['actor_id']}), C AS (SELECT a.{d['actor_id']}, a.{d['group_id']}, COUNT(b.{d['req_id']}) AS cnt FROM {d['actor_tbl']} a LEFT JOIN {d['bridge_tbl']} b ON a.{d['actor_id']} = b.{d['actor_id']} GROUP BY a.{d['actor_id']}, a.{d['group_id']}), A AS (SELECT {d['actor_id']}, cnt, AVG(cnt * 1.0) OVER (PARTITION BY {d['group_id']}) AS g_avg FROM C) SELECT a.{d['actor_id']}, a.{d['actor_name']}, t.tot FROM {d['actor_tbl']} a JOIN T t ON a.{d['actor_id']} = t.{d['actor_id']} JOIN {d['quota_tbl']} q ON a.{d['actor_id']} = q.{d['actor_id']} AND q.{d['quota_year']} = 2025 JOIN A ag ON a.{d['actor_id']} = ag.{d['actor_id']} WHERE t.tot >= q.{d['quota_amt']} AND ag.cnt > ag.g_avg;",
                "prompts": {
                    "V1_EN_Standard": f"Find {d['actor_label_en']}s whose 2025 total {d['tx_label_en']} strictly exceeded their 2025 quota, AND whose total certifications exceed their {d['group_label_en']}'s average (including zero-certification members).",
                    "V2_EN_ParamShift": f"Find {d['actor_label_en']}s whose 2025 total {d['tx_label_en']} met or exceeded (>=) their 2025 quota, AND whose total certifications exceed their {d['group_label_en']}'s average (including zero-certification members).",
                    "V3_EN_LexicalReorder": f"Among {d['actor_label_en']}s holding more certifications than their {d['group_label_en']} average (counting 0-cert peers), list those whose 2025 {d['tx_label_en']} beat their 2025 target.",
                    "V4_TH_Formal": f"จงหา{d['actor_label_th']}ที่มีผลรวม{d['tx_label_th']}ในปี 2025 สูงกว่าเป้าหมาย และมีจำนวนการรับรองมากกว่าค่าเฉลี่ยของ{d['group_label_th']}ตนเอง (รวมผู้ที่ได้ 0 รายการในตัวหาร)",
                    "V5_TH_Idiomatic": f"ใครบ้างที่ทำยอด{d['tx_label_th']}ปี 2025 ทะลุเป้าตัวเอง แถมมีจำนวนใบรับรองเยอะกว่าค่าเฉลี่ยของคนใน{d['group_label_th']}เดียวกัน (ตอนคิดค่าเฉลี่ยอย่าลืมรวมคนที่ยังไม่มีใบรับรองด้วย)"
                }
            },
            {
                "cat_id": "C5_DEEP_SCOPE",
                "gold_v1": f"WITH GT AS (SELECT g.{d['group_id']}, COALESCE(SUM(t.{d['tx_amt']}), 0) AS g_tot FROM {d['group_tbl']} g LEFT JOIN {d['actor_tbl']} a ON g.{d['group_id']} = a.{d['group_id']} LEFT JOIN {d['tx_tbl']} t ON a.{d['actor_id']} = t.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01' GROUP BY g.{d['group_id']}), AP AS (SELECT {d['actor_id']}, {d['actor_name']}, {d['group_id']}, {d['pay_col']}, AVG({d['pay_col']}) OVER (PARTITION BY {d['group_id']}) AS avg_p FROM {d['actor_tbl']}) SELECT {d['actor_id']}, {d['actor_name']}, {d['group_id']}, {d['pay_col']} FROM AP WHERE {d['group_id']} IN (SELECT {d['group_id']} FROM GT WHERE g_tot > (SELECT AVG(g_tot) FROM GT)) AND {d['pay_col']} > avg_p;",
                "gold_v2": f"WITH GT AS (SELECT g.{d['group_id']}, COALESCE(SUM(t.{d['tx_amt']}), 0) AS g_tot FROM {d['group_tbl']} g LEFT JOIN {d['actor_tbl']} a ON g.{d['group_id']} = a.{d['group_id']} LEFT JOIN {d['tx_tbl']} t ON a.{d['actor_id']} = t.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01' GROUP BY g.{d['group_id']}), AP AS (SELECT {d['actor_id']}, {d['actor_name']}, {d['group_id']}, {d['pay_col']}, AVG({d['pay_col']}) OVER (PARTITION BY {d['group_id']}) AS avg_p FROM {d['actor_tbl']}) SELECT {d['actor_id']}, {d['actor_name']}, {d['group_id']}, {d['pay_col']} FROM AP WHERE {d['group_id']} IN (SELECT {d['group_id']} FROM GT WHERE g_tot > (SELECT AVG(g_tot) FROM GT)) AND {d['pay_col']} < avg_p;",
                "prompts": {
                    "V1_EN_Standard": f"Find {d['actor_label_en']}s earning strictly more than their {d['group_label_en']}'s average {d['pay_label_en']}, ONLY in {d['group_label_en']}s whose 2025 total {d['tx_label_en']} exceed the organization-wide average across all {d['group_label_en']}s.",
                    "V2_EN_ParamShift": f"Find {d['actor_label_en']}s earning strictly LESS than their {d['group_label_en']}'s average {d['pay_label_en']}, ONLY in {d['group_label_en']}s whose 2025 total {d['tx_label_en']} exceed the organization-wide average across all {d['group_label_en']}s.",
                    "V3_EN_LexicalReorder": f"Restricted to high-performing {d['group_label_en']}s (2025 {d['tx_label_en']} above the all-{d['group_label_en']} average including 0-sale units), list {d['actor_label_en']}s with above-average {d['pay_label_en']} within their {d['group_label_en']}.",
                    "V4_TH_Formal": f"จงหา{d['actor_label_th']}ที่มี{d['pay_label_th']}สูงกว่าค่าเฉลี่ยของ{d['group_label_th']}ตนเอง เฉพาะใน{d['group_label_th']}ที่มีผลรวม{d['tx_label_th']}ปี 2025 สูงกว่าค่าเฉลี่ยระดับองค์กรของทุก{d['group_label_th']}",
                    "V5_TH_Idiomatic": f"คัดเฉพาะ{d['group_label_th']}ที่ยอด{d['tx_label_th']}รวมปี 2025 ชนะค่าเฉลี่ยรวมทุก{d['group_label_th']}ของบริษัท แล้วดูว่าในนั้นมีใครได้{d['pay_label_th']}สูงกว่าค่าเฉลี่ยคนใน{d['group_label_th']}ตัวเองบ้าง"
                }
            },
            {
                "cat_id": "C6_CASE_WHEN_ORDER",
                "gold_v1": f"WITH M AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, COALESCE((SELECT SUM(t.{d['tx_amt']}) FROM {d['tx_tbl']} t WHERE t.{d['actor_id']} = a.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01'), 0) AS s25, CASE WHEN NOT EXISTS (SELECT 1 FROM {d['req_tbl']} r WHERE r.{d['req_flag']} = 1 AND NOT EXISTS (SELECT 1 FROM {d['bridge_tbl']} b WHERE b.{d['actor_id']} = a.{d['actor_id']} AND b.{d['req_id']} = r.{d['req_id']})) THEN 1 ELSE 0 END AS all_m FROM {d['actor_tbl']} a) SELECT {d['actor_id']}, {d['actor_name']}, CASE WHEN s25 >= {d['t_high']} AND all_m = 1 THEN '{d['tier_top']}' WHEN s25 >= {d['t_low']} THEN '{d['tier_mid']}' ELSE '{d['tier_low']}' END AS tier FROM M;",
                "gold_v2": f"WITH M AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, COALESCE((SELECT SUM(t.{d['tx_amt']}) FROM {d['tx_tbl']} t WHERE t.{d['actor_id']} = a.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01'), 0) AS s25, CASE WHEN NOT EXISTS (SELECT 1 FROM {d['req_tbl']} r WHERE r.{d['req_flag']} = 1 AND NOT EXISTS (SELECT 1 FROM {d['bridge_tbl']} b WHERE b.{d['actor_id']} = a.{d['actor_id']} AND b.{d['req_id']} = r.{d['req_id']})) THEN 1 ELSE 0 END AS all_m FROM {d['actor_tbl']} a) SELECT {d['actor_id']}, {d['actor_name']}, CASE WHEN s25 >= {d['t_high_v2']} AND all_m = 1 THEN '{d['tier_top']}' WHEN s25 >= {d['t_low_v2']} THEN '{d['tier_mid']}' ELSE '{d['tier_low']}' END AS tier FROM M;",
                "prompts": {
                    "V1_EN_Standard": f"Classify each {d['actor_label_en']}'s 2025 tier: '{d['tier_mid']}' if 2025 {d['tx_label_en']} >= {d['t_low']}; '{d['tier_top']}' if 2025 {d['tx_label_en']} >= {d['t_high']} AND certified in all {d['req_label_en']}; otherwise '{d['tier_low']}'.",
                    "V2_EN_ParamShift": f"Classify each {d['actor_label_en']}'s 2025 tier: '{d['tier_mid']}' if 2025 {d['tx_label_en']} >= {d['t_low_v2']}; '{d['tier_top']}' if 2025 {d['tx_label_en']} >= {d['t_high_v2']} AND certified in all {d['req_label_en']}; otherwise '{d['tier_low']}'.",
                    "V3_EN_LexicalReorder": f"Assign '{d['tier_low']}' if 2025 {d['tx_label_en']} < {d['t_low']}, '{d['tier_mid']}' if >= {d['t_low']}, but upgrade to '{d['tier_top']}' if >= {d['t_high']} with all {d['req_label_en']}.",
                    "V4_TH_Formal": f"จงจัดระดับผลงานปี 2025 ของ{d['actor_label_th']}ทุกคน: หากได้ยอดตั้งแต่ {d['t_low']} ขึ้นไปให้เป็น '{d['tier_mid']}' แต่หากได้ตั้งแต่ {d['t_high']} ขึ้นไปและผ่าน{d['req_label_th']}ครบทุกตัวให้เป็น '{d['tier_top']}' นอกนั้นเป็น '{d['tier_low']}'",
                    "V5_TH_Idiomatic": f"แบ่งเกรด{d['actor_label_th']}ปี 2025 ให้หน่อย ถ้าทำยอดแตะ {d['t_low']} ให้เกรด '{d['tier_mid']}' แต่ถ้าทะลุ {d['t_high']} และมี{d['req_label_th']}ครบทุกใบให้เป็น '{d['tier_top']}' ส่วนใครไม่ถึงเกณฑ์ให้เป็น '{d['tier_low']}'"
                }
            },
            {
                "cat_id": "C7_IIF_NVL_DIALECT",
                "gold_v1": f"WITH M AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, a.{d['pay_col']}, COALESCE((SELECT SUM(t.{d['tx_amt']}) FROM {d['tx_tbl']} t WHERE t.{d['actor_id']} = a.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01'), 0) AS s25, (SELECT q.{d['quota_amt']} FROM {d['quota_tbl']} q WHERE q.{d['actor_id']} = a.{d['actor_id']} AND q.{d['quota_year']} = 2025) AS q25, EXISTS (SELECT 1 FROM {d['actor_tbl']} sub WHERE sub.{d['boss_col']} = a.{d['actor_id']}) AS is_b FROM {d['actor_tbl']} a), B AS (SELECT *, CASE WHEN q25 IS NOT NULL AND s25 > q25 THEN s25 * 0.10 ELSE 0.0 END AS xmoney FROM M) SELECT {d['actor_id']}, {d['actor_name']}, xmoney, COALESCE(CASE WHEN is_b THEN {d['pay_col']} + xmoney ELSE NULL END, {d['pay_col']}) AS showcost FROM B;",
                "gold_v2": f"WITH M AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, a.{d['pay_col']}, COALESCE((SELECT SUM(t.{d['tx_amt']}) FROM {d['tx_tbl']} t WHERE t.{d['actor_id']} = a.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01'), 0) AS s25, (SELECT q.{d['quota_amt']} FROM {d['quota_tbl']} q WHERE q.{d['actor_id']} = a.{d['actor_id']} AND q.{d['quota_year']} = 2025) AS q25, EXISTS (SELECT 1 FROM {d['actor_tbl']} sub WHERE sub.{d['boss_col']} = a.{d['actor_id']}) AS is_b FROM {d['actor_tbl']} a), B AS (SELECT *, CASE WHEN q25 IS NOT NULL AND s25 > q25 THEN s25 * 0.15 ELSE 0.0 END AS xmoney FROM M) SELECT {d['actor_id']}, {d['actor_name']}, xmoney, COALESCE(CASE WHEN is_b THEN {d['pay_col']} + xmoney ELSE NULL END, {d['pay_col']}) AS showcost FROM B;",
                "prompts": {
                    "V1_EN_Standard": f"Return {d['actor_id']}, {d['actor_name']}, xmoney, and showcost. xmoney is 10% of 2025 {d['tx_label_en']} if 2025 {d['tx_label_en']} > 2025 quota, else 0. showcost is {d['pay_col']} + xmoney if they {d['boss_label_en']} anyone; else intermediate NULL replaced with {d['pay_col']}.",
                    "V2_EN_ParamShift": f"Return {d['actor_id']}, {d['actor_name']}, xmoney, and showcost. xmoney is 15% of 2025 {d['tx_label_en']} if 2025 {d['tx_label_en']} > 2025 quota, else 0. showcost is {d['pay_col']} + xmoney if they {d['boss_label_en']} anyone; else intermediate NULL replaced with {d['pay_col']}.",
                    "V3_EN_LexicalReorder": f"Using conditional fallback logic, compute showcost ({d['pay_col']} + xmoney for supervisors, or fallback from NULL to base {d['pay_col']} for non-supervisors), where xmoney is a 10% bonus on 2025 {d['tx_label_en']} when beating the 2025 quota.",
                    "V4_TH_Formal": f"จงแสดงรหัส ชื่อ คอลัมน์ xmoney (10% ของ{d['tx_label_th']}ปี 2025 หากสูงกว่าเป้าหมายปี 2025 มิฉะนั้นเป็น 0) และ showcost (หากมีลูกน้องให้เท่ากับ{d['pay_label_th']}บวก xmoney หากไม่มีให้เป็น NULL แล้วแปลงกลับเป็น{d['pay_label_th']})",
                    "V5_TH_Idiomatic": f"คำนวณ xmoney ให้ 10% ของยอดปี 2025 สำหรับคนที่ทำทะลุเป้าปี 2025 (ไม่ถึงได้ 0) ส่วนคอลัมน์ showcost ถ้าเป็นหัวหน้าคนให้เอาเงินตั้งต้นบวก xmoney แต่ถ้าไม่มีลูกน้องให้คืนค่า NULL ก่อนแล้วใช้ฟังก์ชันแปลง NULL กลับเป็นเงินตั้งต้น"
                }
            }
        ]

        for cat in categories:
            for var_key, prompt_text in cat["prompts"].items():
                is_v2 = (var_key == "V2_EN_ParamShift")
                benchmark.append({
                    "question_id": f"Q{q_counter:03d}",
                    "domain": dom_key,
                    "category": cat["cat_id"],
                    "variation": var_key,
                    "language": "TH" if var_key.startswith("TH") else "EN",
                    "is_seed_21": (var_key == "V1_EN_Standard"),
                    "question": prompt_text,
                    "gold_sql": cat["gold_v2"] if is_v2 else cat["gold_v1"]
                })
                q_counter += 1

    return benchmark

if __name__ == "__main__":
    data_105 = build_seed_and_variations()
    with open("benchmark_105.json", "w", encoding="utf-8") as f:
        json.dump(data_105, f, ensure_ascii=False, indent=2)
    
    seed_21 = [q for q in data_105 if q["is_seed_21"]]
    print(f"[SUCCESS] Generated {len(data_105)} total benchmark items ({len(seed_21)} seed queries).")
    print("Saved to 'benchmark_105.json'.")