"""Shared building blocks used across every envelope in Depixa.

Why this file exists:
- Holds the common labels (Enums) like ``PackageSource`` and ``ResolutionStatus``
  so all 3 teammates use the exact same spelling.
- Holds ``SourceLocation`` (a ``file:line`` pointer) and ``DiagnosticWarning``.
- Provides ``JsonModel``, a tiny reusable base class that gives EVERY model
  ``.to_dict()``, ``.to_json()``, ``.from_dict()``, and ``.from_json()``
  automatically — so we don't have to repeat conversion code in every file.
"""

from __future__ import annotations

import json
import types
from dataclasses import asdict, dataclass, fields, is_dataclass
from enum import Enum, StrEnum
from typing import Any, Self, Union, get_args, get_origin, get_type_hints


def _coerce_value(value: Any, expected_type: Any) -> Any:
    """Convert a raw JSON value (dict/list/str) back into its typed Python object."""
    if value is None:
        return None

    origin = get_origin(expected_type)

    # Handle optional fields like `SourceLocation | None`
    if origin in (Union, types.UnionType):
        non_none_types = [t for t in get_args(expected_type) if t is not type(None)]
        if non_none_types:
            return _coerce_value(value, non_none_types[0])

    # Handle lists like `list[PlannedPackage]` or `list[str]`
    if origin is list:
        item_type = get_args(expected_type)[0]
        return [_coerce_value(item, item_type) for item in value]

    # Handle Enums, nested dataclasses, and basic primitives
    if isinstance(expected_type, type):
        if issubclass(expected_type, Enum):
            return expected_type(value)
        if is_dataclass(expected_type) and isinstance(value, dict):
            return expected_type.from_dict(value)
        if expected_type in (str, int, float, bool):
            return expected_type(value)

    return value


class JsonModel:
    """Mixin that turns any dataclass into a JSON-ready envelope for the UI bridge."""

    def to_dict(self) -> dict[str, Any]:
        """Convert this model (and nested models) into plain Python dicts/lists."""
        return asdict(self)  # type: ignore[arg-type]

    def to_json(self, indent: int = 2) -> str:
        """Serialize this model into a pretty JSON string for pywebview or fixtures."""
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """Rebuild a typed dataclass from a plain dict using its type annotations."""
        hints = get_type_hints(cls)
        kwargs: dict[str, Any] = {}
        for f in fields(cls):  # type: ignore[arg-type]
            if f.name in data:
                kwargs[f.name] = _coerce_value(data[f.name], hints[f.name])
        return cls(**kwargs)

    @classmethod
    def from_json(cls, raw: str) -> Self:
        """Parse a JSON string back into a typed Python model."""
        return cls.from_dict(json.loads(raw))


class PackageSource(StrEnum):
    """Badge shown in the UI explaining WHERE Depixa found a package."""

    DECLARED = "declared"      # Written by the author in requirements.txt / pyproject.toml
    DISCOVERED = "discovered"  # Found by scanning .py imports (missing from manifest)
    IMPLICIT = "implicit"      # Hidden runtime backend with no import line (e.g. openpyxl)
    UNRESOLVED = "unresolved"  # Could not be mapped confidently; needs human help


class Severity(StrEnum):
    """How serious a DiagnosticWarning is when displayed in the UI."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class ResolutionStatus(StrEnum):
    """Overall state of a ResolutionPlan — tells Shudipto's UI what screen/banner to show."""

    RESOLVED = "resolved"      # Ready for user to click Approve & Install
    AMBIGUOUS = "ambiguous"    # Needs user to pick from a dropdown for >=1 import
    CONFLICT = "conflict"      # uv found incompatible version requirements
    UNFIXABLE = "unfixable"    # Fail-Fast caught an OS-locked / impossible requirement


class UnfixableCategory(StrEnum):
    """Why Depixa flagged a project early via Fail-Fast instead of wasting install time."""

    OS_LOCKED = "os_locked"        # Linux/hardware-only (e.g., RPi.GPIO, gtk, fcntl)
    NON_PYPI = "non_pypi"          # Private or non-PyPI package (e.g., pymol)
    C_BUILD_RISK = "c_build_risk"  # Needs missing C/C++ build tools on Windows
    PYTHON2_ONLY = "python2_only"  # Legacy Python 2 syntax incompatible with Python 3


@dataclass(slots=True)
class SourceLocation(JsonModel):
    """Exact file:line pointer inside the repo (e.g. train.py:15) for UI proof."""

    file: str
    line: int


@dataclass(slots=True)
class DiagnosticWarning(JsonModel):
    """A structured, non-fatal warning shown to the user instead of crashing."""

    code: str
    message: str
    severity: Severity = Severity.WARNING
    location: SourceLocation | None = None
