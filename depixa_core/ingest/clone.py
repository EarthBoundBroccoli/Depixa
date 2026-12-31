import os
import subprocess
from pathlib import Path

from depixa_core.ingest.validation import validate_github_url

def clone_repository(url: str, destination: str | Path)-> Path:
    """Clone a GitHub repository to a specified destination."""
    validated_url= validate_github_url(url)

    if isinstance(destination,str) and not destination.strip():
        raise ValueError("Destination path cannot be empty.")
    target = Path(destination).expanduser().resolve()

    # Reserve a new directory. Existing files or folders are never reused.
    try:
        target.mkdir(parents=False, exist_ok=False)
    except FileExistsError as exc:
        raise FileExistsError(
            f"Destination path '{target}' already exists. Please choose a different path."
        ) from exc
    environment = os.environ.copy()
    environment["GIT_TERMINAL_PROMPT"] = "0"  # Disable interactive prompts for credentials
    environment["GIT_ASKPASS"] = ""  # Prevent Git from asking for passwords
    environment["GCM_INTERACTIVE"] = "Never"  # Disable Git Credential Manager interactive prompts
    try :
        subprocess.run(
            [
                "git",
                "-c",
                "credential.helper=",
                "clone",
                "--",
                validated_url,
                str(target),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,  # Set a timeout of 120 seconds
            env=environment,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "Git was not found. Install Git and ensure it is on PATH."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"Cloning timed out after 120 seconds. "
            f"Check the destination before retrying: {target}"
        ) from exc
    except subprocess.CalledProcessError as exc:
        details=(exc.stderr or "").strip()
        raise RuntimeError(
            f"Failed to clone the repository from '{validated_url}' to '{target}'. "
            f"Git error details: {details}"
        ) from exc  
    return target