# Possible Paths & Recommended Direction

Because you have **7–8 active weeks**, **3 team members**, **other courses**, and a supervisor (**Dr. Mohayeminul Islam**) who expects something **clean, demoable, and research-worthy** (with a chance to publish next semester), choosing the right scope now is everything.

Here are the **3 realistic paths** you can take.

---

## Comparison of the 3 Paths

| Criterion | Path A: Safe Engineering Baseline | Path B: Recommended ("Cascade + Benchmark") | Path C: Full Agentic MEMRES Clone |
| :--- | :--- | :--- | :--- |
| **What you build** | Exact signed proposal only (basic AST + simple map + `uv` + GUI) | Signed proposal **+** MEMRES-style deterministic **Confidence Cascade** + **Early Unfixability Detector** + **Quantitative Benchmark** (Optional LLM toggle) | Docker-in-Docker sandbox + Linux `apt-get` injection + Self-Evolving Memory + mandatory local 9B LLM + GUI |
| **Finishability in 7–8 wks** | Very High (95%) | **High (85–90%)** | Low (30% — high risk of broken demo) |
| **Research value for Supervisor** | Low–Medium (mostly an engineering wrapper around `uv`) | **High** (adapts 2026 FSE SOTA to multi-file repos + Windows + human-in-the-loop, backed by real numbers) | High in theory, *zero* if unfinished |
| **Hardware needed by users** | Normal Windows laptop | Normal Windows laptop (LLM optional) | 10+ GB VRAM GPU + Docker Desktop |
| **Path to Semester-2 Paper** | Weak (would have to rebuild engine) | **Direct** (add Docker validation + LLM/memory + broader repo benchmark next sem) | Same, but burns out team this sem |

---

## Path A: Safe Engineering Baseline ("Proposal-Only")
- **How it works:** Strictly implement Use Cases 1–7 from `Team_11_DP_01_Project_Proposal-signed.pdf` with a basic import-to-PyPI dictionary and `uv pip install`.
- **Pros:** Least risky; guarantees a working desktop demo.
- **Cons:** If Dr. Mohayeminul asks *"How is this different from running `pipreqs` + `uv`?"* or *"Where is the research contribution from the 2026 papers you read?"*, Path A has a thin answer.
- **Verdict:** Use this only as your **Emergency Fallback Floor** (see [03_ROADMAP_AND_FALLBACKS.md](./03_ROADMAP_AND_FALLBACKS.md)).

---

## Path B: Recommended Path ("Proposal + Deterministic MEMRES Cascade + Evaluation")

This path keeps the **exact Windows desktop UX** you promised in your proposal, while upgrading the **Python engine** with the highest-impact, fastest-to-build ideas from **MEMRES** and the **FSE-2026 Competition Paper**:

### What makes Path B "Research-Worthy" without exploding the workload?
1. **A 4-Stage Deterministic Confidence Cascade (No GPU Required):**
   - **Level 1 — Manifest + Curated KB + Implicit Usage Rules:** Parse `requirements.txt`/`pyproject.toml`, `ErrorPatternKB` (200+ import→PyPI mappings, placeholder filter), **plus Implicit Dependency Detection** (detecting hidden runtime backends/extras with no `import` line, e.g., `pd.read_excel` → `openpyxl`, `FastAPI UploadFile` → `python-multipart`, `sqlalchemy("postgresql://...")` → `psycopg2-binary`, `importlib.import_module("...")`).
   - **Level 2 — Codebase-Wide API Tracking & Version-Signature Matching:** Track import aliases, variable bindings, and method/kwarg call sites across the whole repository; apply **Breaking-API Version Constraints** (e.g., `df.append()` → `pandas<2.0`, `OneHotEncoder(sparse=...)` → `scikit-learn<1.4`, `np.float` → `numpy<1.24`), Python 2/3 syntax indicators, and *(stretch/research core)* static `.py`/`.pyi` wheel signature verification against candidate versions!
   - **Level 3 — Fast Unfixability Estimator (Fail-Fast):** Detect system-only/OS-locked/non-PyPI packages (`gtk`, `RPi.GPIO`, `pymol`, `maya.cmds`, missing C-build markers) *before* wasting time in `uv` or installation.
   - **Level 4 — `uv` Constraint Solver + Human Review:** Merge declared + accepted discovered + implicit + API-constrained packages, resolve via `uv`, and explain *why* each package/version was chosen or conflicted.
   - *(Optional Bonus Level 5 — Pluggable LLM Last Resort):* If time allows in Week 7, add an **optional** toggle (e.g., Ollama or API) *only* for unresolved/ambiguous imports or plain-English conflict explanations. If skipped, your app is still 100% complete!
2. **Real Quantitative Evaluation (What turns a 3rd-year project into a research project):**
   - **Dataset 1 (From FSE-2026 Papers):** Take a clean subset (e.g., **100–250 Python snippets** from `HG2.9K` / the FSE-2026 competition set) and run Depixa's **headless Python engine** (no GUI needed for batch testing!) to measure:
     - **Resolution / Identification Rate** (and % solved *without* any LLM),
     - **Median & P90 Time**,
     - **Fail-Fast Accuracy** on unsolvable cases.
   - **Dataset 2 (Your Unique Repo Contribution):** Curate **15 real public GitHub Python repositories** (missing dependencies, breaking API updates, implicit libraries, version conflicts, and unsolvable cases—drawing from Repo2Run / real repos) and evaluate end-to-end Windows setup success.
   - **Why this impresses a supervisor:** You walk into your defense with **charts, ablation numbers** (e.g., "Basic `ast` alone vs. `ast + ErrorPatternKB + Semantic Hints + Cascade`"), and **honest failure root-cause percentages** — matching the exact style of the FSE 2026 papers!

---

## Path C: Full Agentic MEMRES Clone (Why NOT to Pick This Now)
- Building Docker-out-of-Docker orchestration, `apt-get` C-extension injection, 50K-repo co-occurrence mining from scratch, self-evolving memory with prompt-poisoning defenses, AND a polished React/`pywebview` Windows installer in 7–8 weeks alongside other courses is **over-scoped**.
- Even MEMRES's 6-author team ran on Ubuntu + RTX 5070 + Docker without a desktop GUI or multi-file manifest merging.
- **Smart move:** Save Docker sandbox verification + Self-Evolving Memory + LLM Reflexion loop for **Design Project-II / Research Paper next semester**!

---

## Suggested 3-Person Team Split (For Path B)

Keeping the Python engine cleanly separated from the UI (as your proposal specifies) lets all 3 members work in parallel with minimal merge conflicts (**Member 1:** Rakib · **Member 2:** Raiyan · **Member 3:** Shudipto):

| Member Role | Owns | Key Deliverables |
| :--- | :--- | :--- |
| **Member 1: Static Engine & Codebase Analysis** | `depixa_core/ingest` + `depixa_core/analyzer` (Git cloning, AST scanner, stdlib/local filter, codebase-wide API call-site tracker, implicit rules, Py2/3 & unfixability classifier) | Emits clean `AnalysisResult` JSON + `pytest` unit tests |
| **Member 2: Manifests, Cascade Resolver & Benchmark** | `depixa_core/manifests` + `depixa_core/resolver` + `depixa_core/env` + `benchmarks/` (TOML/requirements parsers, `ErrorPatternKB` + `PCBench-D` breaking-API rules, `uv` resolve/venv/install/`uv pip check`, FSE-2026 & GitHub eval) | `uv` adapter, `ResolutionPlan`/`InstallReport`, benchmark CSVs/charts |
| **Member 3: Desktop UI & Windows Packaging** | `app/` + `ui/` (`React + TypeScript + Tailwind` screens, `pywebview` JSON bridge, Review/Approval table with `file:line` evidence, Progress/Logs view, PyInstaller + Inno Setup Windows packaging) | Polished Windows desktop GUI + installable `.exe` / demo flow |

*(Tip: Rotate or pair up during Week 6–7 integration and Week 8 report/slides so everyone understands the whole system for the viva!)*

---

## How Path B Feeds a Publishable Paper Next Semester

If Dr. Mohayeminul wants to turn this into a paper next semester (e.g., ASE / MSR / SANER / FSE workshop/tool track):
- **Title angle:** *"Depixa: From Snippet-Level to Repository-Level Hybrid Dependency Resolution with Human-in-the-Loop Verification"*
- **Your novel gaps over MEMRES (2026) & `uv`/`pip`:**
  1. **Codebase-wide API signature & breaking-update matching** (constraining versions from actual function/kwarg calls across files, not just `import` lines),
  2. **Implicit dependency detection** (catching string-triggered backends & framework extras with zero `import` statements),
  3. **Multi-file repositories + Manifest/Code discrepancy** (reconciling stale `requirements.txt` / `pyproject.toml` against actual AST usage),
  4. **Windows-first non-Docker resolution + Early Unfixability Classification + Human-in-the-loop UI**,
  5. **Next-semester add-ons for the paper:** Full automated `.py`/`.pyi` wheel signature index across PyPI releases + optional LLM Reflexion fallback + lightweight execution verification + benchmark vs. PLLM and MEMRES.
