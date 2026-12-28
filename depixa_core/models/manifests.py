"""Helper Note: ManifestResult — The repo author's official dependency list.

Who creates it:  Member 2 (Raiyan) in `depixa_core/manifests/`.
Who reads it:    Member 2 (Raiyan) in `depixa_core/resolver/`.

Plain-English flow:
Reads whatever the repo author declared in `requirements.txt` and `pyproject.toml`,
and flags unsupported files (like dynamic `setup.py` or `poetry.lock`) as warnings
so Depixa never crashes on them.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from depixa_core.models.common import DiagnosticWarning, JsonModel


@dataclass(slots=True)
class DeclaredPackage(JsonModel):
    """One package line read from `requirements.txt` or `pyproject.toml`."""

    name: str  # Normalized package name (e.g. "requests")
    specifier: str = ""  # Version rule if any (e.g. ">=2.28,<3.0")
    extras: list[str] = field(default_factory=list)  # e.g. ["security"] from requests[security]
    source_file: str = ""  # Which manifest it came from (e.g. "requirements.txt")
    raw_line: str = ""  # Original text line for debugging/rationale


@dataclass(slots=True)
class ManifestResult(JsonModel):
    """Summary of all declared requirements parsed from the repository's manifests."""

    declared_packages: list[DeclaredPackage] = field(default_factory=list)
    requires_python: str | None = None  # e.g. ">=3.10,<3.13" from pyproject.toml
    unsupported_manifests: list[str] = field(default_factory=list)  # e.g. ["setup.py"]
    warnings: list[DiagnosticWarning] = field(default_factory=list)
