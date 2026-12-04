import sys, os, glob
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
lab = r"E:\TeachPree\Research_Academic_Services\GUARD_SQL_Research\guard_sql_lab"

print("=== [1] INSPECT PARENT RAW MODEL CSVs (WITH ACTUAL SQL / TOKENS / TURNS / REGRESSIONS) ===")
raw_parent = sorted(glob.glob(os.path.join(lab, "results_105_*.csv")))
print(f"Found {len(raw_parent)} parent results_105_*.csv files.")
if raw_parent:
    sample_df = pd.read_csv(raw_parent[0])
    print("Sample parent file:", os.path.basename(raw_parent[0]))
    print("Shape:", sample_df.shape)
    print("Columns:", list(sample_df.columns))
    print(sample_df.head(2).to_string())

    # Scan across all 22 parent files for exact b/c pairs, turns, errors, tokens
    tot_b, tot_c = 0, 0
    reg_rows = []
    all_parent = []
    for fp in raw_parent:
        d = pd.read_csv(fp)
        d["_file"] = os.path.basename(fp)
        all_parent.append(d)
        # Identify cot and full accuracy columns dynamically
        cols_low = {c.lower(): c for c in d.columns}
        cot_c = next((c for k, c in cols_low.items() if "cot" in k and ("ex" in k or "acc" in k or "correct" in k or "pass" in k)), None)
        full_c = next((c for k, c in cols_low.items() if ("guard" in k or "full" in k) and ("ex" in k or "acc" in k or "correct" in k or "pass" in k)), None)
        if cot_c and full_c:
            b = int(((d[cot_c] == 0) & (d[full_c] == 1)).sum())
            c = int(((d[cot_c] == 1) & (d[full_c] == 0)).sum())
            tot_b += b
            tot_c += c
            if c > 0:
                regs = d[(d[cot_c] == 1) & (d[full_c] == 0)]
                for _, r in regs.iterrows():
                    reg_rows.append((os.path.basename(fp), r.to_dict()))
    print(f"\nParent 22-file sum: b = {tot_b}, c = {tot_c}")
    print(f"Found {len(reg_rows)} exact regression cases:")
    for fname, rdict in reg_rows:
        print(f"  -> FILE: {fname} | KEYS: { {k: v for k, v in rdict.items() if 'sql' not in k.lower()} }")
        for k, v in rdict.items():
            if "sql" in k.lower() or "err" in k.lower() or "plan" in k.lower() or "diag" in k.lower():
                print(f"       {k}: {str(v)[:220]}")

print("\n=== [2] INSPECT KEY LAB SCRIPTS ===")
for sname in [
    "ast_guardrail.py",
    "cost_self_correction.py",
    "extract_table5_table7_truth.py",
    "rebuild_clean_github.py",
    "generate_benchmark_105.py",
    "run_reviewer_part_b_experiments.py"
]:
    sp = os.path.join(lab, sname)
    if os.path.exists(sp):
        print(f"\n--- {sname} ({os.path.getsize(sp)} bytes) ---")
        with open(sp, "r", encoding="utf-8", errors="replace") as f:
            print(f.read()[:3500])
