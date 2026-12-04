import os, glob, json
import pandas as pd

print("=== [A] CHECK PARENT LAB DIRECTORY FOR RAW SQL LOGS / RUNNER SCRIPTS ===")
parent_dir = os.path.abspath("..")
print("Parent dir:", parent_dir)
if os.path.exists(parent_dir):
    for item in sorted(os.listdir(parent_dir)):
        full_p = os.path.join(parent_dir, item)
        kind = "DIR" if os.path.isdir(full_p) else f"FILE ({os.path.getsize(full_p)//1024} KB)"
        print(f"  - {item:<45} [{kind}]")

print("\n=== [B] CHECK INDIVIDUAL FILES IN raw_logs_22_models/ ===")
indiv_files = [f for f in sorted(glob.glob("raw_logs_22_models/*.csv")) if "combined" not in os.path.basename(f)]
print(f"Found {len(indiv_files)} individual model CSVs.")
if indiv_files:
    df0 = pd.read_csv(indiv_files[0])
    print(f"Sample file: {os.path.basename(indiv_files[0])} | shape={df0.shape} | cols={list(df0.columns)}")
    # Check regressions across individual files
    total_b, total_c = 0, 0
    for f in indiv_files:
        d = pd.read_csv(f)
        if "ex_cot" in d.columns and "ex_guard_full" in d.columns:
            b = int(((d["ex_cot"] == 0) & (d["ex_guard_full"] == 1)).sum())
            c = int(((d["ex_cot"] == 1) & (d["ex_guard_full"] == 0)).sum())
            total_b += b
            total_c += c
            if c > 0:
                print(f"  -> Regressions in {os.path.basename(f)}: b={b}, c={c}")
    print(f"Sum across individual CSVs: b={total_b}, c={total_c}")

print("\n=== [C] CHECK summary_all_22_models.csv & results_table5_ablation_all22models.csv ===")
s22 = pd.read_csv("summary_all_22_models.csv")
print(s22.to_string(index=False))

ab22 = pd.read_csv("results_table5_ablation_all22models.csv")
print("\nAblation method_id unique values & macro means:")
print(ab22.groupby("method_id")[["avg_llm_calls", "model_ex_pct", "cohort_22model_macro_ex_pct"]].mean().round(2).to_string())

print("\n=== [D] INSPECT verify_paper_statistics.py & ast_guardrail.py ===")
for script_name in ["verify_paper_statistics.py", "ast_guardrail.py"]:
    if os.path.exists(script_name):
        print(f"\n--- {script_name} ---")
        with open(script_name, "r", encoding="utf-8") as f:
            print(f.read()[:4500])

print("\n=== [E] SAMPLE 3 ITEMS FROM benchmark_105.json ===")
with open("benchmark_105.json", "r", encoding="utf-8") as f:
    b105 = json.load(f)
for row in b105[:3]:
    print(json.dumps(row, ensure_ascii=False, indent=2))
