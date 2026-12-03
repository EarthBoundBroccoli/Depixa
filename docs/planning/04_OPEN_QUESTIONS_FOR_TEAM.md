# Team & Supervisor Discussion Checklist (Before Writing Code)

Spend 30–45 minutes answering these with your 2 teammates (**Rakibur** and **Shudipto**) and **Dr. Mohayeminul Islam** before starting Week 1 coding.

---

## 1. Confirm the Path with Your Team & Supervisor
- [x] **Path B chosen by team lead** (Signed Proposal desktop app + MEMRES-style deterministic Confidence Cascade + API/implicit analysis + Early Unfixability Detector + FSE-2026 & GitHub repo benchmark). Confirm with Rakibur, Shudipto, and Dr. Mohayeminul.
- [ ] **Does Dr. Mohayeminul want an optional LLM fallback (Level 5)** in Semester 1, or is he happy keeping AI as an optional pluggable module / Semester 2 paper extension (matching the signed proposal)?
- [ ] **How strict is the Windows `.exe` installer requirement** vs. a portable packaged folder (`PyInstaller --onedir`) for the final defense?

---

## 2. Assign Clear Ownership (3 Members — Confirmed)
Role mapping (from [02_PATHS_AND_RECOMMENDATION.md](./02_PATHS_AND_RECOMMENDATION.md)):
- [x] **Member 1 — Static Analysis & Ingestion (`depixa_core/ingest`, `depixa_core/analyzer`):** Rakibur Rahman Ananta (`Rakib`)
- [x] **Member 2 — Core Engine: Manifests, `uv` Resolver, Env & Benchmarks (`depixa_core/manifests`, `resolver`, `env`, `benchmarks`):** S. M. Raiyan Al Arafat (`Raiyan`)
- [x] **Member 3 — Desktop UI & Windows Packaging (`app`, `ui`):** Shudipto Sarwar (`Shudipto`)

---

## 3. Practical Environment Check (Updated)
- [x] **Team OS & Hardware Confirmed:** 2 members on **Windows 11**, 1 member on **macOS**. Max GPU is **6 GB VRAM** (no 8–10 GB VRAM machines).
  - **Impact on architecture:** Keep `depixa_core/` (Python analysis, cascade, `uv` wrapper, `pytest`) **100% cross-platform** so the macOS teammate can build & test seamlessly, while final desktop packaging (`Inno Setup` / `.exe`) targets Windows 11.
  - **Impact on LLM:** Confirms **Path B (100% deterministic core, no mandatory 9B local LLM)**. Any optional LLM experiment later must either use a small <=3B–4B quantized model (fits 6 GB VRAM) or a lightweight API, or wait for Semester 2.
- [ ] Verify all 3 laptops have `git`, `python 3.11+`, `node`, and `uv` installed.
- [ ] Pull/clone `https://github.com/EarthBoundBroccoli/Depixa.git` and agree on branch/PR rules (e.g., `main` stays demo-ready, feature branches per member).

---

## 4. Academic / Paper Alignment (For Next Semester)
- [ ] Show Dr. Mohayeminul [05_SUPERVISOR_FEEDBACK_AND_RESEARCH_UPGRADE.md](./05_SUPERVISOR_FEEDBACK_AND_RESEARCH_UPGRADE.md) and [SINGLE_SOURCE_OF_TRUTH.md](../../SINGLE_SOURCE_OF_TRUTH.md) and confirm: *"If we combine (1) codebase-wide API call-site tracking + `PCBench-D`-grounded breaking-update constraints, (2) implicit dependency detection, and (3) MEMRES-style Confidence Cascade + Fail-Fast evaluation on FSE-2026 snippets & 15 real GitHub repos, does that meet your expectations for SWE 4506 and set up a paper for Design Project-II?"*
- [ ] Keep an **Experiment Log** from Week 3 onward (every bug, weird repository, breaking API change, and failure reason you encounter becomes real data for your Discussion & Root-Cause Analysis section!).
