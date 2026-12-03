# DEPIXA — Single Source of Truth (SSOT)

> **Purpose:** Self-contained, unambiguous master specification for **Team 11** and **AI assistants** (Gemini Web, coding agents). If any older planning note conflicts with this file, **this file wins**.
>
> **Last Updated:** December 3, 2026  
> **Status:** Architecture & Scope Locked (`Path B`) — Ready for Implementation

---

## 1. Project Identity & Hard Guardrails

| Field | Locked Decision |
| :--- | :--- |
| **Project Name** | **Depixa** — *Automated Dependency Detection, Resolution & Environment Setup Desktop Application* |
| **Course & Institution** | Design Project-I (`SWE 4506`), Dept. of CSE, Islamic University of Technology (IUT) |
| **Team 11** | **Member 1:** Rakibur Rahman Ananta (`230042128`) · **Member 2:** S. M. Raiyan Al Arafat (`230042134`) · **Member 3:** Shudipto Sarwar (`230042142`) |
| **Supervisor** | Dr. Mohayeminul Islam (Assistant Professor, Dept. of CSE, IUT) |
| **GitHub Repo** | `https://github.com/EarthBoundBroccoli/Depixa.git` |
| **Host Python Requirement** | **Python 3.11+** to run Depixa itself (guarantees built-in `tomllib` and `sys.stdlib_module_names`). Depixa can provision target project environments for other Python versions via `uv`. |
| **Supported End-User OS** | **Windows 10/11 Desktop ONLY.** macOS and Linux are **not** supported end-user targets. |
| **Developer Environment Rule** | Team laptops are **2× Windows 11, 1× macOS** (max GPU **6 GB VRAM**). Therefore, `depixa_core/` **MUST** be pure cross-platform Python (`pathlib`, `subprocess`, no `winreg`/`pywin32`) so the macOS teammate can build and run `pytest` locally. Only `app/` packaging (`PyInstaller` / `Inno Setup`) targets Windows 10/11. |

### Non-Negotiable Rules (For All Developers & AI Agents)
1. **Python packages only:** Resolve PyPI packages for public GitHub Python repositories or local Python project folders. Do **not** build support for Node.js, Java, C++, OS databases, or `apt-get`/Docker containers.
2. **No arbitrary code execution:** Analyze repositories strictly with static `ast` parsing. Never execute cloned repository files, `setup.py`, or README shell commands.
3. **100% deterministic core (no mandatory AI/LLM):** Per the signed proposal and 6 GB VRAM ceiling, all mandatory features must work with **zero LLM / zero GPU**.
4. **Human-in-the-loop gate:** Never install packages globally or silently. Always present the resolved plan with evidence and wait for explicit user approval before creating `.venv` or installing.
5. **Headless core separation:** `depixa_core/` must never import `pywebview`, React, or UI code. It must work standalone via Python API / CLI for `pytest` and batch benchmarking.

---

## 2. Scope Boundaries: Mandatory vs. Stretch vs. Out of Scope

Coding agents and teammates **must** follow this boundary so Tier 1 & Tier 2 ship reliably within **7–8 active weeks**:

| Status | Feature | Notes |
| :--- | :--- | :--- |
| **MANDATORY (Tier 1 — Core)** | Public GitHub URL clone / local folder input; `requirements.txt` & static `pyproject.toml` parsing; `ast` import scan + stdlib/local filter; curated `ErrorPatternKB` + PyPI check; `uv` version resolution, `.venv` creation, install & `uv pip check`; `React + Tailwind + pywebview` approval UI | Must work end-to-end by Week 4. |
| **MANDATORY (Tier 2 — Research)** | Codebase-wide API call-site & alias/variable tracking; curated Breaking-API version constraint rules; curated Implicit Dependency detection rules (no `import` line); Python 2/3 syntax detector; Early Unfixability Detector (fail-fast); file:line evidence in UI; headless benchmark on FSE-2026 snippets + real GitHub repos | Must work end-to-end by Week 6–7. |
| **STRETCH (Tier 3 — Only After Tier 2 Passes)** | (a) Automated static `.py`/`.pyi` wheel signature inspection on candidate `uv` versions; (b) Exportable repaired `requirements.depixa.txt` with rationale comments; (c) Controlled post-install import smoke-test inside `.venv`; (d) Optional pluggable LLM last-resort toggle (`<=3B–4B` local or API); (e) Full 250-gist FSE-2026 run & `Inno Setup` `.exe` | Implement **only** if Tier 2 finishes ahead of schedule. Never block Tier 1/2 on these. |
| **OUT OF SCOPE (Do Not Build)** | Docker-out-of-Docker sandboxes; Linux `apt-get` C-extension injection; self-evolving runtime memory; mandatory 9B+ local LLM; non-Python ecosystems; multi-OS macOS/Linux distribution | Reserved for Semester 2 (`Design Project-II`) / publication phase. |

---

## 3. Research Context & Differentiation

### Key Verified Reference Literature
- **MEMRES** (`docs/papers/MEMRES_3803437.3808242.pdf`, FSE Companion '26): Proved LLM-first tools (`PLLM`: 54.7% on `HG2.9K`, ~120–180s median) waste time on deterministic errors—**33%** Python 2 under Python 3, **30%** import-name mismatches (`cv2` → `opencv-python`), **20%** version incompatibilities. Its deterministic-first **Confidence Cascade** achieved **86.6%** (15.2s median), with **68%** of successes using zero LLM calls.
- **FSE-AIware Competition 2026** (`docs/papers/FSE_dataset_3803437.3808243.pdf`, FSE Companion '26): Benchmarked `PLLM` (56.80%, 204.03s), `SMT-LLM` (85.60%, 35.25s; AST + `vermin` + PyPI + Z3 + selective LLM), and `MEMRES` (90.40%, 7.76s) on 250 test gists from 4,669 newly scraped gists. Identified **early detection of unsolvable cases** as a major open need.
- **Repository-Level & Breaking-API Context (2025–2026):** `Repo2Run` (NeurIPS '25) shows simple `pipreqs` achieves only **6.0%** environment-building success on 420 real GitHub repos (63.1% fail on version conflicts); `DependEval` (ACL '25 Findings) shows LLM gaps on multi-file repos; He & Xiao (Sep '26, `arXiv:2609.32618`) release **`PCBench-D`** with **830 verified deprecated-API mappings and exact runtime failure versions ($F$) across 33 Python libraries**.

### What Depixa Does That MEMRES and `uv` Do Not
1. **Multi-file repository & manifest reconciliation:** MEMRES evaluated single-file Gists with no manifests; Depixa fuses `requirements.txt`/`pyproject.toml` with codebase-wide `ast` analysis.
2. **Codebase-wide API call-site & breaking-update constraints:** Unlike `uv` (reads only declared versions) and MEMRES (13 regex call hints for package disambiguation only), Depixa tracks aliases, variable bindings, and method/kwarg call sites across files to infer version bounds (e.g., `df.append()` → `pandas<2.0`, `OneHotEncoder(sparse=...)` → `scikit-learn<1.4`, `np.float` → `numpy<1.24`).
3. **Implicit dependency detection:** Surfaces hidden runtime requirements lacking `import` lines (`pd.read_excel` → `openpyxl`, `FastAPI UploadFile/Form` → `python-multipart`, SQLAlchemy DB URIs → `psycopg2-binary`, `importlib.import_module("literal")`).
4. **Windows-first human-in-the-loop workflow + Fail-Fast:** Gives everyday Windows developers transparent file:line evidence, early unfixability warnings, and explicit install approval.

---

## 4. End-to-End 10-Stage Pipeline (Exact Data Flow)

```text
GitHub URL / Local Folder
  │
  ▼ [1. Ingest] Validate URL / destination, git clone safely
  ▼ [2. Manifests] Parse requirements.txt + static pyproject.toml (flag unsupported formats)
  ▼ [3. AST & API Tracker] Parse .py files (no exec), filter stdlib + local modules,
  │                        track aliases, variables, and (symbol, method, kwargs) call sites
  ▼ [4. Implicit Detector] Catch string-triggered backends, framework extras, dynamic imports
  ▼ [5. Package Mapper] ErrorPatternKB (200+ rules) -> Semantic hints -> PyPI check + placeholder filter -> Ambiguity queue
  ▼ [6. Compat Cascade] Py2 vs Py3 syntax check + requires-python + Breaking-API version bounds + Compatibility templates
  ▼ [7. Fail-Fast Check] Flag OS-locked / non-PyPI / missing-C-toolchain risks early
  ▼ [8. uv Resolver] Combine accepted packages & constraints -> run uv resolver -> parse conflicts
  ▼ [9. User Approval UI] Show Declared / Discovered / Implicit / Unresolved + file:line evidence -> Wait for Approve
  ▼ [10. Setup & Verify] uv venv -> uv pip install (stream logs) -> uv pip check -> Summary Report
```

---

## 5. Exact Repository Layout & Module Ownership

There is **one** canonical home for each module and **one** primary owner per module:

```text
Depixa/
├── SINGLE_SOURCE_OF_TRUTH.md      # Master spec (this file)
├── README.md
├── .gitignore
├── docs/
│   ├── papers/                    # MEMRES & FSE-2026 competition PDFs
│   ├── planning/                  # Detailed guides, walkthroughs, checklists
│   └── reports/                   # Signed SWE 4506 proposal PDF
├── depixa_core/                   # Pure cross-platform Python 3.11+ engine (NO pywebview imports)
│   ├── models.py                  # Shared Pydantic/dataclass JSON schemas (AnalysisResult, ResolutionPlan, InstallReport)
│   ├── ingest/                    # [Member 1] GitHub URL validation & safe git clone
│   ├── analyzer/                  # [Member 1] AST scanner, stdlib/local filter, API call-site tracker,
│   │                              #            implicit detector, Py2/3 syntax detector, unfixability classifier
│   ├── manifests/                 # [Member 2] requirements.txt & pyproject.toml parsers
│   ├── resolver/                  # [Member 2] ErrorPatternKB, breaking-API rules, PyPI metadata check, uv resolver adapter
│   └── env/                       # [Member 2] uv venv creator, uv pip install runner, uv pip check verifier
├── app/                           # [Member 3] pywebview entrypoint & Python<->JS JSON bridge (Windows target)
├── ui/                            # [Member 3] React + TypeScript + Vite + Tailwind CSS desktop interface
├── tests/                         # [All] pytest unit & integration tests + fixture repos
└── benchmarks/                    # [Member 2] Headless FSE-2026 snippet & GitHub repo evaluation scripts + CSV results
```

### Inter-Module Contracts (Do Not Break)
- **Member 1 → Member 2:** `depixa_core.ingest` + `depixa_core.analyzer` emit an `AnalysisResult` object/JSON containing: `manifests_found`, `external_imports`, `call_sites` (with `file:line`, `kwargs`), `implicit_candidates`, `python_signals`, and `unfixable_flags`.
- **Member 2 → Member 3:** `depixa_core.manifests` + `depixa_core.resolver` emit a `ResolutionPlan` object/JSON (packages, sources, inferred version bounds with `file:line` rationale, unresolved ambiguities, conflict explanations); `depixa_core.env` emits an `InstallReport` + streamed log lines.
- **Member 3:** `app/` + `ui/` call `depixa_core` strictly through these clean JSON/dataclass entrypoints.

---

## 6. Timeline Gates, Evaluation Standard & Fallbacks

### Milestone Gates
- **Tier 1 Gate (End of Week 4):** Full `clone → manifest + AST → KB map → uv resolve/install/verify` runs end-to-end inside the `pywebview` desktop UI. (Meets signed proposal floor.)
- **Tier 2 Gate (End of Week 6):** Codebase-wide API call-site tracking, Breaking-API rules, Implicit Dependency rules, Python 2/3 detector, Fail-Fast unfixability classifier, and file:line evidence UI are integrated.
- **Tier 3 Gate (Weeks 7–8):** Week 7 buffer + benchmark execution; Week 8 Windows packaging (`PyInstaller` + `Inno Setup`) + final report + 3-scenario demo (Clean Fix / Breaking API Caught / Unsolvable Caught Fast).

### Benchmark Standard (Tier 2/3 Evaluation)
- **Snippet Benchmark:** Run `depixa_core` headless on **100-gist pilot** (expand to full **250-gist FSE-2026 test set** if time permits) measuring resolution planning success rate, median/P90 runtime, and fail-fast detection rate; run full `.venv` install verification on **30–50 representative snippets**.
- **Repository Benchmark:** Curate **15 real public GitHub Python repositories** (covering missing imports, breaking API updates, implicit dependencies, version conflicts, and unsolvable cases) and measure end-to-end Windows setup success + ablation (`Basic AST` vs `Full Depixa Cascade`).

### Deterministic Fallback Rules (No Improvisation Needed)
1. **If `pywebview` / `Inno Setup` installer fails:** Ship `PyInstaller --onedir` folder + `.bat` launcher (or local localhost React UI fallback).
2. **If static `.py`/`.pyi` wheel inspection is slow or hits binary C-extensions:** Keep Stretch `(a)` disabled; rely on the curated Breaking-API Rule Base and label binary `.pyd`/`.so` extensions honestly.
3. **If C-extension compilation fails on Windows:** Never bundle C++ build tools or `apt-get`; report via `analyzer/unfixability.py`.
4. **If behind schedule at Week 6:** Freeze UI/features at **Tier 1**, guarantee 10–15 clean repo demos, and run a 50-snippet benchmark.
