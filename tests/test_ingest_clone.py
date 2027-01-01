import subprocess
from unittest.mock import patch

import pytest

from depixa_core.ingest.clone import clone_repository


URL = "https://github.com/example/project"


def test_clone_success(tmp_path):
    destination = tmp_path / "project"

    with patch("depixa_core.ingest.clone.subprocess.run") as run:
        result = clone_repository(URL, destination)

    assert result == destination.resolve()
    assert destination.is_dir()

    command = run.call_args.args[0]
    options = run.call_args.kwargs

    assert command == [
        "git",
        "-c",
        "credential.helper=",
        "clone",
        "--",
        URL,
        str(destination.resolve()),
    ]
    assert options["shell"] is False
    assert options["check"] is True
    assert options["timeout"] == 120
    assert options["env"]["GIT_TERMINAL_PROMPT"] == "0"


def test_rejects_existing_destination_without_changing_files(tmp_path):
    destination = tmp_path / "project"
    destination.mkdir()
    existing_file = destination / "important.txt"
    existing_file.write_text("keep this", encoding="utf-8")

    with patch("depixa_core.ingest.clone.subprocess.run") as run:
        with pytest.raises(FileExistsError):
            clone_repository(URL, destination)

    run.assert_not_called()
    assert existing_file.read_text(encoding="utf-8") == "keep this"


def test_rejects_invalid_url_before_creating_folder(tmp_path):
    destination = tmp_path / "project"

    with patch("depixa_core.ingest.clone.subprocess.run") as run:
        with pytest.raises(ValueError):
            clone_repository("https://gitlab.com/example/project", destination)

    run.assert_not_called()
    assert not destination.exists()


def test_rejects_empty_destination():
    with patch("depixa_core.ingest.clone.subprocess.run") as run:
        with pytest.raises(ValueError):
            clone_repository(URL, "   ")

    run.assert_not_called()


def test_reports_missing_git(tmp_path):
    with patch(
        "depixa_core.ingest.clone.subprocess.run",
        side_effect=FileNotFoundError("git"),
    ):
        with pytest.raises(RuntimeError, match="Git was not found"):
            clone_repository(URL, tmp_path / "project")


def test_reports_clone_failure(tmp_path):
    failure = subprocess.CalledProcessError(
        returncode=128,
        cmd=["git", "clone"],
        stderr="Repository not found.",
    )

    with patch(
        "depixa_core.ingest.clone.subprocess.run",
        side_effect=failure,
    ):
        with pytest.raises(RuntimeError, match="Repository not found"):
            clone_repository(URL, tmp_path / "project")


def test_reports_timeout(tmp_path):
    timeout = subprocess.TimeoutExpired(cmd=["git", "clone"], timeout=120)

    with patch(
        "depixa_core.ingest.clone.subprocess.run",
        side_effect=timeout,
    ):
        with pytest.raises(RuntimeError, match="timed out"):
            clone_repository(URL, tmp_path / "project")