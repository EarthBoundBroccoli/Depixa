"""Envelope #1: AnalysisResult — Rakib's 'Detective Report' on a repository.

Who creates it:  Member 1 (Rakib) in `depixa_core/ingest/` and `depixa_core/analyzer/`.
Who reads it:    Member 2 (Raiyan) in `depixa_core/manifests/` and `depixa_core/resolver/`.

Plain-English flow:
After cloning or opening a repo folder, Rakib's code safely reads every `.py` file
using Python's `ast` (never executing repo code) and packs everything it found into
one `AnalysisResult` envelope.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from depixa_core.models.common import (
    DiagnosticWarning,
    JsonModel,
    SourceLocation,
    UnfixableCategory,
)


@dataclass(slots=True)
class DiscoveredImport(JsonModel):
    """One third-party library imported in code (after filtering stdlib & local files)."""

    module_name: str  # Top-level import name in code (e.g. "cv2", "PIL")
    imported_symbols: list[str] = field(default_factory=list)  # e.g. ["Image"] from `from PIL import Image`
    locations: list[SourceLocation] = field(default_factory=list)  # Every file:line where it appears


@dataclass(slots=True)
class ApiCallSite(JsonModel):
    """One method/function call tracked across files (Tier 2: powers Breaking-API rules)."""

    library: str  # Which library it belongs to (e.g. "pandas", "sklearn")
    symbol_or_method: str  # Called API (e.g. "DataFrame.append", "OneHotEncoder")
    arg_count: int = 0
    kwarg_names: list[str] = field(default_factory=list)  # e.g. ["sparse"] or ["ignore_index"]
    location: SourceLocation | None = None


@dataclass(slots=True)
class ImplicitDependency(JsonModel):
    """A hidden library needed at runtime even with NO `import` line (Tier 2)."""

    package_name: str  # Hidden PyPI package (e.g. "openpyxl", "python-multipart")
    trigger_pattern: str  # Code pattern that triggered it (e.g. "pd.read_excel")
    reason: str  # Plain-English explanation shown in the UI
    location: SourceLocation | None = None


@dataclass(slots=True)
class PythonVersionSignals(JsonModel):
    """Clues from AST syntax about whether the repo is Python 2 or Python 3 (Tier 2)."""

    detected_major: int | None = None  # 2, 3, or None if unclear
    py2_indicators: list[str] = field(default_factory=list)  # e.g. bare `print "hi"`
    py3_indicators: list[str] = field(default_factory=list)  # e.g. f-strings, type hints
    syntax_errors: list[str] = field(default_factory=list)


@dataclass(slots=True)
class UnfixableFlag(JsonModel):
    """Fail-Fast blocker spotted early before wasting time running `uv` (Tier 2)."""

    category: UnfixableCategory
    subject: str  # The offending module/package (e.g. "RPi.GPIO", "pymol")
    reason: str  # Honest explanation for the user
    location: SourceLocation | None = None


@dataclass(slots=True)
class AnalysisResult(JsonModel):
    """Envelope #1: Complete static analysis report handed from Member 1 to Member 2."""

    repo_path: str  # Local path on disk where the repo lives
    repo_url: str | None = None  # GitHub URL if cloned, or None for a local folder
    manifests_found: list[str] = field(default_factory=list)  # e.g. ["requirements.txt"]
    external_imports: list[DiscoveredImport] = field(default_factory=list)
    call_sites: list[ApiCallSite] = field(default_factory=list)
    implicit_candidates: list[ImplicitDependency] = field(default_factory=list)
    python_signals: PythonVersionSignals = field(default_factory=PythonVersionSignals)
    unfixable_flags: list[UnfixableFlag] = field(default_factory=list)
    warnings: list[DiagnosticWarning] = field(default_factory=list)
