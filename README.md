<div align="center">

# 🔍 Depixa

**Automated Python Dependency Detection, Compatibility Resolution & Environment Setup Desktop App**

*Bridging static program analysis, breaking-API version matching, and `uv`-powered virtual environments for Windows developers.*

[![Course](https://img.shields.io/badge/IUT%20CSE-SWE%204506%20Design%20Project--I-0F4C81?style=for-the-badge&logo=academia&logoColor=white)](./docs/reports/Team_11_DP_01_Project_Proposal-signed.pdf)
[![Status](https://img.shields.io/badge/Status-Planning%20Locked%20(Path%20B)-2EA44F?style=for-the-badge)](#roadmap)
[![Platform](https://img.shields.io/badge/Target%20OS-Windows%2010%20%2F%2011-0078D6?style=for-the-badge&logo=windows11&logoColor=white)](#stack)

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/Resolver-uv%20(Astral)-DE5FE9?style=flat-square&logo=astral&logoColor=white)](https://docs.astral.sh/uv/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![TailwindCSS](https://img.shields.io/badge/Styling-Tailwind%20CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![pywebview](https://img.shields.io/badge/Desktop%20Bridge-pywebview-4B8BBE?style=flat-square)](#stack)

---

[📄 Single Source of Truth](./SINGLE_SOURCE_OF_TRUTH.md) •
[🧭 Plain-English Step-by-Step Guide](./docs/planning/06_PROJECT_WALKTHROUGH_AND_GUIDE.md) •
[📚 2025–2026 Paper Analysis](./docs/planning/07_PAPER_ANALYSIS_PLAIN_ENGLISH.md) •
[🗺️ 8-Week Roadmap & Fallbacks](./docs/planning/03_ROADMAP_AND_FALLBACKS.md)

</div>

---

## 🎯 Why Depixa?

Cloning a Python repository from GitHub rarely works on the first try:
- `requirements.txt` or `pyproject.toml` is often **missing, incomplete, or outdated**.
- Code import names frequently **do not match** installable PyPI packages (`cv2` → `opencv-python`, `PIL` → `Pillow`).
- **Breaking library updates** (`df.append()` in `pandas < 2.0`, `OneHotEncoder(sparse=...)` in `scikit-learn < 1.4`) crash at runtime even when `uv`/`pip` resolves declared packages cleanly.
- **Implicit runtime dependencies** (`pd.read_excel` → `openpyxl`, `FastAPI UploadFile` → `python-multipart`) fail without any explicit `import` line.

Recent 2025–2026 research underscores this gap:
- **`pipreqs`** fails on **94% of real GitHub repositories** (only **6.0%** executable setup rate in *Repo2Run*, NeurIPS '25), largely due to version conflicts (**63.1%**).
- **`MEMRES`** (*FSE '26*) demonstrated that a **deterministic-first Confidence Cascade** solves **68%** of snippet cases with zero LLM calls at **~8–15s** median latency, beating blind LLM loops (`PLLM`, 54.7%).
- **`He & Xiao`** (*Sep '26*) documented **830 deprecated-API transitions (`PCBench-D`)** where code usage—not just `import` lines—dictates which package versions actually work.

**Depixa** brings these insights together in a safe, deterministic, offline-capable **Windows desktop application** with **human-in-the-loop approval**—requiring no Docker containers, no cloud API keys, and no 10 GB VRAM GPU.

---

## ✨ Key Capabilities

| Pillar | What Depixa Does |
| :--- | :--- |
| 🔍 **Multi-File AST & Call-Site Tracking** | Safely inspects `.py` files with `ast` (zero execution), filters stdlib & project-local modules, and tracks aliases, variables, and method/kwarg call sites across files. |
| 🧩 **Manifest & Code Reconciliation** | Merges declared constraints (`requirements.txt`, static `pyproject.toml`) with discovered missing imports and flags unsupported formats cleanly. |
| 🕵️ **Implicit Dependency Detection** | Surfaces hidden runtime dependencies without `import` statements (e.g., `read_excel` → `openpyxl`, `FastAPI Form/UploadFile` → `python-multipart`, DB URIs → `psycopg2-binary`). |
| 📦 **Curated Package Mapping (`ErrorPatternKB`)** | Maps ambiguous/short import names via a 200+ rule Knowledge Base, usage disambiguation, and PyPI metadata / placeholder filtering. |
| ⏳ **Breaking-API & Python 2/3 Cascade** | Infers Python 2 vs. 3 syntax signals and enforces version bounds from code usage (grounded in `PCBench-D` failure versions `$F$`) before resolution. |
| ⚡ **Early Unfixability Detection (Fail-Fast)** | Flags OS-locked (`gtk`, `RPi.GPIO`), unavailable/non-PyPI (`pymol`), or native C-build risks in seconds before wasting time installing. |
| ⚙️ **`uv` Resolution & Isolated `.venv` Setup** | Resolves compatible versions via `uv`, presents `file:line` rationale for **explicit user approval**, builds an isolated `.venv`, and verifies with `uv pip check`. |

---

## 🔄 End-to-End 10-Stage Pipeline

```mermaid
flowchart LR
    A["1. GitHub URL / Folder"] --> B["2. Manifest Parser\n(requirements / pyproject)"]
    B --> C["3. AST & API Tracker\n(aliases, calls, kwargs)"]
    C --> D["4. Implicit Detector\n(backends & extras)"]
    D --> E["5. Package Mapper\n(ErrorPatternKB + PyPI)"]
    E --> F["6. Compat Cascade\n(Py2/3 + Breaking APIs)"]
    F --> G["7. Fail-Fast Check\n(OS / C-build / non-PyPI)"]
    G --> H["8. uv Resolver"]
    H --> I["9. Human Review UI\n(Approve / Resolve Ambiguities)"]
    I --> J["10. uv venv + Install\n+ uv pip check"]
```

---

<a id="stack"></a>
## 🛠️ Tech Stack & Architecture

- **Core Engine (`depixa_core/`):** Cross-platform **Python 3.11+** (`ast`, `tomllib`, `packaging`, `git` CLI, `uv` CLI, `pytest`) — pure Python with zero UI/OS-specific coupling so teammates can develop & test on both **Windows 11** and **macOS**.
- **Desktop Interface (`app/` + `ui/`):** **React + TypeScript + Vite + Tailwind CSS** rendered inside a native **Windows 10/11** window via **`pywebview`** (clean JSON bridge, zero cloud/MERN backend).
- **Windows Distribution:** **PyInstaller** + **Inno Setup**.

```text
Depixa/
├── SINGLE_SOURCE_OF_TRUTH.md   # 🔒 Master spec for teammates & AI coding agents
├── README.md                   # 👋 Project overview (this file)
├── docs/
│   ├── papers/                 # 📚 Reference papers (MEMRES, FSE-2026, Repo2Run, Deprecated APIs)
│   ├── planning/               # 🗂️ Walkthroughs, paths, roadmap, paper notes & checklists
│   └── reports/                # 📝 Signed SWE 4506 Project Proposal
├── depixa_core/                # 🐍 Cross-platform Python engine (ingest, analyzer, manifests, resolver, env)
├── app/                        # 🪟 pywebview desktop entrypoint & JSON bridge
├── ui/                         # ⚛️ React + TypeScript + Tailwind CSS frontend
├── tests/                      # ✅ pytest unit & integration suite
└── benchmarks/                 # 📊 FSE-2026 snippet & GitHub repo evaluation scripts
```

*(Note: The folder layout above is scaffolded with ownership `README.md` guides; implementation modules will be filled starting Week 1.)*

---

<a id="roadmap"></a>
## 📅 Project Roadmap & Tiers

| Milestone Gate | Target | Deliverable |
| :--- | :---: | :--- |
| 🟢 **Tier 1 — Core Floor** | **Week 4** | End-to-end `clone → manifest + AST → KB map → uv resolve/install/verify` in desktop UI (fulfills signed proposal) |
| 🔵 **Tier 2 — Research Core** | **Week 6** | Codebase-wide API call-site tracking, `PCBench-D` breaking-API constraints, implicit dependencies, Py2/3 & Fail-Fast detector, `file:line` UI rationale |
| 🏆 **Tier 3 — Eval & Release** | **Weeks 7–8** | Headless benchmark on **FSE-2026 snippets** + **15 real GitHub repos**, ablation charts, and packaged Windows installer |

---

## 📚 Documentation Hub

| Document | Purpose |
| :--- | :--- |
| [SINGLE_SOURCE_OF_TRUTH.md](./SINGLE_SOURCE_OF_TRUTH.md) | Unambiguous technical spec, guardrails, module contracts & fallback rules |
| [06_PROJECT_WALKTHROUGH_AND_GUIDE.md](./docs/planning/06_PROJECT_WALKTHROUGH_AND_GUIDE.md) | Plain-English Step 1→10 explanation + glossary + team split |
| [07_PAPER_ANALYSIS_PLAIN_ENGLISH.md](./docs/planning/07_PAPER_ANALYSIS_PLAIN_ENGLISH.md) | Plain-English summary of all 4 reference papers & viva talking points |
| [03_ROADMAP_AND_FALLBACKS.md](./docs/planning/03_ROADMAP_AND_FALLBACKS.md) | Detailed 8-week schedule & emergency fallback playbook |
| [Team_11_DP_01_Project_Proposal-signed.pdf](./docs/reports/Team_11_DP_01_Project_Proposal-signed.pdf) | Signed SWE 4506 Project Proposal |

---

## 👥 Team 11 — IUT CSE (`SWE 4506`)

| Role | Member | Student ID | Primary Ownership |
| :--- | :--- | :---: | :--- |
| **Member 1** | **Rakibur Rahman Ananta** | `230042128` | Static Analysis & Ingestion (`depixa_core/ingest`, `depixa_core/analyzer`) |
| **Member 2** | **S. M. Raiyan Al Arafat** | `230042134` | Core Resolver, Manifests, `uv` Env & Benchmarks (`depixa_core/manifests`, `resolver`, `env`, `benchmarks`) |
| **Member 3** | **Shudipto Sarwar** | `230042142` | Desktop UI & Windows Packaging (`app`, `ui`) |

**Academic Supervisor:** **Dr. Mohayeminul Islam** — *Assistant Professor, Department of CSE, Islamic University of Technology (IUT)*
