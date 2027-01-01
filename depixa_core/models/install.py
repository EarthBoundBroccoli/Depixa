"""Envelope #3: InstallReport — Raiyan's final receipt after setting up `.venv`.

Who creates it:  Member 2 (Raiyan) in `depixa_core/env/`.
Who reads it:    Member 3 (Shudipto) in `ui/` (to display the verification summary).

Plain-English flow:
Only runs AFTER the user clicks Approve in the UI. Creates an isolated `.venv`
via `uv venv`, installs the approved packages via `uv pip install`, runs
`uv pip check` to verify consistency, and returns this receipt with full logs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from depixa_core.models.common import JsonModel


@dataclass(slots=True)
class InstalledPackage(JsonModel):
    """One package + exact version confirmed inside the project's `.venv`."""

    name: str
    version: str


@dataclass(slots=True)
class InstallReport(JsonModel):
    """Envelope #3: Final result of `.venv` creation, install, and `uv pip check`."""

    repo_path: str  # Project folder on disk
    venv_path: str  # Exact path to the isolated `.venv` (e.g. C:/Projects/app/.venv)
    success: bool  # True ONLY if venv create + install + pip check all succeeded
    python_version: str | None = None  # Actual Python version inside `.venv`
    installed_packages: list[InstalledPackage] = field(default_factory=list)
    pip_check_passed: bool = False  # Did `uv pip check` report zero broken deps?
    pip_check_output: str = ""
    logs: list[str] = field(default_factory=list)  # Full streamed/captured log lines
    failed_step: str | None = None  # "venv_create", "pip_install", "pip_check", or None
    error_message: str | None = None
