from __future__ import annotations

from pathlib import Path

import pytest

from scripts import check_dependency_reconciliation as checker


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_reconcile_accepts_requirement_ranges_satisfied_by_exact_lock(tmp_path):
    requirements = _write(
        tmp_path / "requirements.txt",
        "matplotlib>=3.8,<3.10\nnumpy==1.26.4\n",
    )
    lock = _write(
        tmp_path / "runtime.lock",
        "matplotlib==3.9.4\nnumpy==1.26.4\n",
    )

    assert checker.reconcile([requirements], [lock]) == []


def test_reconcile_reports_requirement_outside_locked_version(tmp_path):
    requirements = _write(tmp_path / "requirements.txt", "matplotlib>=3.11.2,<3.12\n")
    lock = _write(tmp_path / "runtime.lock", "matplotlib==3.9.4\n")

    errors = checker.reconcile([requirements], [lock])

    assert len(errors) == 1
    assert "matplotlib lock pin 3.9.4" in errors[0]
    assert "does not satisfy" in errors[0]


def test_reconcile_reports_missing_lock_pin(tmp_path):
    requirements = _write(tmp_path / "requirements.txt", "numpy==2.5.5\n")
    lock = _write(tmp_path / "runtime.lock", "matplotlib==3.9.4\n")

    errors = checker.reconcile([requirements], [lock])

    assert errors == ["numpy is required (numpy==2.5.5) but has no lock pin"]


def test_reconcile_detects_conflicting_pins_across_lock_files(tmp_path):
    requirements = _write(tmp_path / "requirements.txt", "numpy==1.26.4\n")
    runtime = _write(tmp_path / "runtime.lock", "numpy==1.26.4\n")
    ci = _write(tmp_path / "ci.lock", "numpy==2.0.0\n")

    with pytest.raises(checker.ReconciliationError, match="Conflicting lock pins"):
        checker.reconcile([requirements], [runtime, ci])


def test_reconcile_follows_requirement_and_constraint_includes(tmp_path, monkeypatch):
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    requirements = _write(tmp_path / "requirements.txt", "-r requirements-base.txt\n")
    _write(tmp_path / "requirements-base.txt", "playsound==1.2.2\n")
    lock = _write(tmp_path / "ci.lock", "-c runtime.lock\npytest==9.2.0\n")
    _write(tmp_path / "runtime.lock", "playsound==1.2.2\n")

    assert checker.reconcile([requirements], [lock]) == []


def test_reconcile_evaluates_markers_for_windows_python_311(tmp_path):
    requirements = _write(
        tmp_path / "requirements.txt",
        'colorama==0.4.6; sys_platform == "win32"\n'
        'uvloop==0.21.0; sys_platform == "linux"\n',
    )
    lock = _write(tmp_path / "runtime.lock", "colorama==0.4.6\n")

    assert checker.reconcile([requirements], [lock]) == []


def test_reconcile_rejects_direct_url_requirements(tmp_path):
    requirements = _write(
        tmp_path / "requirements.txt",
        "example @ https://example.invalid/example.whl\n",
    )
    lock = _write(tmp_path / "runtime.lock", "example==1.0.0\n")

    with pytest.raises(checker.ReconciliationError, match="Direct URL requirement"):
        checker.reconcile([requirements], [lock])
