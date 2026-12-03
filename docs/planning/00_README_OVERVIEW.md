# Depixa — Planning Hub & Plain-English Paper Synthesis

> **Project:** Depixa — Automated Python Dependency Detection, Resolution & Environment Setup  
> **Course:** Design Project-I (SWE 4506), IUT CSE — Team 11  
> **Supervisor:** Dr. Mohayeminul Islam  
> **Repository:** https://github.com/EarthBoundBroccoli/Depixa.git  
> **Last Updated:** December 3, 2026

---

## 1. Folder Index (Read in Order)

| File | What It Covers | Who Should Read It |
| :--- | :--- | :--- |
| [SINGLE_SOURCE_OF_TRUTH.md](../../SINGLE_SOURCE_OF_TRUTH.md) | **Master locked context** for Gemini Web, teammates, and coding agents | **Start here for AI/Team sync** |
| [06_PROJECT_WALKTHROUGH_AND_GUIDE.md](./06_PROJECT_WALKTHROUGH_AND_GUIDE.md) | **Plain-English Step 1→10 guide**, glossary, work split & timeline | **Best human read!** Whole team |
| [07_PAPER_ANALYSIS_PLAIN_ENGLISH.md](./07_PAPER_ANALYSIS_PLAIN_ENGLISH.md) | **Plain-English breakdown of all 4 PDFs** (MEMRES, FSE-2026, Repo2Run, Deprecated APIs / `PCBench-D`): how they work, numbers, gaps & viva answers | Whole team (before supervisor/viva) |
| [00_README_OVERVIEW.md](./00_README_OVERVIEW.md) | Big picture, how the proposal & papers fit together, and the core idea | Whole team (5 min) |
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

## 3. How Your Proposal & 4 Research Papers Fit Together

### Proposal: `docs/reports/Team_11_DP_01_Project_Proposal-signed.pdf`
- **What it locks in:** A Windows 10/11 desktop app (`React + TypeScript + Tailwind` UI inside `pywebview`, backed by a Python 3.11+ engine using `ast`, `tomllib`, `packaging`, `git`, and `uv`).
- **Important guardrails already approved by your supervisor:**
  - Python packages only (no Node/Java/C++/OS-level servers).
  - Public GitHub repos / local Python folders; no automatic execution of arbitrary repo code.
  - **AI/LLM is NOT required** for core functionality (listed as optional future work).
  - **Human-in-the-loop approval** before installing anything.

### Paper 1: `docs/papers/MEMRES_3803437.3808242.pdf` (*FSE Companion '26*)
- **Why it matters:** Proved that blind LLM guessing (`PLLM`, 54.7% pass rate, ~120–180s) fails mostly on deterministic issues (~33% Py2 under Py3, ~30% import name mismatches, ~20% known version mismatches). Its deterministic-first **Confidence Cascade** hit **86.6%** on `HG2.9K` in **15.2s** median, with **68%** of successes needing zero LLM calls.

### Paper 2: `docs/papers/FSE_dataset_3803437.3808243.pdf` (*FSE-AIware Competition '26*)
- **Why it matters:** Gives free public datasets (`HG2.9K` + 250-gist test set from 4,669 scraped gists) and proves **detecting unsolvable cases early ("fail fast")** saves huge wasted time.

### Paper 3: `docs/papers/NeurIPS-2025-repo2run-...pdf` (*NeurIPS '25*)
- **Why it matters:** Proves simple AST tools (`pipreqs`) get only **6.0%** on 420 real GitHub repos (63.1% fail on version conflicts), while Repo2Run hits **86.0%** but takes **~29 min/repo** with Docker + paid `GPT-4o`. Depixa fills the middle gap: fast static rules + full-repo awareness on Windows.

### Paper 4: `docs/papers/depriciated_API_replacement_2609.32618v1.pdf` (*arXiv Sep '26*)
- **Why it matters:** Releases **`PCBench-D`** (830 verified deprecated-API mappings across 33 top libraries with exact runtime failure versions `$F$`)—directly powering Depixa's Breaking-API constraint rules! *(See [07_PAPER_ANALYSIS_PLAIN_ENGLISH.md](./07_PAPER_ANALYSIS_PLAIN_ENGLISH.md) for the full plain-English breakdown.)*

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
