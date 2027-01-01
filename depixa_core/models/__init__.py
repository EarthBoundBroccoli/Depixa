"""Public exports for `depixa_core.models`.

All contracts are split into small, focused files by pipeline stage:
- `common.py`     -> Shared enums, SourceLocation, DiagnosticWarning, JsonModel
- `analysis.py`   -> Envelope #1: AnalysisResult   (Member 1 -> Member 2)
- `manifests.py`  -> Helper Note: ManifestResult   (Member 2 manifests -> resolver)
- `resolution.py` -> Envelope #2: ResolutionPlan   (Member 2 -> Member 3 UI & env)
- `install.py`    -> Envelope #3: InstallReport    (Member 2 -> Member 3 UI)

Re-exporting them here means callers can still simply write:
    from depixa_core.models import AnalysisResult, ResolutionPlan, InstallReport
"""

from depixa_core.models.analysis import (
    AnalysisResult,
    ApiCallSite,
    DiscoveredImport,
    ImplicitDependency,
    PythonVersionSignals,
    UnfixableFlag,
)
from depixa_core.models.common import (
    DiagnosticWarning,
    JsonModel,
    PackageSource,
    ResolutionStatus,
    Severity,
    SourceLocation,
    UnfixableCategory,
)
from depixa_core.models.install import InstalledPackage, InstallReport
from depixa_core.models.manifests import DeclaredPackage, ManifestResult
from depixa_core.models.resolution import (
    AmbiguousImport,
    ConflictDetail,
    ConstraintRationale,
    PlannedPackage,
    ResolutionPlan,
)

__all__ = [
    "AnalysisResult",
    "AmbiguousImport",
    "ApiCallSite",
    "ConflictDetail",
    "ConstraintRationale",
    "DeclaredPackage",
    "DiagnosticWarning",
    "DiscoveredImport",
    "ImplicitDependency",
    "InstalledPackage",
    "InstallReport",
    "JsonModel",
    "ManifestResult",
    "PackageSource",
    "PlannedPackage",
    "PythonVersionSignals",
    "ResolutionPlan",
    "ResolutionStatus",
    "Severity",
    "SourceLocation",
    "UnfixableCategory",
    "UnfixableFlag",
]
