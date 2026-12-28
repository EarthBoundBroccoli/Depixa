"""Envelope #2: ResolutionPlan — Raiyan's proposed install plan awaiting user approval.

Who creates it:  Member 2 (Raiyan) in `depixa_core/resolver/`.
Who reads it:    Member 3 (Shudipto) in `ui/` (to show the review table)
                 and Member 2 (Raiyan) in `depixa_core/env/` (after user clicks Approve).

Plain-English flow:
Combines Rakib's `AnalysisResult` + `ManifestResult`, maps import names via
`ErrorPatternKB`, applies Breaking-API version limits, asks `uv` for compatible
versions, and returns one clean receipt showing every package, version, and `file:line`
reason — or any ambiguity, conflict, or Fail-Fast blocker.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from depixa_core.models.analysis import UnfixableFlag
from depixa_core.models.common import (
    DiagnosticWarning,
    JsonModel,
    PackageSource,
    ResolutionStatus,
    SourceLocation,
)


@dataclass(slots=True)
class ConstraintRationale(JsonModel):
    """Explains WHY a package or version limit was chosen, with `file:line` proof."""

    constraint: str  # e.g. "<2.0" or ">=2.28" or "*"
    reason: str  # Plain-English reason shown in the UI tooltip/row
    location: SourceLocation | None = None


@dataclass(slots=True)
class PlannedPackage(JsonModel):
    """One row in the UI review & approval table."""

    package_name: str  # Real PyPI install name (e.g. "opencv-python")
    source: PackageSource  # Badge: declared / discovered / implicit / unresolved
    import_name: str | None = None  # Original code import (e.g. "cv2"), if any
    specifier: str = ""  # Combined version constraint (e.g. "<2.0")
    resolved_version: str | None = None  # Exact version picked by `uv` (e.g. "1.5.3")
    rationale: list[ConstraintRationale] = field(default_factory=list)
    approved: bool = True  # User checkbox in UI before clicking Install


@dataclass(slots=True)
class AmbiguousImport(JsonModel):
    """An import that could match multiple PyPI packages — UI shows a dropdown."""

    import_name: str
    candidates: list[str] = field(default_factory=list)
    selected_candidate: str | None = None
    locations: list[SourceLocation] = field(default_factory=list)
    reason: str = ""


@dataclass(slots=True)
class ConflictDetail(JsonModel):
    """Structured explanation when `uv` finds incompatible version requirements."""

    packages: list[str] = field(default_factory=list)  # Clashing package names
    summary: str = ""  # Short human-friendly explanation
    raw_uv_output: str = ""  # Full uv solver output for expandable details


@dataclass(slots=True)
class ResolutionPlan(JsonModel):
    """Envelope #2: Complete proposed dependency plan handed to the UI for approval."""

    repo_path: str
    status: ResolutionStatus = ResolutionStatus.RESOLVED
    target_python: str | None = None  # Python version uv resolved against (e.g. "3.11")
    packages: list[PlannedPackage] = field(default_factory=list)
    ambiguities: list[AmbiguousImport] = field(default_factory=list)
    conflicts: list[ConflictDetail] = field(default_factory=list)
    unfixable_flags: list[UnfixableFlag] = field(default_factory=list)
    warnings: list[DiagnosticWarning] = field(default_factory=list)
