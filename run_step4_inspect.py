import sys, os
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
lab = r"E:\TeachPree\Research_Academic_Services\GUARD_SQL_Research\guard_sql_lab"

for fname in ["run_real_llm_105.py", "generate_v4_master_all22.py", "upgrade_for_reviewer_v1.py"]:
    fpath = os.path.join(lab, fname)
    if os.path.exists(fpath):
        print(f"\n==================== {fname} ====================")
        with open(fpath, "r", encoding="utf-8", errors="replace") as f:
            txt = f.read()
            print(txt[:4000])

mo_path = os.path.join(lab, "model_outputs_105.csv")
if os.path.exists(mo_path):
    mo = pd.read_csv(mo_path)
    print("\n==================== model_outputs_105.csv ====================")
    print("Shape:", mo.shape, "Cols:", list(mo.columns))
    print(mo.head(2).to_string())
