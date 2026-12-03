# Flexible 7–8 Week Roadmap & Fallback Plan

> **Design Rule for Busy Students:** Never build a timeline where Week 8 is the first time the app works!  
> Instead, we build in **3 increasing "Submittable Tiers."** Even if exams, bugs, or other courses steal 2 weeks, you **always** have a working, demoable project ready to submit.

---

## The 3 Submittable Tiers (Your Safety Net)

| Tier | Reached By | What Works End-to-End | Grade / Demo Readiness |
| :--- | :---: | :--- | :--- |
| **Tier 1: Minimum Viable Submission (Floor)** | End of **Week 4** | Paste GitHub URL → Clone → Read `requirements.txt`/`pyproject.toml` + basic AST scan → Curated map → `uv` resolve + `.venv` install + `uv pip check` in Desktop UI | **Passable / Safe fallback** if everything else gets cut |
| **Tier 2: Research-Worthy Core (Target)** | End of **Week 6** | Tier 1 **+** 4-Level Deterministic Cascade (`ErrorPatternKB`, **Codebase-wide API call-site tracking & Breaking-API version constraints**, **Implicit dependency rules**, Python 2/3 heuristics, **Early Unfixability Detector**) **+** Clear conflict & failure explanations | **Strong 3rd-year project** matching Proposal + Supervisor's 3 research directions + 2026 SOTA |
| **Tier 3: Publication-Ready Showcase (Ideal)** | End of **Week 8** | Tier 2 **+** Quantitative Benchmark on FSE-2026 Gists (100–250) & 15 real GitHub Repos **+** Ablation charts **+** Windows Installer (`.exe`) *(+ optional stretch features if ahead)* | **Top-tier grade + direct Semester-2 paper launchpad** |

---

## 8-Week Milestone Plan (Designed for Real-Life Slippage)

### How to handle timeline slippage without panicking:
- **Weeks 1–6** each have a **core deliverable** and a **stretch item**. If a week slips because of other courses, **drop the stretch item immediately**—never delay the core integration!
- **Week 7 is a dedicated Buffer + Benchmark Week** (absorbs 1 full week of slippage from Weeks 1–6).
- **Rule of "Headless First":** Build and test every Python engine feature via CLI/`pytest` *before* wiring it to React. That way, even if UI integration lags, the engine still works and can be benchmarked.

| Week | Phase | Core Must-Finish Deliverables | Stretch (Drop if Busy) |
| :---: | :--- | :--- | :--- |
| **1** | **Foundation & Contract** | • Initialize folder layout (`depixa_core/`, `app/`, `ui/`, `tests/`, `benchmarks/`)<br>• Define clean JSON contract (`AnalysisResult`, `ResolutionPlan`, `InstallReport`)<br>• Hello-world `pywebview` + React + Tailwind window running on Windows<br>• Pull MEMRES / FSE-2026 / `PCBench-D` public datasets & KBs locally for reference | Test PyInstaller one-folder build early so packaging has zero Week-8 surprises |
| **2** | **Clone + Manifest + AST** | • GitHub URL validation & `git clone` wrapper<br>• Parse `requirements.txt` & static `pyproject.toml`<br>• AST import scanner + stdlib filter + project-local module filter | Handle multi-file packages & relative imports cleanly |
| **3** | **Knowledge Base + `uv` Core** | • Integrate 200+ import→PyPI mappings (`ErrorPatternKB` + PyPI metadata check)<br>• Integrate `uv` to check Python version, resolve dependencies, and surface conflicts<br>• CLI end-to-end test on 3 sample GitHub repos | Add PyPI placeholder/junk package filter (`<=1` release) |
| **4** | **UI Wiring & Tier-1 Freeze** | • Connect React screens: URL Input → Analysis Table → Approval Dialog → `.venv` Install Logs → `uv pip check` Summary<br>• **MILESTONE GATE (Tier 1 Complete):** Full clone→scan→approve→install→verify demo works! | UI polish, dark/light styling, exportable summary report |
| **5** | **Research Brain (API & Implicit)** | • Upgrade AST scanner to track **method/API call sites & variables** across files (aliases, attributes, kwarg names)<br>• Add **Breaking-API Version Rules** (grounded in `PCBench-D`'s `$F$` versions, e.g., `df.append()` → `pandas<2.0`, `OneHotEncoder(sparse=...)` → `scikit-learn<1.4`) + **Implicit Dependency Rules** (`read_excel` → `openpyxl`, `FastAPI UploadFile` → `python-multipart`, DB URIs)<br>• Add **Python 2 vs Python 3 detector** + `requires-python` checks | Add prototype static `.py`/`.pyi` wheel signature checker on candidate `uv` versions |
| **6** | **Fail-Fast + Tier-2 Freeze** | • Add **Early Unfixability Detector** (OS-locked packages like `gtk`/`RPi.GPIO`, non-PyPI modules, C-build risk warnings)<br>• Improve Review & Conflict UI (show *why* a version pin or implicit package was added, with file/line evidence!)<br>• **MILESTONE GATE (Tier 2 Complete):** Full research-enhanced desktop app works! | Optional Level-5 LLM toggle (`<=3B–4B` local or API) *only* for unresolved imports |
| **7** | **Buffer & Benchmark** | • **Catch-up buffer** for any slipped Tier-2 work<br>• Run **headless benchmark** on 100–250 snippets from FSE-2026 / HG2.9K + 15 real GitHub repos (target `<15s` median analysis+solve)<br>• Generate ablation table (Basic AST vs. Full Depixa Cascade) & failure root-cause breakdown | Run full 250-gist competition test set for direct paper-style comparison |
| **8** | **Packaging & Defense** | • Package Windows app (PyInstaller + Inno Setup or portable `.zip` fallback)<br>• Finalize report, architecture diagrams, benchmark charts, and 3-scenario live demo video (Success / Missing Import Fixed / Unsolvable Caught Fast) | Polish README + clean GitHub release on `EarthBoundBroccoli/Depixa` |

---

## Emergency Fallback Playbook ("If Stuck on X → Do Y")

Keep this table handy whenever something breaks right before a progress review or submission:

| If You Get Stuck On... | Fallback Action (Do This Immediately) | Why It's Safe |
| :--- | :--- | :--- |
| **`pywebview` / Inno Setup Windows `.exe` packaging fails** | Ship **PyInstaller `--onedir` folder + `.bat` launcher** (or run Vite/React + local FastAPI/Flask server auto-opened in browser). | Looks identical in live demo; avoids 10 hours of Windows DLL/WebView2 installer debugging. |
| **Complex `pyproject.toml` / Poetry / `setup.py` edge cases** | Detect and **flag as "Unsupported manifest format — falling back to AST source scan"**. | Explicitly allowed in Section 2.3 of your signed proposal! |
| **Building 200+ KB mappings & compatibility pins from scratch** | Adapt & clean the public mappings/rules from MEMRES's open repo (`chisngyen/fse-aiware-python-dependencies`) with proper citation + add your own GitHub repo cases. | Standard academic reuse (with citation), saves weeks of manual curation. |
| **C-extension packages failing to compile on Windows (`numpy` old pins, `dlib`, `scipy`)** | Do **NOT** try to bundle Visual Studio C++ Build Tools or `apt-get`. Classify as **"Requires native C/C++ build toolchain / prebuilt wheel unavailable for this Python version"** in the Unfixability Detector. | Turns an ugly crash into a **core research feature** ("early unfixability detection")! |
| **LLM (Ollama / Gemma-2) too slow, or teammates' laptops lack 10 GB VRAM** | **Drop LLM from the live app** (keep the Confidence Cascade 100% deterministic) and mark LLM Level-6 fallback as clean pluggable Future Work. | Your signed proposal *explicitly* states: *"The project will not require AI for its core functionality."* |
| **Benchmarking 250 FSE snippets takes too long** | Evaluate **dependency identification + resolution planning** on 250 snippets headless (takes seconds/minutes without installing every heavy ML wheel), and do **full `.venv` install verification** on **30–50 representative snippets + 15 real GitHub repos**. | Fast, reproducible, zero disk-space explosion, and super honest in the Methodology section. |
| **Static `.py`/`.pyi` wheel signature checking is too slow or fails on binary C-extensions** | Rely on the **Curated Breaking-API Rule Base** (top 15–20 ecosystems) + flag binary `.pyd`/`.so` modules without `.pyi` stubs as *"Signature check unavailable — using curated compatibility rules"*. | Keeps the feature rock-solid and fast while remaining scientifically honest for your report. |
| **Behind schedule by Week 6** | Freeze features at **Tier 1**, make sure **10–15 curated GitHub repos** demo flawlessly, and run a compact **50-snippet benchmark** for slides. | Guarantees a clean, crash-free defense instead of half-broken extras. |
