import os, json, glob
import pandas as pd
import numpy as np
from scipy import stats

print("=" * 80)
print("GUARD-SQL RESUBMISSION REAL-DATA AUDIT REPORT")
print("=" * 80)

# 1. Inspect directory files and columns
files = sorted(os.listdir("."))
print("\n[1] REPOSITORY FILES:", files)

for fname in [
    "results_105_all22models_combined.csv",
    "summary_all_22_models.csv",
    "summary_category_breakdown_22.csv",
    "results_table5_ablation_all22models.csv",
    "results_table5_ablation_6models.csv",
    "results_external_validation_200.csv",
    "results_human_reference_105.csv",
    "human_sample_gold_21.csv"
]:
    if os.path.exists(fname):
        df_tmp = pd.read_csv(fname)
        print(f" -> {fname}: shape={df_tmp.shape}, cols={list(df_tmp.columns)}")

raw_logs = sorted(glob.glob("raw_logs_22_models/*.csv"))
if raw_logs:
    df_sample_raw = pd.read_csv(raw_logs[0])
    print(f" -> raw_logs_22_models/ ({len(raw_logs)} files), sample '{os.path.basename(raw_logs[0])}': shape={df_sample_raw.shape}, cols={list(df_sample_raw.columns)}")

# 2. Detailed Analysis on Combined 22-Model Log (N = 2,310)
df = pd.read_csv("results_105_all22models_combined.csv")
print("\n" + "=" * 80)
print("[2] TURN DISTRIBUTION (K = 0, 1, 2) & CALL OVERHEAD (Reviewer 1.1 & Reviewer 2 IV.5)")
print("=" * 80)
call_cols = [c for c in df.columns if "call" in c.lower() or "turn" in c.lower() or "iter" in c.lower()]
tok_cols = [c for c in df.columns if "tok" in c.lower() or "cost" in c.lower() or "lat" in c.lower()]
sql_cols = [c for c in df.columns if "sql" in c.lower() or "err" in c.lower() or "diag" in c.lower() or "plan" in c.lower()]
print("Call/Turn columns:", call_cols)
print("Token/Cost/Latency columns:", tok_cols)
print("SQL/Error/Plan columns:", sql_cols)

if "llm_calls_guard_full" in df.columns:
    # calls = 1 -> K=0 correction turns; calls = 2 -> K=1 turn; calls = 3 -> K=2 turns
    turns = df["llm_calls_guard_full"] - 1
    ex_col = "ex_guard_full" if "ex_guard_full" in df.columns else [c for c in df.columns if "full" in c and "ex" in c][0]
    for k_val in sorted(turns.unique()):
        sub = df[turns == k_val]
        succ = sub[ex_col].sum()
        fail = len(sub) - succ
        print(f" K = {k_val} extra turns (Total Calls={k_val+1}): n = {len(sub)} ({len(sub)/len(df)*100:.2f}%) | Solved = {succ} ({succ/len(sub)*100:.2f}%), Still Failed = {fail} ({fail/len(sub)*100:.2f}%)")

# 3. Remaining Failures (645 / 2,310 = 27.9%) & Regressions (c = 6) (R1.2, R2 IV.8, R2 VI.8)
print("\n" + "=" * 80)
print("[3] REMAINING FAILURES & 6 REGRESSIONS BREAKDOWN")
print("=" * 80)
cot_col = "ex_cot" if "ex_cot" in df.columns else [c for c in df.columns if "cot" in c and "ex" in c][0]
zs_col = "ex_zero_shot" if "ex_zero_shot" in df.columns else [c for c in df.columns if ("zs" in c or "zero" in c) and "ex" in c][0]
full_col = "ex_guard_full" if "ex_guard_full" in df.columns else [c for c in df.columns if "full" in c and "ex" in c][0]
cat_col = "category" if "category" in df.columns else [c for c in df.columns if "cat" in c.lower()][0]
mod_col = "model_id" if "model_id" in df.columns else [c for c in df.columns if "model" in c.lower()][0]
qid_col = "query_id" if "query_id" in df.columns else df.columns[0]

rem_fail = df[df[full_col] == 0]
print(f"Total Remaining Failures under GUARD-SQL Full: {len(rem_fail)} / {len(df)} ({len(rem_fail)/len(df)*100:.2f}%)")
print("Remaining Failures by Category:")
print(rem_fail[cat_col].value_counts().sort_index())

regressions = df[(df[cot_col] == 1) & (df[full_col] == 0)]
print(f"\nTotal Discordant Regressions (CoT=1 -> Full=0): {len(regressions)}")
print(regressions[[mod_col, qid_col, cat_col] + [c for c in ["variation", "schema_name"] if c in df.columns]].to_string(index=False))

# 4. CoT vs Zero-Shot Per-Model Delta & Exact Stats (R2 Abs.3, Intro.1, VI.6)
print("\n" + "=" * 80)
print("[4] COT DEGRADATION PER-MODEL DELTA & UNIFIED MULTI-LEVEL STATS")
print("=" * 80)
m_grp = df.groupby(mod_col)[[zs_col, cot_col, full_col]].mean() * 100.0
m_grp["cot_minus_zs"] = m_grp[cot_col] - m_grp[zs_col]
m_grp = m_grp.sort_values("cot_minus_zs")
print(m_grp.round(2).to_string())

n_worse = (m_grp["cot_minus_zs"] < -1e-9).sum()
n_better = (m_grp["cot_minus_zs"] > 1e-9).sum()
n_tied = (m_grp["cot_minus_zs"].abs() <= 1e-9).sum()
print(f"\nModel counts: CoT Worse={n_worse}, CoT Better={n_better}, Tied={n_tied}")
print(f"Binomial Sign Test (n_worse vs n_better, two-sided): p = {stats.binomtest(n_worse, n_worse + n_better, 0.5).pvalue:.6f}")
print(f"Binomial Sign Test (16 out of 22 total): p = {stats.binomtest(n_worse, 22, 0.5).pvalue:.6f}")
w_mod = stats.wilcoxon(m_grp[cot_col], m_grp[zs_col])
print(f"22-Model Paired Wilcoxon (CoT vs ZS): stat={w_mod.statistic}, p={w_mod.pvalue:.6f}")

if "seed_id" in df.columns:
    s_grp = df.groupby("seed_id")[[zs_col, cot_col, full_col]].mean() * 100.0
    w_seed_cot = stats.wilcoxon(s_grp[cot_col], s_grp[zs_col])
    w_seed_full = stats.wilcoxon(s_grp[full_col], s_grp[cot_col])
    print(f"21-Seed Paired Wilcoxon (CoT vs ZS): stat={w_seed_cot.statistic}, p={w_seed_cot.pvalue:.6e}")
    print(f"21-Seed Paired Wilcoxon (Full vs CoT): stat={w_seed_full.statistic}, p={w_seed_full.pvalue:.6e}")

# 5. External Validation 200 Breakdown (R2 Abs.2, VI.3, VI.4)
if os.path.exists("results_external_validation_200.csv"):
    print("\n" + "=" * 80)
    print("[5] EXTERNAL VALIDATION 200 BREAKDOWN")
    print("=" * 80)
    df_ext = pd.read_csv("results_external_validation_200.csv")
    print(df_ext.head(3).to_string())
    for col in df_ext.columns:
        if df_ext[col].nunique() <= 15:
            print(f" -> Value counts for '{col}':\n{df_ext[col].value_counts(dropna=False)}\n")

# 6. Benchmark JSON inspection (Check Gold SQL Nesting, Categories, Schemas)
if os.path.exists("benchmark_105.json"):
    print("\n" + "=" * 80)
    print("[6] BENCHMARK_105.JSON KEYS & SAMPLE")
    print("=" * 80)
    with open("benchmark_105.json", "r", encoding="utf-8") as f:
        bdata = json.load(f)
    if isinstance(bdata, dict):
        print("Top-level JSON keys:", list(bdata.keys()))
        for k, v in bdata.items():
            if isinstance(v, list) and len(v) > 0:
                print(f" -> Key '{k}': list of {len(v)} items; sample keys: {list(v[0].keys()) if isinstance(v[0], dict) else type(v[0])}")
    elif isinstance(bdata, list):
        print(f"List of {len(bdata)} items; sample keys:", list(bdata[0].keys()))

# 7. Check existing Python scripts in repo (to see if runner / API harness is present)
py_files = sorted(glob.glob("*.py"))
print("\n[7] PYTHON SCRIPTS IN REPO:", py_files)
