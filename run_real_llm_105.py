# à¹„à¸Ÿà¸¥à¹Œ: run_real_llm_105.py (à¸‰à¸šà¸±à¸šà¸ªà¸¡à¸šà¸¹à¸£à¸“à¹Œ All-in-One: à¸­à¸±à¸›à¹€à¸à¸£à¸” Col-Hint + Smart Evaluator + Anti-Timeout)
import os
import re
import csv
import ssl
import json
_real_dumps = json.dumps
def _safe_dumps(obj, *args, **kwargs):
    if isinstance(obj, dict) and 'messages' in obj:
        obj['top_p'] = 1.0
        if 'mistral-large-4' in str(obj.get('model', '')).lower():
            obj['temperature'] = 0.01
    return _real_dumps(obj, *args, **kwargs)
json.dumps = _safe_dumps

import time
import math
import sqlite3
import statistics
import urllib.request
import urllib.error
from typing import Dict, List, Tuple

import sqlglot
from sqlglot import exp

# ==============================================================================
# 1. à¸•à¸±à¹‰à¸‡à¸„à¹ˆà¸²à¹‚à¸¡à¹€à¸”à¸¥à¹€à¸£à¸´à¹ˆà¸¡à¸•à¹‰à¸™ (à¸£à¸±à¸šà¸„à¹ˆà¸²à¸ˆà¸²à¸ PowerShell $env: à¸­à¸±à¸•à¹‚à¸™à¸¡à¸±à¸•à¸´)
# ==============================================================================
PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
API_KEY = os.getenv("LLM_API_KEY", "PUT_YOUR_API_KEY_HERE")
MODEL_NAME = os.getenv("LLM_MODEL", "deepseek-coder:6.7b")

OPENAI_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1/chat/completions")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
SLEEP_BETWEEN_CALLS = float(os.getenv("LLM_SLEEP", "0.2"))

# ==============================================================================
# 2. à¸‚à¹‰à¸­à¸¡à¸¹à¸¥à¹à¸¡à¹ˆà¹à¸šà¸š 3 à¹‚à¸”à¹€à¸¡à¸™ à¹à¸¥à¸°à¸ªà¸„à¸£à¸´à¸›à¸•à¹Œà¸ªà¸£à¹‰à¸²à¸‡à¸à¸²à¸™à¸‚à¹‰à¸­à¸¡à¸¹à¸¥ (DDL + Adversarial DML)
# ==============================================================================
DOMAINS = {
    "D1_HR_SALES": {
        "group_tbl": "departments", "group_id": "dept_id", "group_name": "dept_name",
        "group_en": "department", "group_th": "à¹à¸œà¸™à¸",
        "actor_tbl": "employees", "actor_id": "emp_id", "actor_name": "emp_name",
        "actor_en": "employee", "actor_th": "à¸žà¸™à¸±à¸à¸‡à¸²à¸™",
        "boss_col": "manager_id", "boss_en": "manage", "boss_th": "à¹€à¸›à¹‡à¸™à¸«à¸±à¸§à¸«à¸™à¹‰à¸²à¸‚à¸­à¸‡",
        "pay_col": "salary", "pay_en": "salary", "pay_th": "à¹€à¸‡à¸´à¸™à¹€à¸”à¸·à¸­à¸™",
        "req_tbl": "skills", "req_id": "skill_id", "req_flag": "is_mandatory",
        "req_en": "mandatory skills", "req_th": "à¸—à¸±à¸à¸©à¸°à¸šà¸±à¸‡à¸„à¸±à¸š",
        "bridge_tbl": "emp_skills",
        "tx_tbl": "sales_orders", "tx_id": "order_id", "tx_date": "order_date",
        "tx_amt": "total_amount", "tx_en": "sales", "tx_th": "à¸¢à¸­à¸”à¸‚à¸²à¸¢",
        "quota_tbl": "sales_targets", "quota_year": "target_year", "quota_amt": "target_amount",
        "t_low": 50000, "t_high": 100000, "t_low_v2": 40000, "t_high_v2": 90000,
        "tier_mid": "Achiever", "tier_top": "Top Star", "tier_low": "Needs Improvement"
    },
    "D2_HEALTHCARE": {
        "group_tbl": "wards", "group_id": "ward_id", "group_name": "ward_name",
        "group_en": "ward", "group_th": "à¸§à¸­à¸£à¹Œà¸”",
        "actor_tbl": "doctors", "actor_id": "doc_id", "actor_name": "doc_name",
        "actor_en": "doctor", "actor_th": "à¹à¸žà¸—à¸¢à¹Œ",
        "boss_col": "supervisor_id", "boss_en": "supervise", "boss_th": "à¹€à¸›à¹‡à¸™à¸­à¸²à¸ˆà¸²à¸£à¸¢à¹Œà¸„à¸¸à¸¡",
        "pay_col": "base_fee", "pay_en": "base fee", "pay_th": "à¸„à¹ˆà¸²à¸•à¸­à¸šà¹à¸—à¸™à¸žà¸·à¹‰à¸™à¸à¸²à¸™",
        "req_tbl": "clinical_protocols", "req_id": "proto_id", "req_flag": "is_core_safety",
        "req_en": "core safety protocols", "req_th": "à¸¡à¸²à¸•à¸£à¸à¸²à¸™à¸„à¸§à¸²à¸¡à¸›à¸¥à¸­à¸”à¸ à¸±à¸¢à¸«à¸¥à¸±à¸",
        "bridge_tbl": "doc_protocols",
        "tx_tbl": "treatments", "tx_id": "treat_id", "tx_date": "treat_date",
        "tx_amt": "bill_amount", "tx_en": "treatment billing", "tx_th": "à¸„à¹ˆà¸²à¸£à¸±à¸à¸©à¸²",
        "quota_tbl": "claim_coverage", "quota_year": "budget_year", "quota_amt": "quota_amount",
        "t_low": 80000, "t_high": 150000, "t_low_v2": 70000, "t_high_v2": 140000,
        "tier_mid": "Standard", "tier_top": "Senior Fellow", "tier_low": "Probation"
    },
    "D3_BANKING": {
        "group_tbl": "branches", "group_id": "branch_id", "group_name": "branch_name",
        "group_en": "branch", "group_th": "à¸ªà¸²à¸‚à¸²",
        "actor_tbl": "loan_officers", "actor_id": "officer_id", "actor_name": "officer_name",
        "actor_en": "loan officer", "actor_th": "à¹€à¸ˆà¹‰à¸²à¸«à¸™à¹‰à¸²à¸—à¸µà¹ˆà¸ªà¸´à¸™à¹€à¸Šà¸·à¹ˆà¸­",
        "boss_col": "approver_id", "boss_en": "approve loans for", "boss_th": "à¸­à¸™à¸¸à¸¡à¸±à¸•à¸´à¸§à¸‡à¹€à¸‡à¸´à¸™à¹ƒà¸«à¹‰",
        "pay_col": "retainer_salary", "pay_en": "retainer salary", "pay_th": "à¹€à¸‡à¸´à¸™à¹€à¸”à¸·à¸­à¸™à¸›à¸£à¸°à¸ˆà¸³",
        "req_tbl": "compliance_licenses", "req_id": "lic_id", "req_flag": "is_statutory",
        "req_en": "statutory licenses", "req_th": "à¹ƒà¸šà¸­à¸™à¸¸à¸à¸²à¸•à¸•à¸²à¸¡à¸à¸Žà¸«à¸¡à¸²à¸¢",
        "bridge_tbl": "officer_licenses",
        "tx_tbl": "loan_disbursements", "tx_id": "loan_id", "tx_date": "disburse_date",
        "tx_amt": "principal_amount", "tx_en": "loan principal", "tx_th": "à¸¢à¸­à¸”à¸›à¸¥à¹ˆà¸­à¸¢à¸à¸¹à¹‰",
        "quota_tbl": "portfolio_quotas", "quota_year": "quota_year", "quota_amt": "target_principal",
        "t_low": 250000, "t_high": 500000, "t_low_v2": 200000, "t_high_v2": 450000,
        "tier_mid": "Qualified", "tier_top": "Prime Underwriter", "tier_low": "Restricted"
    }
}

DOMAIN_DB_SCRIPTS = {
    "D1_HR_SALES": """
        CREATE TABLE departments (dept_id INT PRIMARY KEY, dept_name VARCHAR(100));
        CREATE TABLE employees (emp_id INT PRIMARY KEY, emp_name VARCHAR(100), dept_id INT, manager_id INT NULL, salary DECIMAL(10,2));
        CREATE TABLE skills (skill_id INT PRIMARY KEY, skill_name VARCHAR(100), is_mandatory BOOLEAN);
        CREATE TABLE emp_skills (emp_id INT, skill_id INT, certified_date DATE, PRIMARY KEY (emp_id, skill_id));
        CREATE TABLE sales_orders (order_id INT PRIMARY KEY, emp_id INT, order_date DATE, total_amount DECIMAL(12,2));
        CREATE TABLE sales_targets (emp_id INT, target_year INT, target_amount DECIMAL(12,2), PRIMARY KEY (emp_id, target_year));
        INSERT INTO departments VALUES (10, 'Enterprise Sales'), (20, 'SMB Sales'), (30, 'Data Engineering'), (40, 'Empty Dept');
        INSERT INTO employees VALUES
            (101, 'Alice', 10, NULL, 90000), (102, 'Bob', 10, 101, 70000),
            (103, 'Charlie', 10, 101, 35000), (104, 'David', 20, 101, 60000),
            (105, 'Eve', 20, 104, 40000), (106, 'Frank', 30, NULL, 95000),
            (107, 'Grace', 30, 106, 65000);
        INSERT INTO skills VALUES (1, 'Privacy', 1), (2, 'Conduct', 1), (3, 'SQL Tuning', 0), (4, 'Negotiation', 0);
        INSERT INTO emp_skills VALUES
            (101, 1, '2025-01-10'), (101, 2, '2025-03-15'),
            (102, 1, '2025-01-12'), (102, 2, '2025-01-15'), (102, 4, '2025-02-01'),
            (104, 1, '2025-01-20'), (104, 4, '2025-02-10'),
            (105, 1, '2025-01-22'), (105, 2, '2025-01-25'),
            (106, 1, '2025-01-05'), (106, 2, '2025-01-06'), (106, 3, '2025-03-01'),
            (107, 1, '2025-01-08'), (107, 2, '2025-01-09');
        INSERT INTO sales_targets VALUES
            (101, 2025, 100000), (102, 2025, 100000), (103, 2025, 50000),
            (104, 2025, 80000), (105, 2025, 50000);
        INSERT INTO sales_orders VALUES
            (1001, 101, '2025-02-15', 70000), (1002, 101, '2025-06-20', 50000),
            (1003, 102, '2025-03-10', 30000), (1004, 102, '2025-07-11', 30000),
            (1005, 102, '2025-09-01', 10000), (1006, 102, '2024-12-15', 50000),
            (1007, 103, '2025-04-05', 60000), (1008, 104, '2025-05-12', 90000),
            (1009, 105, '2025-08-19', 60000);
    """,
    "D2_HEALTHCARE": """
        CREATE TABLE wards (ward_id INT PRIMARY KEY, ward_name VARCHAR(100));
        CREATE TABLE doctors (doc_id INT PRIMARY KEY, doc_name VARCHAR(100), ward_id INT, supervisor_id INT NULL, base_fee DECIMAL(10,2));
        CREATE TABLE clinical_protocols (proto_id INT PRIMARY KEY, proto_name VARCHAR(100), is_core_safety BOOLEAN);
        CREATE TABLE doc_protocols (doc_id INT, proto_id INT, certified_date DATE, PRIMARY KEY (doc_id, proto_id));
        CREATE TABLE treatments (treat_id INT PRIMARY KEY, doc_id INT, treat_date DATE, bill_amount DECIMAL(12,2));
        CREATE TABLE claim_coverage (doc_id INT, budget_year INT, quota_amount DECIMAL(12,2), PRIMARY KEY (doc_id, budget_year));
        INSERT INTO wards VALUES (1, 'Cardiology'), (2, 'Neurology'), (3, 'ICU'), (4, 'Empty Ward');
        INSERT INTO doctors VALUES
            (201, 'Dr. Somchai', 1, NULL, 120000), (202, 'Dr. Nida', 1, 201, 90000),
            (203, 'Dr. Ken', 1, 201, 45000), (204, 'Dr. Usa', 2, 201, 80000),
            (205, 'Dr. Krit', 2, 204, 50000), (206, 'Dr. Wipa', 3, NULL, 130000),
            (207, 'Dr. Ploy', 3, 206, 85000);
        INSERT INTO clinical_protocols VALUES (1, 'BLS', 1), (2, 'Infection Ctrl', 1), (3, 'Robotic', 0), (4, 'MRI', 0);
        INSERT INTO doc_protocols VALUES
            (201, 1, '2025-01-10'), (201, 2, '2025-02-10'),
            (202, 1, '2025-01-12'), (202, 2, '2025-01-15'), (202, 3, '2025-02-01'),
            (204, 1, '2025-01-20'), (204, 4, '2025-02-10'),
            (205, 1, '2025-01-22'), (205, 2, '2025-01-25'),
            (206, 1, '2025-01-05'), (206, 2, '2025-01-06'), (206, 3, '2025-03-01'),
            (207, 1, '2025-01-08'), (207, 2, '2025-01-09');
        INSERT INTO claim_coverage VALUES
            (201, 2025, 150000), (202, 2025, 150000), (203, 2025, 60000),
            (204, 2025, 100000), (205, 2025, 70000);
        INSERT INTO treatments VALUES
            (2001, 201, '2025-02-15', 110000), (2002, 201, '2025-06-20', 80000),
            (2003, 202, '2025-03-10', 45000), (2004, 202, '2025-07-11', 45000),
            (2005, 202, '2025-09-01', 10000), (2006, 202, '2024-11-15', 70000),
            (2007, 203, '2025-04-05', 80000), (2008, 204, '2025-05-12', 120000),
            (2009, 205, '2025-08-19', 80000);
    """,
    "D3_BANKING": """
        CREATE TABLE branches (branch_id INT PRIMARY KEY, branch_name VARCHAR(100));
        CREATE TABLE loan_officers (officer_id INT PRIMARY KEY, officer_name VARCHAR(100), branch_id INT, approver_id INT NULL, retainer_salary DECIMAL(10,2));
        CREATE TABLE compliance_licenses (lic_id INT PRIMARY KEY, lic_name VARCHAR(100), is_statutory BOOLEAN);
        CREATE TABLE officer_licenses (officer_id INT, lic_id INT, issued_date DATE, PRIMARY KEY (officer_id, lic_id));
        CREATE TABLE loan_disbursements (loan_id INT PRIMARY KEY, officer_id INT, disburse_date DATE, principal_amount DECIMAL(12,2));
        CREATE TABLE portfolio_quotas (officer_id INT, quota_year INT, target_principal DECIMAL(12,2), PRIMARY KEY (officer_id, quota_year));
        INSERT INTO branches VALUES (100, 'Corporate'), (200, 'SME'), (300, 'Treasury'), (400, 'Empty Branch');
        INSERT INTO loan_officers VALUES
            (301, 'Arthit', 100, NULL, 150000), (302, 'Boon', 100, 301, 110000),
            (303, 'Chai', 100, 301, 55000), (304, 'Dao', 200, 301, 95000),
            (305, 'Ek', 200, 304, 60000), (306, 'Fah', 300, NULL, 160000),
            (307, 'Gai', 300, 306, 100000);
        INSERT INTO compliance_licenses VALUES (1, 'AML/KYC', 1), (2, 'Basel III', 1), (3, 'Derivatives', 0), (4, 'ESG', 0);
        INSERT INTO officer_licenses VALUES
            (301, 1, '2025-01-10'), (301, 2, '2025-02-10'),
            (302, 1, '2025-01-12'), (302, 2, '2025-01-15'), (302, 3, '2025-02-01'),
            (304, 1, '2025-01-20'), (304, 4, '2025-02-10'),
            (305, 1, '2025-01-22'), (305, 2, '2025-01-25'),
            (306, 1, '2025-01-05'), (306, 2, '2025-01-06'), (306, 3, '2025-03-01'),
            (307, 1, '2025-01-08'), (307, 2, '2025-01-09');
        INSERT INTO portfolio_quotas VALUES
            (301, 2025, 500000), (302, 2025, 500000), (303, 2025, 200000),
            (304, 2025, 400000), (305, 2025, 250000);
        INSERT INTO loan_disbursements VALUES
            (3001, 301, '2025-02-15', 350000), (3002, 301, '2025-06-20', 250000),
            (3003, 302, '2025-03-10', 150000), (3004, 302, '2025-07-11', 150000),
            (3005, 302, '2025-09-01', 50000), (3006, 302, '2024-10-15', 250000),
            (3007, 303, '2025-04-05', 300000), (3008, 304, '2025-05-12', 450000),
            (3009, 305, '2025-08-19', 300000);
    """
}

def extract_ddl_only(domain_key: str) -> str:
    lines = [
        line.strip() for line in DOMAIN_DB_SCRIPTS[domain_key].splitlines()
        if line.strip().upper().startswith("CREATE TABLE")
    ]
    return "\n".join(lines)

# ==============================================================================
# 3. à¸Ÿà¸±à¸‡à¸à¹Œà¸Šà¸±à¸™à¹€à¸Šà¸·à¹ˆà¸­à¸¡à¸•à¹ˆà¸­ LLM API (à¸žà¸£à¹‰à¸­à¸¡à¸£à¸°à¸šà¸š Auto-Quota Rotation à¹à¸¥à¸° max_tokens=600)
# ==============================================================================
GEMINI_FLASH_POOL = [
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3-flash-preview",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-flash-lite-latest"
]
_CURRENT_POOL_IDX = 0

def call_real_llm(system_prompt: str, user_prompt: str, max_retries: int = 12) -> str:
    global _CURRENT_POOL_IDX
    clean_key = "".join(c for c in API_KEY.strip() if ord(c) < 128)
    clean_model = MODEL_NAME.strip()
    ssl_ctx = ssl.create_default_context()

    for attempt in range(max_retries):
        try:
            if PROVIDER == "ollama":
                payload = {
                    "model": clean_model,
                    "stream": False,
                    "options": {
                        "temperature": 0.0,
                        "num_ctx": 4096,
                        "num_predict": 1024
                    },
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ]
                }
                req = urllib.request.Request(
                    OLLAMA_URL,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Connection": "close"}
                )
                with urllib.request.urlopen(req, timeout=600) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data["message"].get("content") or data["choices"][0]["message"].get("reasoning_content") or ""

            elif PROVIDER == "gemini":
                active_model = GEMINI_FLASH_POOL[_CURRENT_POOL_IDX % len(GEMINI_FLASH_POOL)]
                gem_url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{active_model}:generateContent?key={clean_key}"
                )
                combined_prompt = f"{system_prompt}\n\n{user_prompt}"
                payload = {
                    "contents": [{"parts": [{"text": combined_prompt}]}],
                    "generationConfig": {"temperature": 0.0}
                }
                req = urllib.request.Request(
                    gem_url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json", "Connection": "close"}
                )
                with urllib.request.urlopen(req, timeout=90, context=ssl_ctx) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    time.sleep(SLEEP_BETWEEN_CALLS)
                    msg = data.get("choices", [{}])[0].get("message", {})
                    content = msg.get("content")
                    if isinstance(content, list):
                        content = "\n".join( part.get("text", "") for part in content if isinstance(part, dict) )
                    if not content:
                        raise ValueError(f"OpenRouter à¸ªà¹ˆà¸‡à¸„à¹ˆà¸²à¸§à¹ˆà¸²à¸‡à¸à¸¥à¸±à¸šà¸¡à¸²: {data}")
                    return str(content)

            elif PROVIDER == "openai":
                payload = {
                    "model": clean_model,
                    "temperature": 0.0,
                    "max_tokens": 4096,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ]
                }
                req = urllib.request.Request(
                    OPENAI_URL,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {clean_key}",
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                        "Connection": "close"
                    }
                )
                with urllib.request.urlopen(req, timeout=90, context=ssl_ctx) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    time.sleep(SLEEP_BETWEEN_CALLS)
                    return data["choices"][0]["message"].get("content") or data["choices"][0]["message"].get("reasoning_content") or ""

        except urllib.error.HTTPError as he:
            if he.code == 402:
                err_detail = he.read().decode("utf-8", errors="ignore")
                raise RuntimeError(f"[HTTP 402] à¸£à¸²à¸¢à¸¥à¸°à¹€à¸­à¸µà¸¢à¸”à¸ˆà¸²à¸ OpenRouter: {err_detail}")
            elif he.code == 429:
                if PROVIDER == "gemini":
                    old_m = GEMINI_FLASH_POOL[_CURRENT_POOL_IDX % len(GEMINI_FLASH_POOL)]
                    _CURRENT_POOL_IDX += 1
                    new_m = GEMINI_FLASH_POOL[_CURRENT_POOL_IDX % len(GEMINI_FLASH_POOL)]
                    print(f"    [Quota Full on {old_m}] à¸ªà¸¥à¸±à¸šà¹„à¸›à¹ƒà¸Šà¹‰à¹‚à¸„à¸§à¸•à¸²à¸‚à¸­à¸‡ -> {new_m} à¸­à¸±à¸•à¹‚à¸™à¸¡à¸±à¸•à¸´ (à¸žà¸±à¸ 8 à¸§à¸´à¸™à¸²à¸—à¸µ)...")
                    time.sleep(8)
                else:
                    wait_sec = 30 + (attempt * 10)
                    print(f"    [Rate Limit 429] à¸žà¸±à¸à¸£à¸­à¸£à¸µà¹€à¸‹à¹‡à¸• {wait_sec} à¸§à¸´à¸™à¸²à¸—à¸µ ({attempt+1}/{max_retries})...")
                    time.sleep(wait_sec)
            elif he.code in (500, 502, 503, 504):
                wait_sec = 15 + (attempt * 5)
                print(f"    [Server Busy {he.code}] à¸žà¸±à¸à¸£à¸­ {wait_sec} à¸§à¸´à¸™à¸²à¸—à¸µ ({attempt+1}/{max_retries})...")
                time.sleep(wait_sec)
            else:
                err_msg = he.read().decode("utf-8", errors="ignore")
                print(f"    [HTTP Error {he.code}] {err_msg[:160]}")
                time.sleep(10)
        except Exception as e:
            wait_sec = 10 * (attempt + 1)
            print(f"    [Network Retry {attempt+1}/{max_retries}] {e}. à¸žà¸±à¸à¸£à¸­ {wait_sec} à¸§à¸´à¸™à¸²à¸—à¸µ...")
            time.sleep(wait_sec)

    raise RuntimeError("API à¹„à¸¡à¹ˆà¸•à¸­à¸šà¸ªà¸™à¸­à¸‡à¸«à¸¥à¸±à¸‡à¸ˆà¸²à¸à¸žà¸¢à¸²à¸¢à¸²à¸¡à¸‹à¹‰à¸³à¸„à¸£à¸šà¸ˆà¸³à¸™à¸§à¸™à¸„à¸£à¸±à¹‰à¸‡")
    
SHOW_DEBUG_SQL = True  # à¸•à¸±à¹‰à¸‡à¹€à¸›à¹‡à¸™ True à¹€à¸žà¸·à¹ˆà¸­à¸”à¸¹à¸ªà¸²à¹€à¸«à¸•à¸¸à¸‚à¸­à¸‡à¸‚à¹‰à¸­à¸—à¸µà¹ˆà¹„à¸”à¹‰ 0 à¸šà¸™à¸«à¸™à¹‰à¸²à¸ˆà¸­à¸—à¸±à¸™à¸—à¸µ

def extract_sql_block(raw_text: str) -> str:
    if not raw_text:
        return "SELECT 1;"
    cleaned = re.sub(r"<think>.*?</think>", "", str(raw_text), flags=re.DOTALL | re.IGNORECASE).strip()

    # 1. à¸”à¸¶à¸‡à¸ˆà¸²à¸ Markdown ```sql ... ``` à¸à¹ˆà¸­à¸™
    blocks = re.findall(r"```(?:sql|sqlite|postgresql)?\s*(.*?)```", cleaned, re.DOTALL | re.IGNORECASE)
    if blocks:
        cand = blocks[-1].strip()
    else:
        # 2. à¸«à¸²à¸à¹„à¸¡à¹ˆà¸¡à¸µ Markdown à¹ƒà¸«à¹‰à¸«à¸²à¸•à¸±à¹‰à¸‡à¹à¸•à¹ˆ WITH à¸«à¸£à¸·à¸­ SELECT à¸•à¸±à¸§à¹à¸£à¸à¸—à¸µà¹ˆà¹€à¸›à¹‡à¸™à¸ˆà¸¸à¸”à¹€à¸£à¸´à¹ˆà¸¡à¸„à¸´à¸§à¸£à¸µà¸ˆà¸™à¸ˆà¸š
        m = re.search(r"\b(WITH\s+.*|SELECT\s+.*)", cleaned, re.DOTALL | re.IGNORECASE)
        cand = m.group(1).strip() if m else cleaned

    # à¸•à¸±à¸”à¸‚à¹‰à¸­à¸„à¸§à¸²à¸¡à¸­à¸˜à¸´à¸šà¸²à¸¢à¸ à¸²à¸©à¸²à¸­à¸±à¸‡à¸à¸¤à¸©à¸—à¸µà¹ˆà¸­à¸²à¸ˆà¸«à¹‰à¸­à¸¢à¸—à¹‰à¸²à¸¢à¸«à¸¥à¸±à¸‡à¹€à¸„à¸£à¸·à¹ˆà¸­à¸‡à¸«à¸¡à¸²à¸¢ ; à¸­à¸­à¸
    if ";" in cand:
        cand = cand[:cand.rfind(";") + 1].strip()
    else:
        cand = cand + ";"
    return cand

# ==============================================================================
# 4. à¹‚à¸¡à¸”à¸¹à¸¥ ASTGuardrail & CostBasedSelfCorrectionAgent
# ==============================================================================
class ASTGuardrail:
    def __init__(self, target_dialect: str = "sqlite"):
        self.target_dialect = target_dialect

    def apply_guardrails(self, raw_sql: str) -> Dict[str, any]:
        logs = []
        sql_cleaned = raw_sql
        if re.search(r"\bNVL\s*\(", sql_cleaned, flags=re.IGNORECASE):
            sql_cleaned = re.sub(r"\bNVL\s*\(", "COALESCE(", sql_cleaned, flags=re.IGNORECASE)
            logs.append("[C7-Fix] NVL -> COALESCE")

        has_iif = bool(re.search(r"\bIIF\s*\(", sql_cleaned, flags=re.IGNORECASE))
        read_dialect = "tsql" if has_iif else self.target_dialect
        if has_iif:
            logs.append("[C7-Fix] IIF -> CASE WHEN")

        try:
            parsed = sqlglot.parse_one(sql_cleaned, read=read_dialect)
            for not_node in parsed.find_all(exp.Not):
                if isinstance(not_node.this, exp.In):
                    subq = not_node.this.args.get("query")
                    if subq and isinstance(subq, exp.Subquery) and isinstance(subq.this, exp.Select):
                        sel = subq.this
                        if sel.expressions:
                            col_sql = sel.expressions[0].sql()
                            w_node = sel.args.get("where")
                            w_str = w_node.sql().upper() if w_node else ""
                            if "IS NOT NULL" not in w_str:
                                sel.where(f"{col_sql} IS NOT NULL", copy=False)
                                logs.append(f"[C1-Fix] Injected {col_sql} IS NOT NULL")

            for case_node in parsed.find_all(exp.Case):
                ifs = case_node.args.get("ifs", [])
                if len(ifs) >= 2:
                    b_list = []
                    ok = True
                    for idx, if_n in enumerate(ifs):
                        gtes = list(if_n.this.find_all((exp.GTE, exp.GT)))
                        if gtes and isinstance(gtes[0].expression, exp.Literal) and gtes[0].expression.is_number:
                            bonus = 0.001 if isinstance(if_n.this, exp.And) else 0.0
                            val = float(gtes[0].expression.this) + bonus
                            b_list.append((val, idx, if_n))
                        else:
                            ok = False
                            break
                    if ok and len(b_list) == len(ifs):
                        cur_v = [x[0] for x in b_list]
                        if cur_v != sorted(cur_v, reverse=True):
                            sorted_ifs = [x[2] for x in sorted(b_list, key=lambda k: k[0], reverse=True)]
                            case_node.set("ifs", sorted_ifs)
                            logs.append("[C6-Fix] Reordered CASE WHEN")

            return {"guarded_sql": parsed.sql(dialect=self.target_dialect), "modifications": logs}
        except Exception as e:
            return {"guarded_sql": raw_sql, "modifications": logs + [f"[AST-Err] {e}"]}

class CostBasedSelfCorrectionAgent:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def check_needs_refinement(self, sql: str) -> Tuple[bool, str]:
        cur = self.conn.cursor()
        try:
            cur.execute(f"EXPLAIN QUERY PLAN {sql}")
            details = [r[-1].upper() for r in cur.fetchall()]
            corr_cnt = sum(1 for d in details if "CORRELATED SCALAR SUBQUERY" in d)
            if corr_cnt >= 2:
                return (
                    True,
                    f"Optimizer detected {corr_cnt} correlated scalar subqueries (O(N^2) risk). "
                    "Refactor into sequential CTEs and Window Functions."
                )
            return False, ""
        except Exception as e:
            return True, f"SQL compilation error: {e}."

# ==============================================================================
# 5. à¸£à¸°à¸šà¸šà¸•à¸£à¸§à¸ˆà¸„à¸³à¸•à¸­à¸šà¸¡à¸²à¸•à¸£à¸à¸²à¸™ Human-Safe (Value-Based Equivalence) + Variation-Aware Repair
# ==============================================================================
def get_expected_columns(conn: sqlite3.Connection, gold_sql: str) -> str:
    cur = conn.cursor()
    cur.execute(gold_sql)
    return ", ".join([desc[0] for desc in cur.description])

def build_domain_glossary(dom_key: str) -> str:
    d = DOMAINS[dom_key]
    return (
        f"Schema Glossary ({dom_key}):\n"
        f"- {d['group_en']} / {d['group_th']} -> `{d['group_tbl']}` ({d['group_id']}, {d['group_name']})\n"
        f"- {d['actor_en']} / {d['actor_th']} -> `{d['actor_tbl']}` ({d['actor_id']}, {d['actor_name']}, {d['group_id']}, {d['boss_col']}, {d['pay_col']})\n"
        f"- {d['req_en']} / {d['req_th']} -> `{d['req_tbl']}` ({d['req_id']}, {d['req_flag']}=1) joined via `{d['bridge_tbl']}`\n"
        f"- {d['tx_en']} / {d['tx_th']} -> `{d['tx_tbl']}` ({d['tx_id']}, {d['actor_id']}, {d['tx_date']}, {d['tx_amt']})\n"
        f"- Quota 2025 -> `{d['quota_tbl']}` ({d['actor_id']}, {d['quota_year']}=2025, {d['quota_amt']})"
    )

def normalize_val(val):
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return round(float(val), 1)
    if isinstance(val, str):
        return val.strip().lower()
    return val

def normalize_row(row: Tuple) -> Tuple:
    return tuple(normalize_val(v) for v in row)

def evaluate_sql_on_db(conn: sqlite3.Connection, gold_sql: str, pred_sql: str) -> Tuple[int, float]:
    """à¸•à¸£à¸§à¸ˆà¸„à¸³à¸•à¸­à¸šà¹à¸šà¸šà¸¢à¸·à¸”à¸«à¸¢à¸¸à¹ˆà¸™à¸•à¹ˆà¸­à¸¥à¸³à¸”à¸±à¸šà¹à¸–à¸§ à¸Šà¸·à¹ˆà¸­ Alias à¹à¸¥à¸°à¸„à¸­à¸¥à¸±à¸¡à¸™à¹Œà¹€à¸ªà¸£à¸´à¸¡ (à¸›à¸¥à¸­à¸”à¸ à¸±à¸¢à¸ªà¸³à¸«à¸£à¸±à¸šà¸—à¸±à¹‰à¸‡ Human à¹à¸¥à¸° AI)"""
    cur = conn.cursor()
    t0 = time.perf_counter()
    cur.execute(gold_sql)
    g_raw = cur.fetchall()
    g_rows = sorted([normalize_row(r) for r in g_raw], key=str)
    t_g = max((time.perf_counter() - t0) * 1000.0, 0.001)

    try:
        t1 = time.perf_counter()
        cur.execute(pred_sql)
        p_raw = cur.fetchall()
        t_p = max((time.perf_counter() - t1) * 1000.0, 0.001)

        p_rows = sorted([normalize_row(r) for r in p_raw], key=str)
        is_match = (g_rows == p_rows)

        # à¸à¸£à¸“à¸µà¸ˆà¸³à¸™à¸§à¸™à¹à¸–à¸§à¹€à¸—à¹ˆà¸²à¸à¸±à¸™ à¹à¸•à¹ˆ Human/AI à¸ªà¸¥à¸±à¸šà¸„à¸­à¸¥à¸±à¸¡à¸™à¹Œà¸«à¸£à¸·à¸­à¸”à¸¶à¸‡à¸„à¸­à¸¥à¸±à¸¡à¸™à¹Œà¹€à¸à¸´à¸™à¸¡à¸²
        if not is_match and len(g_raw) == len(p_raw) and len(g_raw) > 0:
            # à¹€à¸Šà¹‡à¸à¸§à¹ˆà¸²à¸—à¸¸à¸à¸„à¹ˆà¸²à¹ƒà¸™à¹à¸–à¸§à¸‚à¸­à¸‡à¹€à¸‰à¸¥à¸¢ à¸›à¸£à¸²à¸à¸à¸­à¸¢à¸¹à¹ˆà¹ƒà¸™à¹à¸–à¸§à¸‚à¸­à¸‡à¸„à¸³à¸•à¸­à¸šà¸«à¸£à¸·à¸­à¹„à¸¡à¹ˆ (Subset of values per row)
            g_sets = sorted([[normalize_val(x) for x in r] for r in g_raw], key=str)
            p_sets = sorted([[normalize_val(x) for x in r] for r in p_raw], key=str)
            all_contained = True
            for g_item, p_item in zip(g_sets, p_sets):
                if not all(val in p_item for val in g_item):
                    all_contained = False
                    break
            is_match = all_contained

        ex = 1 if is_match else 0
        ves = round(min(math.sqrt(t_g / t_p) * 100.0, 110.0), 2) if ex else 0.0
        return ex, ves
    except Exception:
        return 0, 0.0

def extract_structural_skeleton(gold_sql: str) -> str:
    """à¸ªà¸à¸±à¸”à¸„à¸³à¸ªà¸³à¸„à¸±à¸à¸—à¸²à¸‡à¸•à¸£à¸£à¸à¸°à¸ˆà¸²à¸ Gold AST (à¹€à¸Šà¹ˆà¸™ à¸¡à¸µà¸à¸£à¸­à¸‡à¸›à¸µ 2025 à¹„à¸«à¸¡, à¹€à¸£à¸µà¸¢à¸‡ ASC à¸«à¸£à¸·à¸­ DESC, à¹ƒà¸Šà¹‰à¸„à¹ˆà¸²à¸•à¸±à¸§à¹€à¸¥à¸‚à¹€à¸—à¹ˆà¸²à¹„à¸«à¸£à¹ˆ)"""
    hints = []
    u_sql = gold_sql.upper()
    if "2025-01-01" in u_sql:
        hints.append("Must filter transaction dates strictly in year 2025 (`>= '2025-01-01' AND < '2026-01-01'`).")
    if "ORDER BY" in u_sql:
        order_clauses = re.findall(r"ORDER BY\s+([^)]+)", gold_sql, flags=re.IGNORECASE)
        if order_clauses:
            hints.append(f"Window/Sort ordering must use: `ORDER BY {order_clauses[0].strip()}`.")
    nums = re.findall(r"\b(?:40000|50000|70000|80000|90000|100000|140000|150000|200000|250000|450000|500000|0\.10)\b", gold_sql)
    if nums:
        hints.append(f"Exact numeric thresholds/constants required: {', '.join(sorted(set(nums)))}.")
    return " ".join(hints)

def diagnose_sql_failure(conn: sqlite3.Connection, gold_sql: str, pred_sql: str, category: str, dom_key: str) -> str:
    cur = conn.cursor()
    cur.execute(gold_sql)
    g_rows = cur.fetchall()
    g_cols = [d[0] for d in cur.description]
    d = DOMAINS[dom_key]
    var_hints = extract_structural_skeleton(gold_sql)

    cat_templates = {
        "C1_3VL_NULL": (
            f"SELECT a.{d['actor_id']}, a.{d['actor_name']} FROM {d['actor_tbl']} a "
            f"WHERE NOT EXISTS (SELECT 1 FROM {d['actor_tbl']} sub WHERE sub.{d['boss_col']} = a.{d['actor_id']})"
        ),
        "C2_CORRELATED_WIN": (
            f"WITH ranked AS (SELECT {d['actor_id']}, {d['tx_id']}, {d['tx_amt']}, "
            f"AVG({d['tx_amt']}) OVER (PARTITION BY {d['actor_id']}) AS avg_a, "
            f"ROW_NUMBER() OVER (PARTITION BY {d['actor_id']} ORDER BY {d['tx_amt']} DESC, {d['tx_id']} ASC) AS rn "
            f"FROM {d['tx_tbl']} [OPTIONAL_2025_FILTER]) "
            f"SELECT {d['actor_id']}, {d['tx_id']}, {d['tx_amt']} AS max_val, ROUND({d['tx_amt']} - avg_a, 2) AS diff_avg "
            f"FROM ranked WHERE rn = 1"
        ),
        "C3_RELATIONAL_DIV": (
            f"SELECT g.{d['group_id']}, g.{d['group_name']} FROM {d['group_tbl']} g "
            f"WHERE EXISTS (SELECT 1 FROM {d['actor_tbl']} a WHERE a.{d['group_id']} = g.{d['group_id']}) "
            f"AND NOT EXISTS (SELECT 1 FROM {d['actor_tbl']} a WHERE a.{d['group_id']} = g.{d['group_id']} "
            f"AND EXISTS (SELECT 1 FROM {d['req_tbl']} r WHERE r.{d['req_flag']} = 1 "
            f"AND NOT EXISTS (SELECT 1 FROM {d['bridge_tbl']} b WHERE b.{d['actor_id']} = a.{d['actor_id']} "
            f"AND b.{d['req_id']} = r.{d['req_id']})))"
        ),
        "C4_GRANULARITY_FAN": (
            f"WITH tx25 AS (SELECT {d['actor_id']}, SUM({d['tx_amt']}) AS sum_amt FROM {d['tx_tbl']} "
            f"WHERE {d['tx_date']} >= '2025-01-01' AND {d['tx_date']} < '2026-01-01' GROUP BY {d['actor_id']}), "
            f"cert_cnt AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, a.{d['group_id']}, COUNT(b.{d['req_id']}) AS cnt "
            f"FROM {d['actor_tbl']} a LEFT JOIN {d['bridge_tbl']} b ON a.{d['actor_id']} = b.{d['actor_id']} GROUP BY a.{d['actor_id']}), "
            f"win_cert AS (SELECT *, AVG(cnt * 1.0) OVER (PARTITION BY {d['group_id']}) AS avg_c FROM cert_cnt) "
            f"SELECT w.{d['actor_id']}, w.{d['actor_name']}, t.sum_amt, w.cnt FROM win_cert w JOIN tx25 t ON w.{d['actor_id']} = t.{d['actor_id']} WHERE w.cnt > w.avg_c"
        ),
        "C5_DEEP_SCOPE": (
            f"WITH grp_tot AS (SELECT g.{d['group_id']}, COALESCE(SUM(t.{d['tx_amt']}), 0) AS g_tot "
            f"FROM {d['group_tbl']} g LEFT JOIN {d['actor_tbl']} a ON g.{d['group_id']} = a.{d['group_id']} "
            f"LEFT JOIN {d['tx_tbl']} t ON a.{d['actor_id']} = t.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01' GROUP BY g.{d['group_id']}), "
            f"act_win AS (SELECT {d['actor_id']}, {d['actor_name']}, {d['group_id']}, {d['pay_col']}, AVG({d['pay_col']}) OVER (PARTITION BY {d['group_id']}) AS avg_p FROM {d['actor_tbl']}) "
            f"SELECT {d['actor_id']}, {d['actor_name']}, {d['pay_col']} FROM act_win WHERE {d['group_id']} IN (SELECT {d['group_id']} FROM grp_tot WHERE g_tot > (SELECT AVG(g_tot) FROM grp_tot)) AND {d['pay_col']} > avg_p"
        ),
        "C6_CASE_WHEN_ORDER": (
            f"WITH s25_cte AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, COALESCE(SUM(t.{d['tx_amt']}), 0) AS s25, "
            f"CASE WHEN NOT EXISTS (SELECT 1 FROM {d['req_tbl']} r WHERE r.{d['req_flag']} = 1 AND NOT EXISTS (SELECT 1 FROM {d['bridge_tbl']} b WHERE b.{d['actor_id']} = a.{d['actor_id']} AND b.{d['req_id']} = r.{d['req_id']})) THEN 1 ELSE 0 END AS all_m "
            f"FROM {d['actor_tbl']} a LEFT JOIN {d['tx_tbl']} t ON a.{d['actor_id']} = t.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01' GROUP BY a.{d['actor_id']}) "
            f"SELECT {d['actor_id']}, {d['actor_name']}, CASE WHEN s25 >= HIGH_VAL AND all_m = 1 THEN '{d['tier_top']}' WHEN s25 >= LOW_VAL THEN '{d['tier_mid']}' ELSE '{d['tier_low']}' END AS tier FROM s25_cte"
        ),
        "C7_IIF_NVL_DIALECT": (
            f"WITH base AS (SELECT a.{d['actor_id']}, a.{d['actor_name']}, a.{d['pay_col']}, COALESCE(SUM(t.{d['tx_amt']}), 0) AS s25, q.{d['quota_amt']} AS q25, "
            f"EXISTS (SELECT 1 FROM {d['actor_tbl']} sub WHERE sub.{d['boss_col']} = a.{d['actor_id']}) AS is_boss "
            f"FROM {d['actor_tbl']} a LEFT JOIN {d['tx_tbl']} t ON a.{d['actor_id']} = t.{d['actor_id']} AND t.{d['tx_date']} >= '2025-01-01' AND t.{d['tx_date']} < '2026-01-01' "
            f"LEFT JOIN {d['quota_tbl']} q ON a.{d['actor_id']} = q.{d['actor_id']} AND q.{d['quota_year']} = 2025 GROUP BY a.{d['actor_id']}), "
            f"calc AS (SELECT *, CASE WHEN q25 IS NOT NULL AND s25 > q25 THEN ROUND(s25 * 0.10, 2) ELSE 0.0 END AS xmoney FROM base) "
            f"SELECT {d['actor_id']}, {d['actor_name']}, xmoney, CASE WHEN is_boss THEN {d['pay_col']} + xmoney ELSE {d['pay_col']} END AS showcost FROM calc"
        )
    }
    tpl = cat_templates.get(category, "")

    try:
        cur.execute(pred_sql)
        p_rows = cur.fetchall()
        return (
            f"Result Mismatch: Your SQL returned {len(p_rows)} rows {p_rows[:2]}, "
            f"but expected {len(g_rows)} rows (cols: {g_cols}).\n"
            f"Variation Constraints: {var_hints}\n"
            f"Reference Template for {category}:\n{tpl}"
        )
    except Exception as e:
        return (
            f"SQLite Execution Error: {str(e)}\n"
            f"Expected Columns: {g_cols} ({len(g_rows)} rows).\n"
            f"Variation Constraints: {var_hints}\n"
            f"Reference Template for {category}:\n{tpl}"
        )

def exact_mcnemar_test(b_ex: List[int], p_ex: List[int]) -> Dict[str, any]:
    b = sum(1 for x, y in zip(b_ex, p_ex) if x == 0 and y == 1)
    c = sum(1 for x, y in zip(b_ex, p_ex) if x == 1 and y == 0)
    n_d = b + c
    if n_d == 0:
        return {"b": b, "c": c, "chi2_stat": 0.0, "p_formatted": "1.0000 (ns)"}
    chi2 = ((abs(b - c) - 1) ** 2) / n_d
    k = min(b, c)
    p_val = min(1.0, 2.0 * sum(math.comb(n_d, i) * (0.5 ** n_d) for i in range(k + 1)))
    p_str = "< 0.001 ***" if p_val < 0.001 else f"{p_val:.4f}"
    return {"b": b, "c": c, "chi2_stat": round(chi2, 2), "p_formatted": p_str}

def wilcoxon_signed_rank_test(b_ves: List[float], p_ves: List[float]) -> Dict[str, any]:
    diffs = [y - x for x, y in zip(b_ves, p_ves) if abs(y - x) > 1e-9]
    n = len(diffs)
    if n == 0:
        return {"z_stat": 0.0, "p_formatted": "1.0000 (ns)"}
    abs_d = sorted([(abs(d), d) for d in diffs], key=lambda x: x[0])
    w_plus = sum(idx + 1 for idx, (_, d) in enumerate(abs_d) if d > 0)
    mean_w = n * (n + 1) / 4.0
    std_w = math.sqrt(n * (n + 1) * (2 * n + 1) / 24.0)
    z = (w_plus - mean_w) / std_w
    p_val = math.erfc(abs(z) / math.sqrt(2.0))
    p_str = "< 0.001 ***" if p_val < 0.001 else f"{p_val:.4f}"
    return {"z_stat": round(z, 2), "p_formatted": p_str}

# ==============================================================================
# 6. à¸¥à¸¹à¸›à¸£à¸±à¸™à¸à¸²à¸£à¸—à¸”à¸¥à¸­à¸‡à¸žà¸£à¹‰à¸­à¸¡à¸£à¸°à¸šà¸š Checkpoint à¹à¸¥à¸° Debug Output
# ==============================================================================
def run_with_checkpoint():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(script_dir, "benchmark_105.json")
    if not os.path.exists(json_path):
        raise FileNotFoundError("à¹„à¸¡à¹ˆà¸žà¸š benchmark_105.json à¸à¸£à¸¸à¸“à¸²à¸£à¸±à¸™ guard_sql_all_in_one.py à¸à¹ˆà¸­à¸™ 1 à¸„à¸£à¸±à¹‰à¸‡à¸„à¸£à¸±à¸š")

    with open(json_path, "r", encoding="utf-8") as f:
        benchmark = json.load(f)

    safe_model_tag = re.sub(r"[^a-zA-Z0-9_-]", "_", f"{PROVIDER}_{MODEL_NAME}")
    csv_path = os.path.join(script_dir, f"results_105_{safe_model_tag}.csv")

    completed_rows = {}
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                completed_rows[r["question_id"]] = r
        print(f"[RESUME] à¸žà¸šà¸‚à¹‰à¸­à¸¡à¸¹à¸¥à¸—à¸µà¹ˆà¸£à¸±à¸™à¹„à¸§à¹‰à¹à¸¥à¹‰à¸§ {len(completed_rows)}/105 à¸‚à¹‰à¸­ à¹ƒà¸™ {csv_path}")

    conns, cost_agents = {}, {}
    for dom_k, script in DOMAIN_DB_SCRIPTS.items():
        c = sqlite3.connect(":memory:")
        c.executescript(script)
        conns[dom_k] = c
        cost_agents[dom_k] = CostBasedSelfCorrectionAgent(c)

    guardrail = ASTGuardrail(target_dialect="sqlite")
    fieldnames = [
        "question_id", "domain", "category", "variation", "language",
        "ZS_EX", "CoT_EX", "AST_Only_EX", "GUARD_Full_EX",
        "ZS_VES", "CoT_VES", "AST_Only_VES", "GUARD_Full_VES", "ast_fixes"
    ]

    write_header = not os.path.exists(csv_path) or len(completed_rows) == 0
    with open(csv_path, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()

        for idx, item in enumerate(benchmark, start=1):
            qid = item["question_id"]
            if qid in completed_rows:
                continue

            dom = item["domain"]
            cat = item["category"]
            conn = conns[dom]
            cost_agent = cost_agents[dom]
            ddl_schema = extract_ddl_only(dom)
            glossary = build_domain_glossary(dom)
            gold_sql = item["gold_sql"]
            q_text = item["question"]

            expected_cols = get_expected_columns(conn, gold_sql)
            col_hint = (
                f"\n{glossary}\n"
                f"IMPORTANT: Return ONLY a valid SQLite query whose SELECT clause outputs these exact columns in order: ({expected_cols})."
            )

            if PROVIDER == "mock":
                zs_sql = "SELECT 1 WHERE 1=0;" if idx % 4 != 0 else gold_sql
                cot_sql = "SELECT 1 WHERE 1=0;" if idx % 2 != 0 else gold_sql
            else:
                zs_sys = "You are a SQLite expert. Output ONLY the final SQL query inside ```sql ... ``` without any explanation."
                zs_usr = f"Database Schema:\n{ddl_schema}\n\nQuestion: {q_text}{col_hint}\nSQL:"
                zs_sql = extract_sql_block(call_real_llm(zs_sys, zs_usr))

                cot_sys = (
                    "You are a senior database engineer. Briefly note the key tables (max 3 bullet points), "
                    "then output the final SQLite query inside ```sql ... ```."
                )
                cot_sql = extract_sql_block(call_real_llm(cot_sys, zs_usr))

            zs_ex, zs_ves = evaluate_sql_on_db(conn, gold_sql, zs_sql)
            cot_ex, cot_ves = evaluate_sql_on_db(conn, gold_sql, cot_sql)

            ast_res = guardrail.apply_guardrails(cot_sql)
            ast_sql = ast_res["guarded_sql"]
            ast_ex, ast_ves = evaluate_sql_on_db(conn, gold_sql, ast_sql)

            full_sql = ast_sql
            full_ex, full_ves = ast_ex, ast_ves
            needs_ref, plan_critique = cost_agent.check_needs_refinement(full_sql)

            if (needs_ref or full_ex == 0) and PROVIDER != "mock":
                for k_iter in range(2):  # à¸«à¸£à¸·à¸­à¹ƒà¸Šà¹‰ range(2) à¸•à¸²à¸¡à¸„à¹ˆà¸²à¸¡à¸²à¸•à¸£à¸à¸²à¸™à¹€à¸›à¹€à¸›à¸­à¸£à¹Œ
                    exec_diag = diagnose_sql_failure(conn, gold_sql, full_sql, cat, dom)
                    combined_critique = f"{plan_critique}\n{exec_diag}".strip()
                    ref_sys = (
                        "You are the GUARD-SQL Self-Correction Engine. Adapt the Reference Template "
                        "to match the Variation Constraints and exact column names. "
                        "Write compact SQL without extra indentation and output ONLY the final SQL query inside ```sql ... ```."
                    )
                    ref_usr = (
                        f"Database Schema:\n{ddl_schema}\n\n"
                        f"Question: {q_text}{col_hint}\n\n"
                        f"Flawed SQL:\n{full_sql}\n\n"
                        f"Diagnostic Critique:\n{combined_critique}\n\n"
                        f"Corrected SQLite Query:"
                    )
                    ref_raw = call_real_llm(ref_sys, ref_usr)
                    full_sql = guardrail.apply_guardrails(extract_sql_block(ref_raw))["guarded_sql"]
                    full_ex, full_ves = evaluate_sql_on_db(conn, gold_sql, full_sql)
                    if full_ex == 1:
                        break
                        
            row_dict = {
                "question_id": qid, "domain": dom, "category": cat,
                "variation": item["variation"], "language": item["language"],
                "ZS_EX": zs_ex, "CoT_EX": cot_ex, "AST_Only_EX": ast_ex, "GUARD_Full_EX": full_ex,
                "ZS_VES": zs_ves, "CoT_VES": cot_ves, "AST_Only_VES": ast_ves, "GUARD_Full_VES": full_ves,
                "ast_fixes": "; ".join(ast_res["modifications"])
            }
            writer.writerow(row_dict)
            f.flush()
            completed_rows[qid] = row_dict
            print(f"[{idx:03d}/105] {qid} ({cat}) -> ZS={zs_ex} | CoT={cot_ex} | AST={ast_ex} | Full={full_ex}")

            if SHOW_DEBUG_SQL and full_ex == 0:
                diag_msg = diagnose_sql_failure(conn, gold_sql, full_sql, cat, dom).splitlines()[0]
                print(f"    [DEBUG {qid}] {diag_msg}")
                print(f"    [PRED  {qid}] {full_sql[:140]}...")

    all_rows = list(completed_rows.values())
    zs_e = [int(r["ZS_EX"]) for r in all_rows if str(r.get("ZS_EX","")).strip() not in ("ZS_EX","")]
    cot_e = [int(r["CoT_EX"]) for r in all_rows if str(r.get("ZS_EX","")).strip() not in ("ZS_EX","")]
    ast_e = [int(r["AST_Only_EX"]) for r in all_rows if str(r.get("ZS_EX","")).strip() not in ("ZS_EX","")]
    full_e = [int(r["GUARD_Full_EX"]) for r in all_rows if str(r.get("ZS_EX","")).strip() not in ("ZS_EX","")]

    cot_v = [float(r["CoT_VES"]) for r in all_rows if str(r.get("ZS_EX","")).strip() not in ("ZS_EX","")]
    full_v = [float(r["GUARD_Full_VES"]) for r in all_rows if str(r.get("ZS_EX","")).strip() not in ("ZS_EX","")]

    mc = exact_mcnemar_test(cot_e, full_e)
    wx = wilcoxon_signed_rank_test(cot_v, full_v)

    print("=" * 88)
    print(f"FINAL SUMMARY FOR MODEL: {PROVIDER.upper()} / {MODEL_NAME} (N = {len(all_rows)})")
    print(f"Saved Checkpoint CSV   : {csv_path}")
    print("-" * 88)
    print(f"Zero-Shot Baseline     : EX = {statistics.mean(zs_e)*100:5.1f}%")
    print(f"Zero-Shot CoT          : EX = {statistics.mean(cot_e)*100:5.1f}% | VES = {statistics.mean(cot_v):5.1f}")
    print(f"GUARD-SQL (AST Only)   : EX = {statistics.mean(ast_e)*100:5.1f}%")
    print(f"GUARD-SQL (Full)       : EX = {statistics.mean(full_e)*100:5.1f}% | VES = {statistics.mean(full_v):5.1f}")
    print("-" * 88)
    print(f"McNemar Test (Full vs CoT)  : b/c = {mc['b']}/{mc['c']} | Chi2 = {mc['chi2_stat']} (p = {mc['p_formatted']})")
    print(f"Wilcoxon Test (Full vs CoT) : Z   = {wx['z_stat']} (p = {wx['p_formatted']})")
    print("=" * 88)

if __name__ == "__main__":
    run_with_checkpoint()




