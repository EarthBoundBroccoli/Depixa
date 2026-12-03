# Research Paper Analysis (Plain-English Viva & Team Guide)

> **Purpose:** Understand every paper in `docs/papers/` in simple, everyday language—**what problem it solves, how it works (without heavy jargon), what it found, where its gaps are, and why we picked it for Depixa**. Read this before presenting to your supervisor or defending your project!

---

## Papers Covered in `docs/papers/` (4 Papers)
1. `MEMRES_3803437.3808242.pdf` → **MEMRES** (*FSE Companion 2026*)
2. `FSE_dataset_3803437.3808243.pdf` → **FSE-AIware Tool Competition** (*FSE Companion 2026*)
3. `NeurIPS-2025-repo2run-...pdf` → **Repo2Run** (*NeurIPS 2025*)
4. `depriciated_API_replacement_2609.32618v1.pdf` → **Evolution of Deprecated APIs in Python** (*He & Xiao, Sep 2026*)

---

## How All 4 Papers Connect to Depixa (The 30-Second Story)

| Paper | What It Focuses On | How It Works | Speed & Cost | Where Depixa Uses It |
| :--- | :--- | :--- | :--- | :--- |
| **1. MEMRES (FSE '26)** | **Single Python snippets** (no `requirements.txt`) | Fast rule-based **Confidence Cascade** first; local AI only as last resort | Fast (**7.8s–15.2s**), needs Linux Docker + 10 GB GPU for LLM | Gives Depixa its **rule-first cascade, KB, Py2/3 check, and fail-fast idea** |
| **2. FSE Competition ('26)** | **Testing snippet tools fairly** on 250 new gists | Docker benchmark comparing `PLLM`, `SMT-LLM`, and `MEMRES` | Benchmark framework | Gives Depixa **free public test datasets** + proves **fail-fast** matters |
| **3. Repo2Run (NeurIPS '25)** | **Full real GitHub repos** (multi-file + unit tests) | AI (`GPT-4o`) trial-and-error inside Linux Docker with **rollback** | Slow (**~29 min/repo**), needs Docker + paid GPT-4o API | Proves `pipreqs` fails (**6%**), gives **real repo list**, shows **pollution** problem |
| **4. Deprecated APIs (arXiv '26)** | **When library updates break old Python code** | Built **830 verified mappings across 33 top libraries** (`PCBench-D`), tracking removal vs failure versions | Empirical dataset + parameter analysis | Gives Depixa **real breaking-API version limits** (matches supervisor's idea!) |

**Depixa's sweet spot (for your viva!):**  
*MEMRES is fast and deterministic, but only handles tiny 1-file snippets. Repo2Run handles full repositories, but takes ~29 minutes per repo using paid GPT-4o and Docker while blindly running untrusted code. Meanwhile, `He & Xiao (2026)` show how library updates break function calls and parameters across versions. **Depixa combines fast static rules (MEMRES-style), full-repository awareness (manifests + breaking-API signature limits + implicit dependencies), and human approval—safely on Windows without needing Docker or cloud GPUs.***

---

## Paper 1: MEMRES (*FSE Companion 2026*)
**File:** `docs/papers/MEMRES_3803437.3808242.pdf`

### 1. What is it about & what problem does it solve?
Suppose you copy a random Python script from the internet (no `requirements.txt`), and you want to install whatever it needs so it runs. Previously, the leading AI tool (**PLLM**) fed the script to a language model and tried installing guesses in a loop. PLLM took **2–3 minutes per script** and **still failed 45.3% of the time**.

MEMRES figured out *why* PLLM failed so much: **most errors don't need AI reasoning at all—they are simple, repeatable bugs**:
- **33%** were just **Python 2 scripts** being run on Python 3,
- **30%** were **import-name mismatches** (code says `import cv2`, but PyPI calls it `opencv-python`),
- **20%** were **predictable version mismatches**.

### 2. How does it solve it (in plain English)?
Instead of asking an AI immediately, MEMRES built a **6-step "Confidence Cascade"**—try cheap, reliable rules first, and call AI *only* if everything else fails:
1. **Session Memory:** "Did I already solve another script with similar imports? Reuse that fix!"
2. **Curated Knowledge Base (`ErrorPatternKB`) + Usage Hints:** A dictionary of 200+ `import → package` fixes, plus checking *how* imports are used (e.g., `Image.open()` means `Pillow`), plus filtering out fake 1-release PyPI packages.
3. **Python 2 vs Python 3 Detector:** Looks for clues like bare `print x` or `raw_input` (Python 2) vs `f"..."` strings (Python 3).
4. **Compatibility Tables & Co-occurrence Rules:** Known-good version combos (e.g., `numpy` + `tensorflow` for Python 2.7 or 3.10) mined from docs and 50,000 old `requirements.txt` files.
5. **Docker Build Loop + System Libraries:** Tests the install in Linux Docker, injects missing Linux OS libraries via `apt-get` (like `libgl1-mesa-glx` for OpenCV), and has an **Unfixability Estimator** to give up quickly on impossible hardware/OS libraries (like Raspberry Pi GPIO or Maya).
6. **LLM Last Resort:** Calls a local AI (`Gemma-2 9B`) *only* when steps 1–5 fail.

### 3. Main Findings & Numbers (Good for Slides)
- On the `HG2.9K` dataset (2,890 Python snippets):
  - **PLLM (AI-first):** **54.7%** success, ~120–180s median time, **0%** solved without AI.
  - **MEMRES (Rules-first):** **86.6%** success, **15.2s** median time, and **68% of all passing cases needed ZERO AI calls!**
- Remaining failures in MEMRES were mostly C/C++ build failures (~50%), deleted/obscure packages (~33%), and compilation timeouts (~15%).

### 4. Gaps (What MEMRES Cannot Do)
- **Single files only:** Only works on 1-file Gists—cannot handle multi-file GitHub repositories or merge existing `requirements.txt` / `pyproject.toml`.
- **Linux + Docker + 10 GB GPU required:** Not built for a regular student's Windows laptop.
- **No breaking-API version tracking or implicit dependencies:** Doesn't track `df.append()` across files to prevent `pandas 2.0` crashes, and doesn't catch hidden packages like `openpyxl` for `pd.read_excel`.
- **No user review UI:** Fully automated blind execution.

### 5. Why we picked it for Depixa
MEMRES gives us the **blueprint for Depixa's brain**: put fast, deterministic rules *first* (Knowledge Base + code usage hints + Python 2/3 checks + fail-fast unfixability detection), and prove we don't need a heavy 9B GPU model for core dependency resolution.

---

## Paper 2: FSE-AIware Tool Competition 2026 (*FSE Companion 2026*)
**File:** `docs/papers/FSE_dataset_3803437.3808243.pdf`

### 1. What is it about & what problem does it solve?
Research groups were testing their tools on different or older datasets (`HG2.9K` from 2018), making it hard to tell which method really worked best on modern Python code. This paper set up an official 2026 competition on identical hardware (Ubuntu + Docker + 10 GB VRAM limit + `Gemma 2`).

### 2. How does it work (in plain English)?
- Built a scraper called **`Gist Peeler`** to collect **4,669 brand-new single-file Python gists** (2018–2026, >5 stars, no duplicates from `HG2.9K`), and randomly picked **250 gists** as the official test exam.
- Tested **3 tools** on the exact same 250 snippets:
  1. **PLLM** *(Baseline)*: AI-heavy loop.
  2. **SMT-LLM** *(Competitor)*: Parses code with AST, checks Python version using `vermin`, queries PyPI, uses an LLM *only* for missing guesses, and feeds everything into a formal math constraint solver (**Z3 SMT solver**).
  3. **MEMRES** *(Winner)*: Rules-first Confidence Cascade.

### 3. Main Findings & Numbers
- **Success Rate (250 gists):** `MEMRES` **90.40%** (226) > `SMT-LLM` **85.60%** (214) > `PLLM` **56.80%** (142).
- **Speed (Median time):** `MEMRES` **7.76s** vs `SMT-LLM` **35.25s** (with extreme spikes up to **1,854s**!) vs `PLLM` **204.03s**.
- **Big Research Takeaway (Section 4):** 7 snippets failed for *all* tools (missing packages like `pymol`/`telethon`, Windows-only imports, impossible conflicts). On those impossible snippets, PLLM and SMT-LLM wasted **60s–886s** retrying before failing, whereas MEMRES spotted them in **1.5s–17s**. The authors conclude: **detecting unsolvable cases early ("fail fast") is critical!**

### 4. Gaps
- Still tests **single-file Gists** in Linux Docker—no manifests, no multi-file repo structure, no Windows support, no human approval.

### 5. Why we picked it for Depixa
- Gives us **free, published 2026 benchmark datasets** (`HG2.9K` + the 250-gist set) so Depixa's evaluation has real scientific numbers.
- Directly backs up Depixa's **Early Unfixability ("Fail-Fast") Detector** as a high-value research feature.

---

## Paper 3: Repo2Run (*NeurIPS 2025*)
**File:** `docs/papers/NeurIPS-2025-repo2run-automated-building-executable-environment-for-code-repository-at-scale-Paper-Conference.pdf`

### 1. What is it about & what problem does it solve?
While MEMRES only handled 1-file snippets, **Repo2Run** (by HIT & ByteDance) tackles **entire real GitHub Python repositories**—setting up an environment so `pytest` can actually run! They show that even experienced developers spend **~21 minutes manually** setting up an unfamiliar repo, and simple static tools fail terribly.

### 2. How does it solve it (in plain English)?
Repo2Run puts a **GPT-4o AI agent** inside a **Docker container** and lets it act like a human debugging a setup:
- **Inside Docker ("Internal Environment"):** The AI explores folders (`ls`, `find`), reads `requirements.txt`, tries installing packages, sets `PYTHONPATH` if local imports fail, changes the Python version if needed (e.g., switching `3.10 → 3.11` when `StrEnum` fails), edits syntax errors if needed, and runs `pytest` to check if everything works.
- **Outside Docker ("External Environment"):** Before *every* command, Repo2Run saves a snapshot (`docker commit`). **Why?** Because failed `pip install` commands **leave garbage ("pollution") behind**! For example, failing to install `cupy` still leaves `fastrlock` and `numpy` installed, breaking future tries (Table 6 documents 30 polluting packages!). If a command fails, Repo2Run **rolls back** to the clean snapshot.
- **Record Phase:** Once `pytest` runs cleanly, Repo2Run replays only the *successful* commands into a clean `Dockerfile` with exact `pipdeptree` versions pinned.

### 3. Main Findings & Numbers (Huge Ammunition for Your Presentation!)
- Built a benchmark of **420 real 2024 GitHub Python repositories** (plus 59 massive popular repos like `ComfyUI`, `pandas`, `fastapi`, `yt-dlp`).
- **Look at how badly `pipreqs` (simple import-scanning) failed on real repos:**
  - **`pipreqs`:** Only **6.0%** (25 / 420) built working environments! (63.1% failed due to version conflicts; 7.1% crashed on syntax/encoding errors.)
  - **GPT-4o reading `README`:** **22.1%** (93 / 420)
  - **`SWE-agent`:** **9.0%** (38 / 420)
  - **`Repo2Run`:** **86.0%** (361 / 420) — and **30 / 59** on giant industry repos!
- **Cost & Speed:** Average **29.03 minutes per repository** using `GPT-4o` + Docker snapshots + running tests.

### 4. Gaps (Why Depixa Still Needs to Exist!)
1. **Slow & Expensive:** **~29 minutes per repo** + requires **Docker** + requires **paid `GPT-4o` API** calls. Not practical for a student wanting quick local setup on Windows.
2. **Executes Untrusted Code & Edits Source Files:** Repo2Run runs bash commands, runs `pytest`, and even patches repo files—impossible/unsafe without a heavy Docker sandbox.
3. **Reactive Trial-and-Error, Not Proactive Analysis:** Repo2Run doesn't prevent breaking API updates (`df.append()` vs `pandas 2.0`) or hidden implicit plugins (`read_excel` → `openpyxl`) *before* installing—it installs first, watches tests crash, rolls back, and asks GPT-4o to guess.
4. **Outputs a Linux `Dockerfile`, Not a User-Friendly Windows Setup:** No interactive review table explaining *why* each package/version was picked.

### 5. Why we picked it for Depixa
1. **Kills the *"Why not just use `pipreqs`?"* question forever:** Repo2Run proves `pipreqs` only gets **6.0%** on real GitHub repos!
2. **Gives Depixa a curated list of real GitHub repos** (Appendix H & Table 13 list exact repo names and commits) to test Depixa on.
3. **Validates "No Environment Pollution":** Repo2Run solved pollution via heavy Docker rollbacks; **Depixa solves it upfront** by resolving everything cleanly with `uv` + static breaking-API/implicit checks + human approval *before* touching a fresh `.venv`!

---

## Paper 4: Evolution of Deprecated APIs and Their Replacements in Python Libraries (*Sep 2026*)
**File:** `docs/papers/depriciated_API_replacement_2609.32618v1.pdf` (He & Xiao, `arXiv:2609.32618`)

### 1. What is it about & what problem does it solve?
Python libraries constantly mark old functions, classes, and methods as **deprecated** (outdated) and later delete or change them. When a repo uses an old API, installing the newest library version breaks the code—and even trying to replace the old API automatically is tricky because the replacement often has **different parameters** (arguments) or lives in a different module.

### 2. How does it study the problem (in plain English)?
The authors manually read changelogs, checked source code, and **actually ran version-by-version tests** on **33 popular Python libraries** (`pandas`, `matplotlib`, `polars`, `django`, `torch`, `jax`, `sympy`, `tensorflow`, `scipy`, `numpy`, `sklearn`, `pydantic`, `fastapi`, `pillow`, etc.) to build **`PCBench-D`**: a public dataset of **830 verified `(old deprecated API → replacement API)` pairs**.

For each of the 830 cases, they tracked **three milestone versions**:
1. **Deprecation Announcement ($D$):** When the library first warned "stop using this."
2. **Source-Definition Removal ($S$):** When the library actually deleted `def old_func` from that file.
3. **Original-Invocation Failure ($F$):** The exact version where old user code **actually crashes** when calling it!

### 3. Main Findings (Super Useful for Your Supervisor!)
- **Where replacements live (Locality):** Method replacements stay in the same module **79.9%** of the time (75.8% even inside the same class), functions **55.6%**, and classes only **39.1%**.
- **Parameter/Signature changes:** Function-level changes break parameters the most (**41.0%** change parameters—adding required positional args **46.0%**, deleting args **22.3%**, renaming args **15.1%**).
- **The Sneaky Finding (`S ≠ F`):** Removing `def old_func` from source code does **not** always mean the same version where user code breaks! In **25.2%** of cases they happen in different versions:
  - **77.4%** delete the source definition *first*, yet old calls keep working for a while via aliases/re-exports/`__getattr__` (like SciPy 1.8.0).
  - **22.6%** break user calls *first* even though the internal definition is still sitting in the source file (e.g., JAX 0.6.0 disabled the public alias, or changed parameters)!

### 4. Gaps (Why It's a Study, Not an End-User Tool)
- This paper is an **empirical study + dataset** (`PCBench-D` + reference to parameter-repair tools like `PCART`/`PCREQ`), **not** a repository installer or desktop dependency resolver. It doesn't detect missing libraries, implicit dependencies, or run `uv` to set up `.venv`s.

### 5. Can We Use Their Idea & Dataset in Depixa? **YES—100%!**
1. **Free Verified Breaking-API Rules (`PCBench-D`):** Their public repo (`https://github.com/PCART-tools/PCBench-D`) already has **830 verified mappings across 33 libraries WITH the exact version `$F$` where calls fail**! Instead of guessing breaking versions by hand, Depixa can convert high-value entries from `PCBench-D` directly into **Breaking-API constraints** (`if code calls X → pin library < F`, and even show the recommended replacement API in the UI!).
2. **Explains why static `.py`/`.pyi` checking alone has limits (great viva point!):** Because **22.6%** of mismatched cases break via aliases/runtime contracts before the internal `def` is deleted (`invocation-first`), combining **curated `$F$` rules (`PCBench-D`)** with **AST call-site/parameter tracking** is smarter than naive source inspection alone!

---

## Optional Future Reading (If You Want 1 More Paper Later)
- **DependEval (ACL 2025 Findings):** Evaluates how LLMs struggle with multi-file repository dependency understanding.
