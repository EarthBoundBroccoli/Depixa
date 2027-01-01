"""Unit tests for shared Depixa data contracts and core architectural guardrails.

Compatible with both ``pytest`` and Python's built-in ``unittest`` runner.
"""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from depixa_core.models import (
    AnalysisResult,
    DeclaredPackage,
    DiagnosticWarning,
    InstallReport,
    ManifestResult,
    PackageSource,
    ResolutionPlan,
    ResolutionStatus,
    Severity,
    SourceLocation,
    UnfixableCategory,
    UnfixableFlag,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
CORE_DIR = REPO_ROOT / "depixa_core"

FORBIDDEN_CORE_IMPORTS = {
    "webview",
    "pywebview",
    "winreg",
    "win32api",
    "win32con",
    "pywintypes",
    "msvcrt",
    "tkinter",
}


class TestModelFixturesAndRoundTrips(unittest.TestCase):
    """Verify every shared contract deserializes fixtures and round-trips losslessly."""

    def test_analysis_result_fixture_round_trip(self) -> None:
        raw = (FIXTURES_DIR / "sample_analysis_result.json").read_text(encoding="utf-8")
        parsed = AnalysisResult.from_json(raw)

        self.assertEqual(parsed.repo_path, "C:/Projects/cool-ml-app")
        self.assertEqual(parsed.manifests_found, ["requirements.txt"])
        self.assertEqual(
            [imp.module_name for imp in parsed.external_imports],
            ["requests", "cv2", "pandas"],
        )
        self.assertEqual(parsed.call_sites[0].symbol_or_method, "DataFrame.append")
        self.assertEqual(parsed.implicit_candidates[0].package_name, "openpyxl")
        self.assertEqual(parsed.python_signals.detected_major, 3)

        # Lossless round-trip: object -> JSON -> object
        rehydrated = AnalysisResult.from_json(parsed.to_json())
        self.assertEqual(rehydrated, parsed)

    def test_resolution_plan_fixture_round_trip(self) -> None:
        raw = (FIXTURES_DIR / "sample_resolution_plan.json").read_text(encoding="utf-8")
        parsed = ResolutionPlan.from_json(raw)

        self.assertEqual(parsed.status, ResolutionStatus.RESOLVED)
        self.assertEqual(parsed.target_python, "3.11")
        self.assertEqual(len(parsed.packages), 4)
        self.assertEqual(parsed.packages[0].source, PackageSource.DECLARED)
        self.assertEqual(parsed.packages[1].package_name, "opencv-python")
        self.assertEqual(parsed.packages[2].specifier, "<2.0")
        self.assertEqual(parsed.packages[3].source, PackageSource.IMPLICIT)

        rehydrated = ResolutionPlan.from_json(parsed.to_json())
        self.assertEqual(rehydrated, parsed)

    def test_install_report_fixture_round_trip(self) -> None:
        raw = (FIXTURES_DIR / "sample_install_report.json").read_text(encoding="utf-8")
        parsed = InstallReport.from_json(raw)

        self.assertTrue(parsed.success)
        self.assertTrue(parsed.pip_check_passed)
        self.assertEqual(len(parsed.installed_packages), 4)
        self.assertIsNone(parsed.failed_step)

        rehydrated = InstallReport.from_json(parsed.to_json())
        self.assertEqual(rehydrated, parsed)

    def test_manifest_result_and_unfixable_round_trip(self) -> None:
        manifest = ManifestResult(
            declared_packages=[
                DeclaredPackage(
                    name="requests",
                    specifier=">=2.28",
                    extras=["security"],
                    source_file="requirements.txt",
                    raw_line="requests[security]>=2.28",
                )
            ],
            requires_python=">=3.11",
            unsupported_manifests=["setup.py"],
            warnings=[
                DiagnosticWarning(
                    code="UNSUPPORTED_MANIFEST",
                    message="Dynamic setup.py skipped; falling back to AST scan.",
                    severity=Severity.WARNING,
                    location=SourceLocation(file="setup.py", line=1),
                )
            ],
        )
        self.assertEqual(ManifestResult.from_json(manifest.to_json()), manifest)

        flag = UnfixableFlag(
            category=UnfixableCategory.OS_LOCKED,
            subject="RPi.GPIO",
            reason="Requires Raspberry Pi Linux hardware.",
            location=SourceLocation(file="sensor.py", line=4),
        )
        analysis = AnalysisResult(repo_path="/tmp/demo", unfixable_flags=[flag])
        self.assertEqual(AnalysisResult.from_json(analysis.to_json()), analysis)


class TestCoreArchitectureGuardrails(unittest.TestCase):
    """Ensure depixa_core stays 100% headless and cross-platform (Windows + macOS)."""

    def test_depixa_core_has_no_ui_or_windows_only_imports(self) -> None:
        py_files = sorted(CORE_DIR.rglob("*.py"))
        self.assertGreater(len(py_files), 0, "Expected Python files in depixa_core/")

        violations: list[str] = []
        for py_file in py_files:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top_level = alias.name.split(".")[0]
                        if top_level in FORBIDDEN_CORE_IMPORTS or top_level == "app":
                            violations.append(
                                f"{py_file.relative_to(REPO_ROOT)}:{node.lineno} imports '{alias.name}'"
                            )
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top_level = node.module.split(".")[0]
                    if top_level in FORBIDDEN_CORE_IMPORTS or top_level == "app":
                        violations.append(
                            f"{py_file.relative_to(REPO_ROOT)}:{node.lineno} imports from '{node.module}'"
                        )

        self.assertEqual(
            violations,
            [],
            msg="Forbidden UI/Windows-only imports found in depixa_core/:\n"
            + "\n".join(violations),
        )


if __name__ == "__main__":
    unittest.main()
