"""Fail-fast validation that direct requirements agree with the Windows CPython 3.11 locks.

This check deliberately does not resolve or rewrite dependencies. A dependency update
must be resolved and tested on the supported Windows interpreter before its lock is
committed.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

from pip._vendor.packaging.requirements import Requirement
from pip._vendor.packaging.utils import canonicalize_name
from pip._vendor.packaging.version import Version


ROOT = Path(__file__).resolve().parents[1]
WINDOWS_PY311_ENV = {
    "implementation_name": "cpython",
    "implementation_version": "3.11.0",
    "os_name": "nt",
    "platform_machine": "AMD64",
    "platform_python_implementation": "CPython",
    "platform_release": "",
    "platform_system": "Windows",
    "platform_version": "",
    "python_full_version": "3.11.0",
    "python_version": "3.11",
    "sys_platform": "win32",
}

DEFAULT_REQUIREMENTS = (
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-build.txt",
)
DEFAULT_LOCKS = (
    "requirements-win-py311.lock",
    "requirements-ci-win-py311.lock",
    "requirements-toolchain-win-py311.lock",
)
PIN_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s;]+)(?:\s*;.*)?$")


class ReconciliationError(Exception):
    """Raised when requirement declarations and lock pins disagree."""


def _read_lines(path: Path) -> Iterable[str]:
    if not path.is_file():
        raise ReconciliationError(f"Required dependency file is missing: {path}")
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if line:
            yield line


def _resolve_file(reference: str, parent: Path) -> Path:
    candidate = (parent / reference).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ReconciliationError(
            f"Dependency include escapes the repository: {reference}"
        ) from exc
    return candidate


def _load_requirements(paths: Iterable[Path]) -> dict[str, list[Requirement]]:
    found: dict[str, list[Requirement]] = {}
    visited: set[Path] = set()

    def visit(path: Path) -> None:
        path = path.resolve()
        if path in visited:
            return
        visited.add(path)
        for line in _read_lines(path):
            if line.startswith(("-r ", "--requirement ")):
                visit(_resolve_file(line.split(maxsplit=1)[1], path.parent))
                continue
            if line.startswith(("-c ", "--constraint ")):
                # Constraint files are validated independently as lock inputs.
                continue
            if line.startswith(("-e ", "--editable ")):
                raise ReconciliationError(
                    f"Editable requirements are not supported by this lock check: "
                    f"{path}: {line}"
                )
            try:
                requirement = Requirement(line)
            except Exception as exc:
                raise ReconciliationError(
                    f"Cannot parse requirement in {path}: {line!r}: {exc}"
                ) from exc
            if requirement.url:
                raise ReconciliationError(
                    f"Direct URL requirement needs an explicit lock policy: "
                    f"{path}: {line}"
                )
            if requirement.marker and not requirement.marker.evaluate(
                environment=WINDOWS_PY311_ENV
            ):
                continue
            key = canonicalize_name(requirement.name)
            found.setdefault(key, []).append(requirement)

    for item in paths:
        visit(item)
    return found


def _load_locks(paths: Iterable[Path]) -> dict[str, str]:
    pins: dict[str, str] = {}
    visited: set[Path] = set()

    def visit(path: Path) -> None:
        path = path.resolve()
        if path in visited:
            return
        visited.add(path)
        for line in _read_lines(path):
            if line.startswith(("-c ", "--constraint ")):
                visit(_resolve_file(line.split(maxsplit=1)[1], path.parent))
                continue
            match = PIN_RE.fullmatch(line)
            if not match:
                raise ReconciliationError(
                    f"Lock entry must be an exact name==version pin: {path}: {line}"
                )
            name = canonicalize_name(match.group(1))
            version = str(Version(match.group(2)))
            previous = pins.get(name)
            if previous is not None and previous != version:
                raise ReconciliationError(
                    f"Conflicting lock pins for {name}: {previous} and {version}"
                )
            pins[name] = version

    for item in paths:
        visit(item)
    return pins


def reconcile(requirement_paths: Iterable[Path], lock_paths: Iterable[Path]) -> list[str]:
    requirements = _load_requirements(requirement_paths)
    pins = _load_locks(lock_paths)
    errors: list[str] = []

    for name in sorted(requirements):
        locked = pins.get(name)
        if locked is None:
            sources = ", ".join(
                sorted({str(req) for req in requirements[name]})
            )
            errors.append(f"{name} is required ({sources}) but has no lock pin")
            continue
        version = Version(locked)
        for requirement in requirements[name]:
            if requirement.specifier and not requirement.specifier.contains(
                version, prereleases=True
            ):
                errors.append(
                    f"{name} lock pin {locked} does not satisfy "
                    f"declared requirement {requirement}"
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--requirements",
        nargs="+",
        default=list(DEFAULT_REQUIREMENTS),
        help="Requirement files to reconcile (repository-relative).",
    )
    parser.add_argument(
        "--locks",
        nargs="+",
        default=list(DEFAULT_LOCKS),
        help="Exact lock files to reconcile (repository-relative).",
    )
    args = parser.parse_args()

    try:
        errors = reconcile(
            [ROOT / item for item in args.requirements],
            [ROOT / item for item in args.locks],
        )
    except (OSError, ReconciliationError, ValueError) as exc:
        print(f"DEPENDENCY RECONCILIATION FAILED: {exc}", file=sys.stderr)
        return 1

    if errors:
        print("DEPENDENCY RECONCILIATION FAILED:")
        for error in errors:
            print(f"- {error}")
        print(
            "Resolve the dependency set on Windows CPython 3.11, update the "
            "corresponding lock files, and rerun this check. No constraints "
            "are bypassed or rewritten automatically."
        )
        return 1

    print(
        "Dependency reconciliation passed: direct runtime, test and build "
        "requirements are satisfied by the Windows CPython 3.11 lock set."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
