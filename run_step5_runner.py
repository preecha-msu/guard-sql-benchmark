import sys, os, subprocess
sys.stdout.reconfigure(encoding="utf-8")
lab = r"E:\TeachPree\Research_Academic_Services\GUARD_SQL_Research\guard_sql_lab"

print("=== [1] TAIL OF run_real_llm_105.py (PROMPTS & API RUNNER) ===")
with open(os.path.join(lab, "run_real_llm_105.py"), "r", encoding="utf-8", errors="replace") as f:
    txt = f.read()
print(f"Total length of run_real_llm_105.py: {len(txt)} chars")
print(txt[18000:34000])
print("\n--- LAST 6000 CHARS ---")
print(txt[-6000:])

print("\n=== [2] INSPECT master_single_source_v2.py ===")
ms_path = os.path.join(lab, "master_single_source_v2.py")
if os.path.exists(ms_path):
    with open(ms_path, "r", encoding="utf-8", errors="replace") as f:
        print(f.read()[:6000])

print("\n=== [3] CHECK LOCAL OLLAMA & ENV API KEYS STATUS (SAFE MASKED) ===")
for k in ["LLM_PROVIDER", "LLM_BASE_URL", "OPENAI_API_KEY", "LLM_API_KEY", "GEMINI_API_KEY", "OPENROUTER_API_KEY", "DEEPINFRA_API_KEY"]:
    val = os.getenv(k)
    print(f"  Env {k:<20}: {'SET (len=' + str(len(val)) + ')' if val else 'NOT SET'}")

try:
    res = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=5)
    print("\nOllama local models:\n" + res.stdout)
except Exception as e:
    print("\nOllama check:", e)
