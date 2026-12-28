"""Shared, pure-Python JSON data contracts for the Depixa pipeline.

These models define the exact handoff envelopes passed between the three
development tracks without coupling ``depixa_core`` to any UI or OS-specific
library:

1. ``AnalysisResult``  (Member 1: ingest + analyzer -> Member 2: resolver)
2. ``ManifestResult``  (Member 2: manifests -> Member 2: resolver)
3. ``ResolutionPlan``  (Member 2: resolver -> Member 3: ui & Member 2: env)
4. ``InstallReport``   (Member 2: env -> Member 3: ui)
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


# ---------------------------------------------------------------------------
# Shared Enums & Value Objects
# ---------------------------------------------------------------------------


class PackageSource(StrEnum):
    """Where a package requirement originated (drives UI status badges)."""

    DECLARED = "declared"
    DISCOVERED = "discovered"
    IMPLICIT = "implicit"
    UNRESOLVED = "unresolved"


class Severity(StrEnum):
    """Diagnostic severity level for non-fatal warnings and notices."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class ResolutionStatus(StrEnum):
    """Overall readiness state of a ``ResolutionPlan`` for the approval UI."""

    RESOLVED = "resolved"
    AMBIGUOUS = "ambiguous"
    CONFLICT = "conflict"
    UNFIXABLE = "unfixable"


class UnfixableCategory(StrEnum):
    """Fail-Fast classification for environments that cannot auto-install on Windows."""

    OS_LOCKED = "os_locked"
    NON_PYPI = "non_pypi"
    C_BUILD_RISK = "c_build_risk"
    PYTHON2_ONLY = "python2_only"


@dataclass(slots=True)
class SourceLocation:
    """Exact ``file:line`` reference inside the analyzed repository."""

    file: str
    line: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SourceLocation:
        return cls(file=str(data["file"]), line=int(data["line"]))


@dataclass(slots=True)
class DiagnosticWarning:
    """Structured warning or notice surfaced to the user without crashing."""

    code: str
    message: str
    severity: Severity = Severity.WARNING
    location: SourceLocation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DiagnosticWarning:
        loc = data.get("location")
        return cls(
            code=str(data["code"]),
            message=str(data["message"]),
            severity=Severity(data.get("severity", Severity.WARNING)),
            location=SourceLocation.from_dict(loc) if loc is not None else None,
        )


# ---------------------------------------------------------------------------
# Contract 1: AnalysisResult (Member 1 -> Member 2)
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class DiscoveredImport:
    """A third-party import extracted statically via ``ast``."""

    module_name: str
    imported_symbols: list[str] = field(default_factory=list)
    locations: list[SourceLocation] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DiscoveredImport:
        return cls(
            module_name=str(data["module_name"]),
            imported_symbols=[str(s) for s in data.get("imported_symbols", [])],
            locations=[
                SourceLocation.from_dict(loc) for loc in data.get("locations", [])
            ],
        )


@dataclass(slots=True)
class ApiCallSite:
    """A tracked method/function call on an imported library or bound variable (Tier 2)."""

    library: str
    symbol_or_method: str
    arg_count: int = 0
    kwarg_names: list[str] = field(default_factory=list)
    location: SourceLocation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ApiCallSite:
        loc = data.get("location")
        return cls(
            library=str(data["library"]),
            symbol_or_method=str(data["symbol_or_method"]),
            arg_count=int(data.get("arg_count", 0)),
            kwarg_names=[str(k) for k in data.get("kwarg_names", [])],
            location=SourceLocation.from_dict(loc) if loc is not None else None,
        )


@dataclass(slots=True)
class ImplicitDependency:
    """A runtime package required without an explicit ``import`` line (Tier 2)."""

    package_name: str
    trigger_pattern: str
    reason: str
    location: SourceLocation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ImplicitDependency:
        loc = data.get("location")
        return cls(
            package_name=str(data["package_name"]),
            trigger_pattern=str(data["trigger_pattern"]),
            reason=str(data["reason"]),
            location=SourceLocation.from_dict(loc) if loc is not None else None,
        )


@dataclass(slots=True)
class PythonVersionSignals:
    """Heuristics gathered from AST syntax indicating Python 2 vs. Python 3 (Tier 2)."""

    detected_major: int | None = None
    py2_indicators: list[str] = field(default_factory=list)
    py3_indicators: list[str] = field(default_factory=list)
    syntax_errors: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PythonVersionSignals:
        major = data.get("detected_major")
        return cls(
            detected_major=int(major) if major is not None else None,
            py2_indicators=[str(x) for x in data.get("py2_indicators", [])],
            py3_indicators=[str(x) for x in data.get("py3_indicators", [])],
            syntax_errors=[str(x) for x in data.get("syntax_errors", [])],
        )


@dataclass(slots=True)
class UnfixableFlag:
    """Early Unfixability ('Fail-Fast') blocker flagged before running ``uv`` (Tier 2)."""

    category: UnfixableCategory
    subject: str
    reason: str
    location: SourceLocation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> UnfixableFlag:
        loc = data.get("location")
        return cls(
            category=UnfixableCategory(data["category"]),
            subject=str(data["subject"]),
            reason=str(data["reason"]),
            location=SourceLocation.from_dict(loc) if loc is not None else None,
        )


@dataclass(slots=True)
class AnalysisResult:
    """Envelope #1: Complete static inspection output from ``ingest`` + ``analyzer``."""

    repo_path: str
    repo_url: str | None = None
    manifests_found: list[str] = field(default_factory=list)
    external_imports: list[DiscoveredImport] = field(default_factory=list)
    call_sites: list[ApiCallSite] = field(default_factory=list)
    implicit_candidates: list[ImplicitDependency] = field(default_factory=list)
    python_signals: PythonVersionSignals = field(default_factory=PythonVersionSignals)
    unfixable_flags: list[UnfixableFlag] = field(default_factory=list)
    warnings: list[DiagnosticWarning] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AnalysisResult:
        signals = data.get("python_signals")
        return cls(
            repo_path=str(data["repo_path"]),
            repo_url=data.get("repo_url"),
            manifests_found=[str(m) for m in data.get("manifests_found", [])],
            external_imports=[
                DiscoveredImport.from_dict(i) for i in data.get("external_imports", [])
            ],
            call_sites=[ApiCallSite.from_dict(c) for c in data.get("call_sites", [])],
            implicit_candidates=[
                ImplicitDependency.from_dict(c)
                for c in data.get("implicit_candidates", [])
            ],
            python_signals=(
                PythonVersionSignals.from_dict(signals)
                if signals is not None
                else PythonVersionSignals()
            ),
            unfixable_flags=[
                UnfixableFlag.from_dict(f) for f in data.get("unfixable_flags", [])
            ],
            warnings=[
                DiagnosticWarning.from_dict(w) for w in data.get("warnings", [])
            ],
        )

    @classmethod
    def from_json(cls, raw: str) -> AnalysisResult:
        return cls.from_dict(json.loads(raw))


# ---------------------------------------------------------------------------
# Internal Helper: ManifestResult (manifests -> resolver)
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class DeclaredPackage:
    """A single dependency requirement parsed from ``requirements.txt`` or ``pyproject.toml``."""

    name: str
    specifier: str = ""
    extras: list[str] = field(default_factory=list)
    source_file: str = ""
    raw_line: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DeclaredPackage:
        return cls(
            name=str(data["name"]),
            specifier=str(data.get("specifier", "")),
            extras=[str(e) for e in data.get("extras", [])],
            source_file=str(data.get("source_file", "")),
            raw_line=str(data.get("raw_line", "")),
        )


@dataclass(slots=True)
class ManifestResult:
    """Output of ``depixa_core.manifests`` summarizing declared project dependencies."""

    declared_packages: list[DeclaredPackage] = field(default_factory=list)
    requires_python: str | None = None
    unsupported_manifests: list[str] = field(default_factory=list)
    warnings: list[DiagnosticWarning] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ManifestResult:
        return cls(
            declared_packages=[
                DeclaredPackage.from_dict(p)
                for p in data.get("declared_packages", [])
            ],
            requires_python=data.get("requires_python"),
            unsupported_manifests=[
                str(u) for u in data.get("unsupported_manifests", [])
            ],
            warnings=[
                DiagnosticWarning.from_dict(w) for w in data.get("warnings", [])
            ],
        )

    @classmethod
    def from_json(cls, raw: str) -> ManifestResult:
        return cls.from_dict(json.loads(raw))


# ---------------------------------------------------------------------------
# Contract 2: ResolutionPlan (Member 2 -> Member 3 UI & Member 2 env)
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ConstraintRationale:
    """Human-readable explanation for why a package or version bound was added."""

    constraint: str
    reason: str
    location: SourceLocation | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ConstraintRationale:
        loc = data.get("location")
        return cls(
            constraint=str(data["constraint"]),
            reason=str(data["reason"]),
            location=SourceLocation.from_dict(loc) if loc is not None else None,
        )


@dataclass(slots=True)
class PlannedPackage:
    """A single row in the human-in-the-loop review and approval table."""

    package_name: str
    source: PackageSource
    import_name: str | None = None
    specifier: str = ""
    resolved_version: str | None = None
    rationale: list[ConstraintRationale] = field(default_factory=list)
    approved: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PlannedPackage:
        return cls(
            package_name=str(data["package_name"]),
            source=PackageSource(data["source"]),
            import_name=data.get("import_name"),
            specifier=str(data.get("specifier", "")),
            resolved_version=data.get("resolved_version"),
            rationale=[
                ConstraintRationale.from_dict(r) for r in data.get("rationale", [])
            ],
            approved=bool(data.get("approved", True)),
        )


@dataclass(slots=True)
class AmbiguousImport:
    """An import that could map to multiple PyPI packages and requires user choice."""

    import_name: str
    candidates: list[str] = field(default_factory=list)
    selected_candidate: str | None = None
    locations: list[SourceLocation] = field(default_factory=list)
    reason: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AmbiguousImport:
        return cls(
            import_name=str(data["import_name"]),
            candidates=[str(c) for c in data.get("candidates", [])],
            selected_candidate=data.get("selected_candidate"),
            locations=[
                SourceLocation.from_dict(loc) for loc in data.get("locations", [])
            ],
            reason=str(data.get("reason", "")),
        )


@dataclass(slots=True)
class ConflictDetail:
    """Structured conflict explanation parsed from ``uv`` when resolution fails."""

    packages: list[str] = field(default_factory=list)
    summary: str = ""
    raw_uv_output: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ConflictDetail:
        return cls(
            packages=[str(p) for p in data.get("packages", [])],
            summary=str(data.get("summary", "")),
            raw_uv_output=str(data.get("raw_uv_output", "")),
        )


@dataclass(slots=True)
class ResolutionPlan:
    """Envelope #2: Complete proposed dependency plan awaiting explicit user approval."""

    repo_path: str
    status: ResolutionStatus = ResolutionStatus.RESOLVED
    target_python: str | None = None
    packages: list[PlannedPackage] = field(default_factory=list)
    ambiguities: list[AmbiguousImport] = field(default_factory=list)
    conflicts: list[ConflictDetail] = field(default_factory=list)
    unfixable_flags: list[UnfixableFlag] = field(default_factory=list)
    warnings: list[DiagnosticWarning] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResolutionPlan:
        return cls(
            repo_path=str(data["repo_path"]),
            status=ResolutionStatus(data.get("status", ResolutionStatus.RESOLVED)),
            target_python=data.get("target_python"),
            packages=[PlannedPackage.from_dict(p) for p in data.get("packages", [])],
            ambiguities=[
                AmbiguousImport.from_dict(a) for a in data.get("ambiguities", [])
            ],
            conflicts=[
                ConflictDetail.from_dict(c) for c in data.get("conflicts", [])
            ],
            unfixable_flags=[
                UnfixableFlag.from_dict(f) for f in data.get("unfixable_flags", [])
            ],
            warnings=[
                DiagnosticWarning.from_dict(w) for w in data.get("warnings", [])
            ],
        )

    @classmethod
    def from_json(cls, raw: str) -> ResolutionPlan:
        return cls.from_dict(json.loads(raw))


# ---------------------------------------------------------------------------
# Contract 3: InstallReport (Member 2 env -> Member 3 UI)
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class InstalledPackage:
    """A single package version confirmed inside the created ``.venv``."""

    name: str
    version: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InstalledPackage:
        return cls(name=str(data["name"]), version=str(data["version"]))


@dataclass(slots=True)
class InstallReport:
    """Envelope #3: Final result of ``uv venv``, ``uv pip install``, and ``uv pip check``."""

    repo_path: str
    venv_path: str
    success: bool
    python_version: str | None = None
    installed_packages: list[InstalledPackage] = field(default_factory=list)
    pip_check_passed: bool = False
    pip_check_output: str = ""
    logs: list[str] = field(default_factory=list)
    failed_step: str | None = None
    error_message: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InstallReport:
        return cls(
            repo_path=str(data["repo_path"]),
            venv_path=str(data["venv_path"]),
            success=bool(data["success"]),
            python_version=data.get("python_version"),
            installed_packages=[
                InstalledPackage.from_dict(p)
                for p in data.get("installed_packages", [])
            ],
            pip_check_passed=bool(data.get("pip_check_passed", False)),
            pip_check_output=str(data.get("pip_check_output", "")),
            logs=[str(line) for line in data.get("logs", [])],
            failed_step=data.get("failed_step"),
            error_message=data.get("error_message"),
        )

    @classmethod
    def from_json(cls, raw: str) -> InstallReport:
        return cls.from_dict(json.loads(raw))
