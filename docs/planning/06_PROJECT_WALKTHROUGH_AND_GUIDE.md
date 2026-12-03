# Depixa — Complete Step-by-Step Guide (Plain English)

If your brain feels overloaded from reading the proposal, the 2026 research papers, and supervisor feedback, **read only this file**. It explains the entire project as one straight line from start to finish, translates every technical term into normal words, and shows who builds what and when.

---

## 1. The Big Idea in Two Sentences

When someone downloads a Python project from GitHub, it often fails to run because libraries are missing from `requirements.txt`, import names don't match `pip install` names, or newer library updates broke old function calls. **Depixa** is a Windows desktop app that automatically scans the repository, builds a safe, version-compatible install plan, asks the user to approve it, and sets up a clean virtual environment.

---

## 2. How Depixa Works: Step 1 → Step 10 (In Exact Order)

Imagine a user opens **Depixa**, pastes a GitHub link (or picks a local folder), and clicks **Analyze**. Here is the exact journey inside Depixa:

### Step 1: Take the Repo / Folder Input
- **What happens:** The user pastes a public GitHub URL (e.g., `https://github.com/someone/cool-project`) and picks a folder on their PC. Depixa checks the link is valid and uses **Git** to download (`clone`) the repo without overwriting anything already in that folder.
- **Plain English:** *"Grab the project onto the user's computer safely."*

### Step 2: Read Existing Dependency Files ("Manifests")
- **What happens:** Depixa checks if the project already has a `requirements.txt` or `pyproject.toml` file and reads what packages and version rules the original author wrote down (e.g., `requests>=2.28`, `requires-python = ">=3.10"`).
- **If missing or weird:** If there is no `requirements.txt`, or if it uses an unsupported setup file (like a complex `setup.py`), Depixa **does not crash**—it notes the warning and moves on to scan the actual Python code.
- **Plain English:** *"Check the author's shopping list first (even if it's incomplete or missing)."*

### Step 3: Scan All Python Code & Track How Libraries Are Used
- **What happens:** Depixa reads every `.py` file using Python's built-in **AST (Abstract Syntax Tree)** reader. Crucially, **it never runs the repo's code** (safe against malicious or broken scripts).
- **What it ignores:**
  - **Standard library** imports built into Python itself (`os`, `sys`, `json`, `math`, `pathlib`),
  - **Local project files** inside the same repo (e.g., `from utils import helper` when `utils.py` exists right there in the repo).
- **What it tracks beyond line 1 (Your Supervisor's Point #1):**
  - Not just `import pandas as pd`! It follows the nickname `pd` and variables created from it (like `df = pd.read_csv(...)`) across files to record **which functions/methods and keyword arguments** are actually called (e.g., `df.append(...)` or `OneHotEncoder(sparse=False)`).
- **Plain English:** *"Read all the `.py` files safely like a book, cross out built-in/local files, and write down every external library + which specific features of it the code calls."*

### Step 4: Catch Hidden ("Implicit") Libraries With No `import` Line (Supervisor's Point #3)
- **What happens:** Sometimes a project crashes with `ModuleNotFoundError` even when every `import` line is installed, because a library triggers another library behind the scenes using text strings or framework features.
- **Examples Depixa catches automatically:**
  - `pd.read_excel(...)` → secretly requires `openpyxl` (or `xlrd`)
  - `pd.read_parquet(...)` → secretly requires `pyarrow`
  - `sqlalchemy.create_engine("postgresql://...")` → secretly requires `psycopg2-binary`
  - `FastAPI` using `UploadFile` or `Form(...)` → secretly requires `python-multipart`
  - `pydantic` using `EmailStr` → secretly requires `email-validator`
  - `importlib.import_module("yaml")` → dynamic import string!
- **Plain English:** *"Catch the invisible libraries that aren't written at the top as `import ...`."*

### Step 5: Map Short / Weird Import Names to Real PyPI Package Names
- **What happens:** In Python, the name you `import` in code is often **not** the name you `pip install` (e.g., `cv2` → `opencv-python`, `PIL` → `Pillow`, `sklearn` → `scikit-learn`, `bs4` → `beautifulsoup4`, `yaml` → `PyYAML`).
- **How Depixa knows:** It checks a **Curated Knowledge Base (200+ verified mappings)** + **Semantic usage hints** (e.g., `Image.open()` confirms `Pillow`) + **PyPI metadata** (and rejects suspicious 1-release placeholder/junk packages).
- **If unsure:** If two different PyPI packages use the same import name, Depixa marks it **Needs User Choice** instead of guessing silently.
- **Plain English:** *"Translate code nicknames into real installable package names—and ask the human if ambiguous."*

### Step 6: Check Python Version & Breaking API Updates (Supervisor's Point #2 + MEMRES)
- **What happens:**
  1. **Python 2 vs Python 3 check:** Scans for old Python 2 syntax (`print "hi"`, `raw_input()`, `urllib2`) vs Python 3 syntax (`f"..."`, `async def`). Remember: in the MEMRES paper, **33% of failures** were just Python 2 code run on Python 3!
  2. **Breaking-API Version Matching:** Checks the function calls found in Step 3 against known breaking library updates (including curated rules from the 2026 **`PCBench-D`** dataset of 830 verified breaking changes across 33 top libraries):
     - Found `df.append(...)`? Add rule **`pandas<2.0`** (because `pandas 2.0` deleted `.append()`).
     - Found `OneHotEncoder(sparse=...)`? Add rule **`scikit-learn<1.4`** (renamed to `sparse_output`).
     - Found `np.float`? Add rule **`numpy<1.24`**.
     - *(Stretch/Research upgrade:)* Peek inside candidate `.whl` (`.py`/`.pyi` stub files) to double-check that called functions/arguments actually exist in the proposed version!
- **Plain English:** *"Make sure we don't install Python 3 on Python 2 code, or install a brand-new library version that deleted a function the code uses."*

### Step 7: Catch Unsolvable Cases Early ("Fail-Fast" — Research Highlight)
- **What happens:** Before trying to install anything, Depixa checks if the project asks for things that **cannot** work automatically on a normal Windows laptop:
  - Linux/hardware-only libraries (`gtk`, `RPi.GPIO`, `fcntl`, `maya.cmds`),
  - Deleted or non-PyPI packages (like `pymol`),
  - Old C-extension packages with no Windows prebuilt installer when no C++ compiler is present.
- **Why this matters:** Instead of hanging for 5 minutes and crashing weirdly, Depixa flags it in **1–2 seconds** with an honest explanation.
- **Plain English:** *"Spot impossible setups immediately so we don't waste the user's time."*

### Step 8: Ask `uv` to Solve Exact Compatible Versions
- **What happens:** Depixa combines:
  - Declared packages (Step 2) +
  - Discovered missing & implicit packages (Steps 3–5) +
  - Python & API version constraints (Step 6)
  and hands that combined list to **`uv`** (an ultra-fast modern Python resolver). `uv` calculates exact compatible versions for every package *and* all of their indirect sub-dependencies.
- **If two packages clash:** `uv` reports the exact conflict (e.g., Package A needs `numpy<2` while Package B needs `numpy>=2`), and Depixa displays the reason clearly in the UI.
- **Plain English:** *"Let `uv` do the hard math to pick exact versions where everything agrees."*

### Step 9: Show the Plan & Ask User Approval (Human-in-the-Loop)
- **What happens:** Depixa shows one clean review table in the desktop UI:
  - What came from `requirements.txt` vs. what Depixa discovered in code,
  - Why any version pin was added (e.g., *"Pinned `pandas<2.0` because `train.py:42` calls `df.append()`"*),
  - Which target Python version & `.venv` folder will be used,
  - Any warnings or uncertain packages waiting for a checkbox/dropdown choice.
- **Rule:** **Nothing is installed until the user clicks Approve.**
- **Plain English:** *"Show the user the full receipt and get a 'Yes' before touching their disk."*

### Step 10: Create Isolated `.venv`, Install & Verify
- **What happens:**
  1. Depixa runs `uv venv` to create an isolated virtual environment inside the project folder (so your global system Python stays 100% clean).
  2. Runs `uv pip install` with live progress & logs in the UI.
  3. Runs `uv pip check` (consistency verification) and shows a clear final report: what succeeded, where the `.venv` lives, and anything still unresolved.
- **Plain English:** *"Install everything safely in its own bubble and double-check nothing is broken."*

---

## 3. Plain-English Glossary (All Technical Terms Decoded)

| Term | Plain-English Meaning |
| :--- | :--- |
| **AST (`ast`)** | Python's built-in "code grammar reader." Lets Depixa read `import`s and function calls safely **without executing** the repo's code. |
| **PyPI** | The official Python Package Index (where `pip install` downloads libraries from). |
| **Manifest** | A project's official dependency list file—mainly `requirements.txt` or `pyproject.toml`. |
| **`uv`** | A super-fast modern Python tool (written in Rust) that replaces `pip` + `venv` + `pyenv`. Depixa uses it to solve version conflicts, create `.venv`, install packages, and verify installs (`uv pip check`). |
| **`.venv` (Virtual Environment)** | A private folder per project containing its own Python packages so Project A's versions never break Project B. |
| **Confidence Cascade** | The core idea from the **MEMRES (2026)** paper: try fast, reliable, rule-based checks first (KB → code usage → heuristics → `uv`) before ever needing slow/expensive AI. |
| **ErrorPatternKB** | A curated lookup table of 200+ `import name → PyPI package name` pairs, name fixes, and known bad/placeholder package filters. |
| **API Signature Tracking** | Following imported libraries and variables through the code to see *which functions and keyword arguments* are called—not just the `import` line. |
| **Breaking-API Constraint** | A version limit inferred from code usage (e.g., seeing `df.append()` forces `pandas<2.0`). |
| **Implicit Dependency** | A package a project needs at runtime even though it has **no `import` line** in the code (e.g., `openpyxl` for `pd.read_excel`). |
| **`.pyi` Stub / Wheel Inspection** | Checking the lightweight `.py` or type-hint (`.pyi`) files inside a downloadable Python `.whl` file to see what functions/arguments exist in a given version, without installing or running it. |
| **Early Unfixability / Fail-Fast** | Detecting impossible setups (Linux-only `gtk`, missing `pymol`, etc.) in 1–2 seconds before wasting time trying to install. |
| **`pywebview` + React + Tailwind** | How our desktop app UI is built: React + Tailwind makes the modern interface, and `pywebview` displays it inside a native Windows desktop window talking directly to Python. |
| **HG2.9K / FSE-2026 Dataset** | Public benchmark datasets of real broken Python snippets (2,890 in HG2.9K; 250 test gists from 4,669 in FSE-2026) used in the 2026 papers to measure how well dependency tools perform. |

---

## 4. Work Distribution (3 Team Members)

Keeping the Python brain (`depixa_core/`) completely separate from the UI (`ui/`) lets all 3 members work in parallel—including your macOS teammate (**Member 1:** Rakib · **Member 2:** Raiyan · **Member 3:** Shudipto):

| Member | Owns | Plain-English Responsibilities |
| :--- | :--- | :--- |
| **Member 1: Static Engine & Codebase Analysis** | `depixa_core/ingest` + `depixa_core/analyzer` | Git clone, AST code scanner, local/stdlib filter, codebase-wide API call-site tracker, implicit dependency rules, Python 2/3 & early unfixability checks |
| **Member 2: Manifests, Cascade Resolver & Benchmark** | `depixa_core/manifests` + `depixa_core/resolver` + `depixa_core/env` + `benchmarks/` | `requirements.txt` & `pyproject.toml` parser, `ErrorPatternKB` + `PCBench-D` breaking-API rules, `uv` resolve/venv/install/`uv pip check`, running headless tests on FSE-2026 snippets & 15 GitHub repos |
| **Member 3: Desktop UI & Packaging** | `app/` + `ui/` | React + Tailwind screens (URL input, review/approval table with `file:line` explanations, live install logs, verification summary), `pywebview` Python↔UI bridge, PyInstaller/Inno Setup Windows packaging |

---

## 5. Timeline Targets (8 Weeks With Safety Tiers)

We build in **3 working checkpoints ("Tiers")** so even if exams or other projects delay you, you **always** have a finished, demoable app:

| Weeks | Target | What Must Work | Safety Rule |
| :---: | :--- | :--- | :--- |
| **Weeks 1–2** | **Setup + Clone + Manifest + Basic AST** | Repo setup, `pywebview` hello-world, Git clone, manifest reader, basic AST + stdlib/local filter | Keep `depixa_core/` cross-platform (Win11 + Mac) |
| **Weeks 3–4** | **TIER 1 FREEZE (Safe Submission Floor)** | Curated name map + `uv` resolve/install/verify + full React UI wired end-to-end | If everything goes wrong later, Tier 1 alone still fulfills your signed proposal! |
| **Weeks 5–6** | **TIER 2 FREEZE (Research Core)** | Codebase-wide API call tracking + breaking-API constraints + implicit dependency rules + Py2/3 check + Early Unfixability Detector + "Why?" explanations in UI | Drop stretch features (like `.pyi` wheel inspection or optional LLM toggle) if short on time |
| **Week 7** | **Buffer + Benchmark Evaluation** | Catch up on any slippage + run headless benchmark on 100–250 FSE-2026 snippets & 15 real GitHub repos + collect accuracy/speed charts | Evaluate planning on 250 snippets fast; full `.venv` installs on 30–50 + 15 repos |
| **Week 8** | **TIER 3: Packaging & Defense** | Windows `.exe` / portable `.zip` build, final report, slides, 3-scenario demo (Clean Fix / Breaking API Caught / Unsolvable Caught Fast) | If Inno Setup fails, ship `PyInstaller --onedir` + launcher |
