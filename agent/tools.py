"""
Tools available to the coding agent:
- read_file / write_file
- run_code (sandboxed subprocess execution)
- list_files
- search_code
- install_package
"""

import sys
import subprocess
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SANDBOX_DIR = ROOT_DIR / "sandbox_workspace"
SANDBOX_DIR.mkdir(parents=True, exist_ok=True)


def read_file(filename: str) -> str:
    """Read a file from the sandbox workspace."""
    path = SANDBOX_DIR / filename
    if not path.exists():
        return f"Error: File '{filename}' not found."
    return path.read_text()


def write_file(filename: str, content: str) -> str:
    """Write content to a file in the sandbox workspace."""
    path = SANDBOX_DIR / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return f"Written: {filename}"


def run_code(filename: str = "main.py", timeout: int = 30) -> str:
    """
    Execute a Python file inside the sandbox workspace.
    Returns stdout + stderr combined.
    """
    path = SANDBOX_DIR / filename
    
    if not path.exists():
        return f"Error: '{filename}' not found in sandbox."
    
    try:
        result = subprocess.run(
            [sys.executable, str(path.resolve())],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(SANDBOX_DIR.resolve())
        )
        
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += f"\nSTDERR:\n{result.stderr}"
        
        if result.returncode != 0 and not output.strip():
            output = f"Error: Process exited with return code {result.returncode}."

        return output.strip() if output.strip() else "✅ Code ran successfully with no output."
    
    except subprocess.TimeoutExpired:
        return f"Error: Execution timed out after {timeout} seconds."
    except Exception as e:
        return f"Error running code: {str(e)}"


def list_files() -> list[str]:
    """List all files in the sandbox workspace."""
    return [str(f.relative_to(SANDBOX_DIR)) for f in SANDBOX_DIR.rglob("*") if f.is_file()]


def search_code(query: str) -> list[str]:
    """Search for a string across all files in the sandbox."""
    results = []
    for filepath in SANDBOX_DIR.rglob("*.py"):
        content = filepath.read_text()
        for i, line in enumerate(content.splitlines(), 1):
            if query.lower() in line.lower():
                results.append(f"{filepath.name}:{i}: {line.strip()}")
    return results


def install_package(package: str) -> str:
    """Install a Python package via pip."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package, "-q"],
            capture_output=True,
            text=True,
            timeout=120
        )
        if result.returncode == 0:
            return f"✅ Installed: {package}"
        return f"❌ Failed to install {package}: {result.stderr.strip()}"
    except Exception as e:
        return f"Error: {str(e)}"


def clear_sandbox() -> str:
    """Clear all files in the sandbox workspace."""
    if SANDBOX_DIR.exists():
        shutil.rmtree(SANDBOX_DIR)
    SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
    return "Sandbox cleared."
