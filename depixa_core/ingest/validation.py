from urllib.parse import urlparse
from pathlib import Path
from urllib.parse import urlsplit
def validate_local_folder(path:str | Path)-> Path:
    """Return an exisitng directory as an absolute path"""
    if isinstance(path,str) and not path.strip():
        raise ValueError("Folder path cannot be empty")
    folder = Path(path).expanduser().resolve()
    if not folder.exists():
        raise FileNotFoundError(f"Folder {folder} does not exist")
    if not folder.is_dir():
        raise NotADirectoryError(f"Folder {folder} is not a directory")
    return folder

def validate_github_url(url:str)->str:
    """Return a valid GitHub repository URL"""
    url = url.strip()
    if not url:
        raise ValueError("GitHub repository URL cannot be empty")
    if any(character.isspace() for character in url):
        raise ValueError("GitHub repository URL cannot contain whitespace")
    try:
        parsed = urlsplit(url)

    except ValueError as exc:
        raise ValueError(f"Invalid GitHub repository URL: {url}") from exc
    if parsed.scheme != "https":
        raise ValueError(f"GitHub repository URL must use https scheme: {url}")
    if parsed.netloc.lower()!= "github.com":
        raise ValueError(f"GitHub repository URL must be from github.com: {url}")
    if parsed.query or parsed.fragment:
        raise ValueError(f"GitHub repository URL cannot contain query or fragment: {url}")
    path = parsed.path.removesuffix("/")
    parts = path.split("/")
    if len(parts) != 3 or parts[0]!="":
        raise ValueError(f"Expected https://github.com/owner/repository: {url}")
    owner, repository = parts[1],parts[2]
    repository = repository.removesuffix(".git")
    if (
        not owner
        or len(owner) > 39
        or not owner.isascii()
        or not all(character.isalnum() or character == "-" for character in owner)
        or owner.startswith("-")
        or owner.endswith("-")
        or "--" in owner
    ):
        raise ValueError(f"Invalid GitHub repository owner: {owner}")
    if (
        not repository
        or len(repository) > 100
        or repository in {".", ".."}
        or not repository.isascii()
        or not all(
            character.isalnum() or character in "._-"
            for character in repository
        )
    ):
        raise ValueError(f"Invalid GitHub repository owner: {owner}")
    return f"https://github.com/{owner}/{repository}"