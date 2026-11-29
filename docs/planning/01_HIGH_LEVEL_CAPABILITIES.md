# High-Level Capabilities & Dependency Problems (Plain-English Map)

You mentioned remembering **library resolution** (easy) and **version mismatch** (moderate), and wanting the full list of everything else involved — without drowning in code details. Here is the complete map of **every problem in Python dependency resolution**, ranked from easiest to hardest, showing what we **should** build now vs. **defer** to next semester.

---

## The Big Picture: 9 Building Blocks of Python Dependency Resolution

| # | Capability (Plain English) | Difficulty | Source | Build Now (Sem 1)? |
| :-: | :--- | :---: | :--- | :---: |
| 1 | **Repo Cloning & Manifest Reading** (`requirements.txt`, `pyproject.toml`) | Easy | Proposal | **YES (Core)** |
| 2 | **Missing Library Discovery** (Scanning `.py` imports vs. manifest) | Easy–Mod | Proposal + MEMRES | **YES (Core)** |
| 3 | **Import-to-Package Name Mapping** (`cv2` → `opencv-python`, etc.) | Easy–Mod | Proposal + MEMRES | **YES (Core)** |
| 4 | **Semantic Usage & Placeholder Safety** (Disambiguating & avoiding fake PyPI names) | Moderate | MEMRES | **YES (High Value)** |
| 5 | **Python Version Detection** (Python 2 vs Python 3 & `requires-python`) | Moderate | Proposal + MEMRES | **YES (Core)** |
| 6 | **Version Conflict Resolution & Compatibility Cascade** (`uv` + known-good pins) | Moderate | Proposal + MEMRES | **YES (Core)** |
| 7 | **Early "Unsolvable" Detection (Fail-Fast)** (Flagging impossible/OS-locked pkgs fast) | Moderate | MEMRES + Comp. Paper | **YES (Research Star!)** |
| 8 | **Isolated Install & Verification** (`.venv`, install logs, `uv pip check`) | Easy–Mod | Proposal | **YES (Core)** |
| 9 | **Optional LLM Last-Resort + Docker/C-Extension Auto-Fix** | Hard | MEMRES | **L6 Optional / Docker Deferred to Sem 2** |

---

## Detailed Plain-English Breakdown

### 1. Repo Cloning & Manifest Reading *(Easy)*
- **The problem:** A user wants to set up a GitHub project locally without manually hunting through folders and files.
- **What Depixa does:** Checks the GitHub URL, clones the repo cleanly into a chosen folder, finds `requirements.txt` and `pyproject.toml`, and reads what packages/versions the author *claimed* the project needs.
- **Edge cases to flag (not silently guess):** Repos with *no* manifest at all, or unsupported formats (`setup.py` with dynamic Python code, Poetry/Pipenv locks) → show a clear warning and move on to code scanning.

### 2. Missing / Undeclared Library Discovery *(Easy–Moderate)*
- **The problem:** Authors often forget to list packages they used in code (e.g., `requirements.txt` lists `requests`, but `app.py` also imports `bs4` and `yaml`).
- **What Depixa does:** Reads every `.py` file safely **without running the code** (using Python's built-in `ast` parser) and lists every `import ...` statement.
- **The tricky part (filtering noise):** Not every `import` is an installable library! Depixa must filter out:
  - **Python standard library** modules (`os`, `sys`, `json`, `pathlib`, etc. — built into Python),
  - **Project-local modules** (e.g., `from utils import helper` when `utils.py` or `utils/` exists inside the same repo),
  - **Dynamic imports** (`importlib.import_module(var)` — flagged for the user to check manually).

### 3. Import-to-PyPI Package Name Mapping *(Easy–Moderate)*
- **The problem:** In Python, the name you `import` in code is often **different** from the package name you `pip install`!
  - `import cv2` → `opencv-python`
  - `from PIL import Image` → `Pillow`
  - `import sklearn` → `scikit-learn`
  - `import yaml` → `PyYAML`
  - `import bs4` → `beautifulsoup4`
- **What MEMRES taught us:** ~30% of all LLM failures in earlier research came from these exact name mismatches!
- **What Depixa does:** Uses a **curated Knowledge Base (200+ verified mappings)** + PyPI metadata lookup. If an import matches with high confidence, suggest it; if ambiguous (multiple packages share one import name), ask the user to pick instead of guessing.

### 4. Semantic Usage Hints & Typosquat/Placeholder Filtering *(Moderate)*
- **The problem:** Sometimes `import Image` or `import utils` could mean two different packages, OR someone made a placeholder package on PyPI with 1 empty release.
- **What MEMRES does (and we can easily adapt):**
  - **Usage-based hints:** Look at *how* the import is called (e.g., `Image.open(...)` → definitely `Pillow`; `cv2.imread(...)` → `opencv-python`).
  - **Ecosystem detection:** If a repo imports `torch` + `transformers` + `datasets`, it's an ML/NLP project — helps pick compatible versions.
  - **Placeholder / junk filter:** Flag PyPI packages with `<= 1` release or suspicious/deprecated status before recommending them.

### 5. Python Interpreter & Python 2/3 Detection *(Moderate)*
- **The problem:** Old GitHub repos or gists may actually be written in **Python 2** (which crashes immediately on Python 3 with `SyntaxError`), OR require a specific Python version (e.g., `>=3.9,<3.12`) that isn't installed on the user's PC.
- **What MEMRES taught us:** **33% of all baseline failures** (and 91% of SyntaxErrors) were simply Python 2 code run on Python 3!
- **What Depixa does:**
  - Checks `requires-python` in `pyproject.toml`,
  - Scans `.py` files for **Python 2 clues** (`print "hello"`, `raw_input()`, `urllib2`, `ConfigParser`) vs **Python 3 clues** (`f"..."` strings, `async def`, type hints),
  - Checks which Python versions exist on the user's Windows PC (and lets `uv` install a compatible Python *only* after explicit user approval, or warns cleanly if it's legacy Python 2.7).

### 6. Version Conflict Resolution & Compatibility Cascade *(Moderate)*
- **The problem:** Package A needs `numpy<2.0`, Package B needs `numpy>=2.0`, OR an older repo didn't pin versions so installing today's latest version breaks APIs.
- **What Depixa does (combining Proposal + MEMRES Confidence Cascade):**
  - **Level 1 — Manifest + Known-Good Pins:** Check explicit constraints in `requirements.txt`/`pyproject.toml` + curated compatibility table (e.g., compatible `tensorflow`/`numpy`/`keras` sets for the detected Python version) + ecosystem templates.
  - **Level 2 — Co-occurrence / Heuristic Rules:** Apply package-specific rules (e.g., legacy pins or well-known breaking transitions like `pydantic v1 vs v2`, `numpy <2`).
  - **Level 3 — `uv` Solver:** Pass the combined package + Python constraints to `uv` (an ultra-fast modern Rust-based Python resolver) to compute an exact compatible lock/install plan, including transitive (indirect) dependencies.
  - **Conflict Reporting:** If `uv` says no compatible combination exists, display *which* two packages clashed and why.

### 7. Early "Unsolvable" Detection — Fail Fast *(Moderate — High Research Value!)*
- **The problem:** Some projects **cannot** be auto-installed on a normal Windows laptop, no matter how smart the tool is:
  - Hardware/OS-only libraries (`RPi.GPIO`, `pywin32` vs `fcntl`, `gtk`, `maya.cmds`, `bpy`),
  - Deleted/private/non-PyPI packages (e.g., `pymol` in the FSE-2026 competition table),
  - Packages requiring heavy C/C++ build compilers missing on Windows (e.g., ancient `tensorflow==1.15` or C-extensions without prebuilt Windows wheels).
- **Why this is huge for your project & paper:** The FSE-2026 Competition paper explicitly concludes that **detecting unsolvable cases early** (in 1–5 seconds instead of wasting minutes retrying) is one of the biggest wins in the field! And in a desktop tool, telling a student *"This repo requires Linux/GTK or C++ build tools — cannot auto-install"* is way better than hanging for 5 minutes and crashing.

### 8. Human Approval, Isolated `.venv` Setup & Verification *(Easy–Moderate)*
- **The problem:** Installing packages blindly onto the system Python breaks other projects on the developer's PC.
- **What Depixa does:**
  1. Shows a clear **Review & Approval Table** (Declared vs. Discovered vs. Uncertain packages, target Python version, warnings). Nothing installs until the user clicks **Approve**.
  2. Creates a dedicated `.venv` inside the project folder using `uv venv`.
  3. Installs approved packages with live progress & logs.
  4. Runs **`uv pip check`** (and optionally a safe import-check / summary report — *without* running untrusted repo scripts!) to verify consistency.

### 9. What We Should *Wait* On (Too Hard / Out-of-Scope for This Semester)
- **Automated `apt-get` / Docker System Dependency Injection:** MEMRES ran on Linux Docker and injected OS libraries (`libgl1-mesa-glx`, etc.) via `apt-get` in **53.9%** of snippets. That assumes Linux + Docker containers. Your proposal explicitly targets **Windows desktop without Docker** and **Python packages only**. Keep OS/system deps as **clear warnings** now, and consider Docker/system-dep automation in **Semester 2 (research paper phase)**!
- **Self-Evolving Memory + Mandatory Local 9B LLM:** Running Gemma-2 9B via Ollama requires a ~10 GB VRAM GPU on the user's machine. Many student laptops don't have that! Making the LLM **optional / pluggable (Level 4/6 fallback)** gives you the best of both worlds.
