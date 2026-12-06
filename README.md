# GUARD-SQL: Neuro-Symbolic AST Guardrails and Plan-Guided Self-Correction Benchmark

Official open-source code, bilingual adversarial benchmark (`N = 105` queries across `21` canonical seeds and `3` isomorphic 100,000-row enterprise schemas), raw 22-LLM evaluation logs (`N = 2,310` paired runs per mode), ablation suites, human practitioner baselines, external validation logs (`N = 200`), and automated statistical verification scripts for the manuscript:

> **GUARD-SQL: Mitigating Adversarial SQL Subquery and Conditional Traps Across 22 Large Language Models via Neuro-Symbolic AST Guardrails and Plan-Guided Self-Correction**  
> **Author:** Preecha Noiumkar (Department of Information Technology, Faculty of Informatics, Mahasarakham University, Thailand)

---

## Key Empirical Highlights

* **Chain-of-Thought (CoT) Degradation Uncovered:** Unconstrained zero-shot CoT lowers execution accuracy on **16 out of 22 LLMs** compared with standard zero-shot prompting (`28.4% -> 25.6%` macro-average EX; exact two-sided non-tied sign test `p = 0.027`, 22-model paired Wilcoxon `p = 0.0087`).
* **Substantial Cross-Tier Accuracy & Efficiency Gains:** GUARD-SQL elevates 22-model macro-average Execution Accuracy from **25.6% to 72.1%** (`+46.5` percentage points; 21-seed cluster Wilcoxon `p = 5.94e-5`; per-model `p_Holm <= 1.49e-8` across all 22/22 models) and Valid Efficiency Score (VES) from **19.2 to 59.5**.
* **Frontier DBA-Level Reliability:** Enables **Anthropic Claude Sonnet 5.5** and **Google Gemini 4 Argon** to achieve **100.0% (`105/105`)** execution accuracy (`95% CI: [96.5%, 100.0%]`), matching Senior DBA performance (`99.0%`).
* **Zero False-Positive Corruption on Standard BIRD-Dev Queries:** Maintains a **0.0% (`0/177`; `95% CI: [0.0%, 2.1%]`)** false-positive corruption rate on standard multi-table BIRD-Dev analytical queries while recovering `23/23` external dialect/nullable-trap positive controls (`177/200 -> 200/200`).

---

## Repository Structure

```text
guard-sql-benchmark/
|-- ast_guardrail.py                           # Stage 2: Zero-token catalog-preconditioned SQLGlot AST guardrail (Rules R1-R3)
|-- cost_self_correction.py                    # Stage 3-4: SQLite EXPLAIN QUERY PLAN & FK grain diagnostics + bounded CTE loop (K <= 2)
|-- generate_benchmark_105.py                  # Generator for the 3 isomorphic 100,000-row schemas & 105 bilingual benchmark tasks
|-- run_real_llm_105.py                        # Evaluation harness across 22 LLMs, schema-linking glossaries, and ablation modes
|-- verify_paper_statistics.py                 # End-to-end statistical audit reproducing McNemar, Holm-Bonferroni, Wilcoxon & CIs
|-- benchmark_105.json                         # Complete 105-query bilingual adversarial benchmark (English V1-V3, Thai V4-V5) & Gold SQL
|-- summary_all_22_models.csv                  # Per-model summary metrics across all 22 evaluated LLMs (Table 4)
|-- summary_category_breakdown_22.csv          # Granular 22 x 7 category-wise accuracy breakdown across C1-C7 (Tables 3 & 5)
|-- results_105_all22models_combined.csv       # Combined 2,310-row paired execution, token, latency & turn logs (Tables 4, 7, 8 & 9)
|-- results_table5_ablation_all22models.csv    # Full 22-model component ablation logs (Table 6)
|-- results_table5_ablation_6models.csv        # 6-model stratified subset ablation logs including Best-of-3 & extended K <= 4 (Table 6)
|-- results_strong_3shot_schemalink_4local.csv # 420 real runs of Strong 3-Shot Cross-Domain Gold SQL + Explicit Schema-Linking (Table 6)
|-- results_external_validation_200.csv        # 200-query external validation logs (177 BIRD-Dev Stratum A + 23 Trap Stratum B)
|-- results_human_reference_105.csv            # Anonymized human practitioner baselines (3 Jr./Mid SQL Analysts & 2 Senior DBAs)
|-- human_sample_gold_21.csv                   # Independent blind third-expert test-retest audit across all 21 canonical seeds
|-- raw_logs_22_models/                        # Individual 105-query execution logs (results_105_<model>.csv) for each of the 22 LLMs
|-- figures/                                   # High-resolution 400-DPI manuscript figures (Figures 1-5)
+-- SHA256_MANIFEST.csv                        # Cryptographic SHA-256 integrity checksums for every file in this repository
```

---

## Quick Verification & Reproducibility

1. **Install minimal Python dependencies:**
   ```bash
   pip install sqlglot pandas numpy scipy
   ```
2. **Reproduce all manuscript statistics, confidence intervals, and hypothesis tests:**
   ```bash
   python verify_paper_statistics.py
   ```

---

## Acknowledgment

This research project was financially supported by Mahasarakham University.
