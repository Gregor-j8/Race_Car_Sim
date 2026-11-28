from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
import venv

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
VENV_DIR = REPO_ROOT / ".venv"
REQUIRED_PYTHON = (3, 11)
SUBMODULE_MARKERS = [
    REPO_ROOT / "vendor" / "f1tenth_gym" / "pyproject.toml",
    REPO_ROOT / "data" / "f1tenth_racetracks" / "LICENSE",
]


def venv_python() -> pathlib.Path:
    if sys.platform == "win32":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=REPO_ROOT)


def format_version(version: tuple[int, ...]) -> str:
    return ".".join(map(str, version))


def require_python_version(found: tuple[int, ...], where: str, fix: str) -> None:
    if tuple(found[:2]) != REQUIRED_PYTHON:
        sys.exit(
            f"{where} is Python {format_version(found)}, "
            f"expected {format_version(REQUIRED_PYTHON)}.x. {fix}"
        )


def venv_python_version(python: pathlib.Path) -> tuple[int, ...]:
    output = subprocess.run(
        [str(python), "-c", "import sys; print(*sys.version_info[:3])"],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout
    return tuple(int(part) for part in output.split())


def check_prerequisites() -> None:
    require_python_version(
        sys.version_info[:3], "This interpreter", "Run this script with the right Python."
    )
    missing = [str(p.relative_to(REPO_ROOT)) for p in SUBMODULE_MARKERS if not p.exists()]
    if missing:
        sys.exit(
            "Submodules are not checked out (missing: "
            + ", ".join(missing)
            + "). Run: git submodule update --init"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Create .venv and install pinned dependencies.")
    parser.add_argument("--skip-torch", action="store_true")
    args = parser.parse_args()

    check_prerequisites()

    python = venv_python()
    if python.exists():
        require_python_version(
            venv_python_version(python),
            f"The existing {VENV_DIR}",
            "Delete it and run this script again.",
        )
    else:
        print(f"creating {VENV_DIR}")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)

    py = str(python)
    constraints = ["-c", "constraints.txt"]
    run([py, "-m", "pip", "install", "-r", "requirements.txt", *constraints])
    if not args.skip_torch:
        run([py, "-m", "pip", "install", "-r", "requirements-torch.txt", *constraints])
    run([py, "scripts/check_env.py", *(["--no-torch"] if args.skip_torch else [])])


if __name__ == "__main__":
    main()
