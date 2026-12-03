# Supervisor Feedback Analysis: Elevating Depixa Beyond "Simple Name Mapping"

> **Context:** In your last meeting, Dr. Mohayeminul felt that *just* mapping short import names (`cv2` → `opencv-python`) was too simple for a strong 3rd-year project / future paper, and raised **3 deeper Software Engineering research directions**.
>
> **Good news:** All 3 ideas fit Depixa *like a glove*, directly fix a real blind spot in `pip` / `uv` / `MEMRES`, and can be scoped so they are **finishable in 7–8 weeks**.

---

## Why Your Supervisor Said That (The Research Problem in Plain English)

When you look only at `import pandas as pd` on Line 1:
- `pip`, `uv`, and basic AST tools can only see **which library** you imported.
- They **cannot** see **which version** of that library your code actually works with, or **hidden libraries** your code triggers without importing them!

So even if Depixa maps imports perfectly and `uv` installs the latest `pandas`, `scikit-learn`, or `numpy`, **the user's project can still crash immediately when run**.

Your supervisor pointed out the **exact 3 missing pieces** that turn Depixa from a "simple name-mapping utility" into a **genuine Static Program Analysis & Dependency Research Project**:

---

## The 3 Supervisor Ideas — Translated & Scoped

### Idea 1: Codebase-Wide Method / API Signature Tracking (Beyond Import Lines)
- **What Dr. Mohayeminul means:**
  - Don't stop at `import X` on Line 1. Libraries are assigned to aliases (`import pandas as pd`), passed into variables (`df = pd.read_csv(...)`, `enc = OneHotEncoder(...)`), and called across multiple files and functions (`enc.fit_transform(...)`, `Image.open(...)`).
  - Tracking **how** an imported library and its objects/variables are used across the whole codebase tells you:
    1. **What library it really is** (disambiguating `import Image` or `from utils import ...`), AND
    2. **Exact API call signatures used** — function/method names, positional argument counts, and keyword argument names (e.g., `OneHotEncoder(sparse=False)` vs `OneHotEncoder(sparse_output=False)`).
- **How we do this cleanly (without getting lost in PhD-level compiler theory):**
  - Build a lightweight **AST Symbol & Call-Site Tracker** inside Depixa:
    - Track import aliases (`import numpy as np`, `from sklearn.preprocessing import OneHotEncoder as OHE`),
    - Track simple variable assignments/origins inside functions (`enc = OHE(...)` → `enc.fit(...)`; `df = pd.read_csv(...)` → `df.append(...)`),
    - Extract a clean list of `(library, symbol_or_method, arg_count, kwarg_names)` used across the repo.
- **Connection to MEMRES:** MEMRES only had 13 tiny `(import, call_pattern)` regex/rules for single snippets. Doing **repo-wide call-site & variable tracking** across multi-file projects is a **clear step beyond MEMRES**!

---

### Idea 2: Matching Code Usage Against Library Versions (Handling Breaking API Updates)
- **What Dr. Mohayeminul means:**
  - Libraries evolve and break their own APIs! Real examples:
    - `pandas`: `df.append(...)` was removed in `2.0.0` (needs `pandas<2.0`).
    - `scikit-learn`: `OneHotEncoder(sparse=...)` was renamed to `sparse_output` and `sparse` removed in `1.4` (needs `scikit-learn<1.4`).
    - `numpy`: `np.float` / `np.int` were removed in `1.24` (needs `numpy<1.24`).
    - `pydantic`: `BaseModel.dict()` / `BaseSettings` changed in `2.0` (needs `pydantic<2.0` or `pydantic-settings`).
    - `networkx`: `from_numpy_matrix` removed in `3.0` (needs `networkx<3.0`).
  - Normal `uv` / `pip` blindly installs the **newest** version unless told otherwise—breaking the repo!
- **How Depixa solves this (Two-Layer Design = Fast + Publishable):**
  1. **Layer A — Curated Breaking-API Rule Base (Guaranteed in 7–8 weeks):**
     - A structured KB mapping `(package, API_symbol_or_kwarg)` → `version_constraint` for heavily-breaking Python libraries (grounded in **`PCBench-D`**'s 830 verified mappings across 33 top libraries such as `numpy`, `pandas`, `scikit-learn`, `scipy`, `matplotlib`, `pydantic`, `tensorflow`, `torch`, `networkx`, `pillow`, `sqlalchemy`, `fastapi`).
     - Depixa converts code-usage findings directly into **version constraints** (e.g., *"Detected `df.append()` in `train.py:42` → adding constraint `pandas<2.0`"*), feeds them to `uv`, and **explains to the user why** an older version was chosen!
  2. **Layer B — Static Wheel / `.pyi` Stub Signature Verifier (Research Differentiator!):**
     - Instead of manually writing rules for everything, when `uv` proposes a version (say `scikit-learn==1.5.2`), Depixa can download *just the wheel/stub metadata* (`.py` / `.pyi` files inside the `.whl`, **no code execution!**), parse the library's `def` / `class` signatures with `ast`, and verify whether the repo's extracted API calls + keyword arguments actually exist in that version!
     - If a mismatch is found (e.g. keyword `sparse` doesn't exist in `1.5.2`), Depixa flags the incompatibility *before* installing and can probe an earlier release!
     - **Important honesty / fallback note:** Pure-Python packages and libraries with `.pyi` type stubs work great statically; compiled C-extensions without `.pyi` stubs are cleanly flagged as *"Binary extension — signature check skipped, relying on KB."*

---

### Idea 3: Detecting Implicit Library Usage (Dependencies Without `import` Statements)
- **What Dr. Mohayeminul means:**
  - Many Python projects crash with `ImportError` / `ModuleNotFoundError` **even when every `import` statement in the code is installed**, because some libraries are loaded **implicitly** at runtime!
- **The 4 Concrete Types of Implicit Dependencies in Python (And Which Ones We Catch):**

| # | Type of Implicit Dependency | Real Python Example | How Depixa Detects It Statically |
| :-: | :--- | :--- | :--- |
| 1 | **String-Based Optional Backends / Drivers** | • `pd.read_excel(...)` silently requires `openpyxl` or `xlrd`<br>• `pd.read_parquet(...)` silently requires `pyarrow` / `fastparquet`<br>• `sqlalchemy.create_engine("postgresql://...")` silently requires `psycopg2` / `psycopg`<br>• `df.to_html()` / `pd.read_html()` requires `lxml` / `beautifulsoup4` | **Call-site + string-literal inspection:** Match specific API calls (`read_excel`, `read_parquet`, `create_engine`) and URI schemes (`postgresql://`, `mysql://`, `mongodb://`)! |
| 2 | **Framework "Implicit Extras"** | • `FastAPI` + `UploadFile` / `Form(...)` silently crashes without `python-multipart`<br>• `pydantic` + `EmailStr` silently crashes without `email-validator`<br>• `uvicorn` + websockets | **AST pattern rules:** Scan imported symbols + arguments (`UploadFile`, `EmailStr`) and suggest the required hidden extra package! |
| 3 | **Dynamic Imports & Config/Plugin Runners** | • `importlib.import_module("yaml")`<br>• `pytest` plugins in `conftest.py` / `pytest.ini`<br>• `uvicorn.run("main:app")` / `celery` / `alembic` | **String extraction + config scan:** Inspect `importlib.import_module("literal")` strings, `conftest.py`, `pyproject.toml` tool sections (`[tool.pytest]`, etc.) |
| 4 | **Subprocess / Shell / Notebook Magic** | • `subprocess.run(["ffmpeg", ...])` or `!pip install ...` | Flag as external CLI / notebook requirement for user review. |

---

## Why This Changes Everything For Your Grade & Future Paper

Look at the difference when you explain **this** to Dr. Mohayeminul next time:
- **Before:** *"Depixa reads imports and maps `cv2` to `opencv-python`."* → Sounds simple.
- **Now:** *"Depixa goes beyond import lines: it tracks API call sites and variables across the codebase to enforce **version-level API signature compatibility** (so `uv` doesn't install breaking updates like `pandas 2.x` on `df.append()` code), detects **implicit dependencies** that have no `import` line at all (like `openpyxl` for `read_excel` or `python-multipart` for `FastAPI Form/UploadFile`), and catches unsolvable environments early—all inside a human-approved Windows workflow."*

That directly addresses **all 3 points** your supervisor raised, still stays **100% compatible with your signed proposal**, and gives you a **crystal-clear novel contribution** for a Semester-2 paper!
