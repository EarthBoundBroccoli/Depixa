import pytest


from depixa_core.ingest.validation import (
    validate_github_url,
    validate_local_folder,
)


def test_accepts_existing_folder(tmp_path):
    assert validate_local_folder(tmp_path) == tmp_path.resolve()


def test_rejects_missing_folder(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate_local_folder(tmp_path / "missing")


def test_rejects_file(tmp_path):
    file = tmp_path / "example.py"
    file.write_text("# example", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        validate_local_folder(file)


def test_rejects_empty_input():
    with pytest.raises(ValueError):
        validate_local_folder("   ")


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/example/project",
        "https://github.com/example/project.git",
        "https://github.com/example/project/",
        "https://github.com/example/project.git/",
        "  https://github.com/example/project  ",
    ],
)
def test_accepts_github_repository_url(url):
    assert validate_github_url(url) == "https://github.com/example/project"


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "http://github.com/example/project",
        "https://gitlab.com/example/project",
        "https://github.com.evil.example/example/project",
        "https://github.com/example",
        "https://github.com/example/",
        "https://github.com/example/project/issues",
        "https://github.com/example/project/tree/main",
        "https://github.com/example/project?tab=readme",
        "https://github.com/example/project#readme",
        "https://user:password@github.com/example/project",
        "https://github.com:443/example/project",
        "https://github.com/example/my project",
        "https://github.com/example/.git",
        "https://github.com/example/..",
    ],
)
def test_rejects_invalid_github_url(url):
    with pytest.raises(ValueError):
        validate_github_url(url)