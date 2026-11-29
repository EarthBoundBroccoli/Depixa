# Depixa — Planning Hub & Plain-English Paper Synthesis

> **Project:** Depixa — Automated Python Dependency Detection, Resolution & Environment Setup  
> **Course:** Design Project-I (SWE 4506), IUT CSE — Team 11  
> **Supervisor:** Dr. Mohayeminul Islam  
> **Repository:** https://github.com/EarthBoundBroccoli/Depixa.git  
> **Planning Date:** November 29, 2026

---

## 1. Folder Index (Read in Order)

| File | What It Covers | Who Should Read It |
| :--- | :--- | :--- |
| [00_README_OVERVIEW.md](./00_README_OVERVIEW.md) | Big picture, how the 3 PDFs fit together, and the core idea | Whole team (5 min) |
| [01_HIGH_LEVEL_CAPABILITIES.md](./01_HIGH_LEVEL_CAPABILITIES.md) | Plain-English list of *every* dependency problem & feature, ranked by difficulty | Whole team (10 min) |
| [02_PATHS_AND_RECOMMENDATION.md](./02_PATHS_AND_RECOMMENDATION.md) | 3 concrete paths (Safe vs. Recommended vs. Heavy), team role split, and Semester-2 paper angle | Whole team + Supervisor |
| [03_ROADMAP_AND_FALLBACKS.md](./03_ROADMAP_AND_FALLBACKS.md) | Flexible 7–8 week milestone plan + built-in slippage buffers + emergency cut-lines | Whole team (weekly check-in) |
| [04_OPEN_QUESTIONS_FOR_TEAM.md](./04_OPEN_QUESTIONS_FOR_TEAM.md) | Short decision checklist to finalize before writing code | Team meeting / Supervisor meeting |
| [05_SUPERVISOR_FEEDBACK_AND_RESEARCH_UPGRADE.md](./05_SUPERVISOR_FEEDBACK_AND_RESEARCH_UPGRADE.md) | How Dr. Mohayeminul's 3 ideas (API signature tracking, breaking-update matching, implicit usage) elevate Depixa | **Read early!** Whole team + Supervisor |

---

## 2. What Are We Building (In One Paragraph)?

**Depixa** is a local **Windows desktop application** where a developer pastes a public Python **GitHub repository URL** (and picks a folder), and Depixa automatically:
1. **Clones** the repo and reads its dependency files (`requirements.txt`, `pyproject.toml`),
2. **Scans the Python source code** to catch **missing/undeclared imports** (libraries used in code but forgotten in `requirements.txt`),
3. **Maps tricky import names** to real installable PyPI package names (e.g., `import cv2` → `opencv-python`, `from PIL import Image` → `Pillow`),
4. **Checks Python & version compatibility** using deterministic rules + `uv` (detecting conflicts *and* unsolvable cases early),
5. **Asks the user to review and approve** the plan, then **creates an isolated virtual environment** and verifies the install cleanly.

---

## 3. How Your 3 PDFs Fit Together (Plain-English Summary)

### Document 1: Your Signed Project Proposal (`Team_11_DP_01_Project_Proposal-signed.pdf`)
- **What it locks in:** A Windows desktop app (`React + TypeScript + Tailwind` UI inside `pywebview`, backed by a `Python` engine using `ast`, `tomllib`, `packaging`, `git`, and `uv`).
- **Important guardrails already approved by your supervisor:**
  - Python packages only (no Node/Java/C++/OS-level servers).
  - Public GitHub repos only; no automatic execution of arbitrary repo code.
  - **AI/LLM is NOT required** for core functionality (listed as optional future work).
  - **Human-in-the-loop approval** before installing anything.

### Document 2: Primary Research Paper (`MEMRES_3803437.3808242.pdf`, FSE '26)
- **Why this paper is a goldmine for you:** Before MEMRES, tools like **PLLM** threw an LLM at every broken Python file. PLLM took **2–3 minutes per snippet** and **still failed 45% of the time** (only 54.7% pass rate).
- **MEMRES's big discovery:** Most dependency failures are **NOT** "AI reasoning" problems — they are **predictable, rule-based problems**:
  - **~33%** were just **Python 2 code** being run on Python 3 (`SyntaxError`),
  - **~30%** were **known name mismatches** (`cv2` vs `opencv-python`, `PIL` vs `Pillow`),
  - **~20%** were **known version mismatches** fixable with lookup tables.
- **MEMRES's solution:** A **Confidence Cascade** — run fast, deterministic rules first (Knowledge Base → Semantic code usage check → Python version check → Compatibility maps/heuristics) and **only call an LLM as the absolute last resort**. Result: **68% of all successes needed ZERO LLM calls**, median time dropped from ~150s to **15.2s**, and success jumped from **54.7% → 86.6%** on HG2.9K.
- **Bonus:** MEMRES's code & knowledge base are publicly linked in the paper (`https://github.com/chisngyen/fse-aiware-python-dependencies.git`).

### Document 3: Competition Overview Paper (`3803437.3808243.pdf`, FSE-AIware Competition '26)
- **Why this paper matters for your grade & future paper:**
  - It validates MEMRES independently on a fresh 250-snippet benchmark (from **4,669 newly scraped GitHub Gists**, 2018–2026): **MEMRES hit 90.40%** in **7.76s median**, beating SMT-LLM (85.60%, 35.25s) and PLLM (56.80%, 204.03s).
  - It gives you **free public datasets & baselines** (`HG2.9K`, the 250-gist competition set, `gist-peeler`, and baseline scripts at `https://github.com/checkdgt/fse-aiware-python-dependencies`).
  - **Crucial research takeaway (Section 4):** The authors explicitly highlight that **quickly identifying unsolvable cases ("fail fast")** is one of the most important open research challenges — stopping wasted retries when packages don't exist (`pymol`, `telethon`), are OS-locked, or have impossible conflicts.

---

## 4. The "Sweet Spot" Insight (Research-Worthy *and* Finishable)

Notice the **exact gap** between the 2026 papers and your proposal:

| Dimension | MEMRES / FSE-2026 Competition | Depixa (Your Project) |
| :--- | :--- | :--- |
| **Input** | Single-file code snippets (Gists), **no** `requirements.txt` | **Full multi-file GitHub repositories** (with partial/outdated manifests + source code) |
| **Environment** | Linux + Docker + 10 GB VRAM GPU | **Everyday Windows desktop app** (no Docker or GPU required!) |
| **User Control** | Fully automated blind installs | **Transparent, human-in-the-loop review & approval** |
| **Core Engine** | 6-level Confidence Cascade + KB + Unfixability check | **Reuses & adapts MEMRES's deterministic cascade** (plus optional LLM fallback later) |

**Why Dr. Mohayeminul will love this:**
1. You stay **100% faithful** to your signed proposal.
2. You incorporate **2026 FSE state-of-the-art ideas** (Confidence Cascade, ErrorPatternKB, Semantic Import Analysis, Python 2/3 detection, Fail-Fast Unfixability Detection).
3. You **benchmark** Depixa quantitatively using the **public FSE-2026 dataset** + real GitHub repos — giving you real graphs/tables for your 3rd-year defense *and* a direct launchpad for a **publishable paper next semester**!
