from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_windows_installer_pins_validated_python_and_checks_dependencies() -> None:
    installer = (ROOT / "install_ecu_pro_tune.bat").read_text(encoding="utf-8")

    assert "py -3.11" in installer
    assert "python.exe -m pip check" in installer
    assert (
        "python.exe -m pip install -r requirements.txt "
        "-c requirements-win-py311.lock"
    ) in installer
    assert "requirements-toolchain-win-py311.lock" in installer
    assert ":venv_incompatible" in installer


def test_installer_never_installs_ffmpeg_without_user_confirmation() -> None:
    installer = (ROOT / "install_ecu_pro_tune.bat").read_text(encoding="utf-8")

    assert 'set "INSTALL_FFMPEG=N"' in installer
    assert 'if /I not "%INSTALL_FFMPEG%"=="S" goto :ffmpeg_skipped' in installer
    assert "winget install --id Gyan.FFmpeg.Shared" in installer


def test_windows_build_includes_runtime_data_and_collects_gui_resources() -> None:
    build_script = (ROOT / "build_exe.bat").read_text(encoding="utf-8")

    assert '--add-data "configs;configs"' in build_script
    assert '--add-data "maps;maps"' in build_script
    assert "--collect-all ttkbootstrap" in build_script
    assert "--collect-all matplotlib" in build_script
    assert "scripts\\generate_windows_version_info.py" in build_script
    assert "--version-file build\\windows_version_info.txt" in build_script
    assert r"dist\\ECUProTune\\ECUProTune.exe" in build_script
    assert (
        "python.exe -m pip install -r requirements-build.txt "
        "-c requirements-ci-win-py311.lock"
    ) in build_script
    assert "PyInstaller.__version__ == '6.22.3'" in build_script
    assert 'if exist dist rmdir /s /q dist' not in build_script
    assert 'if exist build rmdir /s /q build' not in build_script


def test_windows_test_launcher_installs_pinned_test_dependencies() -> None:
    test_script = (ROOT / "ecu_test.bat").read_text(encoding="utf-8")

    assert "sys.version_info[:2] == (3, 11)" in test_script
    assert "requirements-dev.txt" in test_script
    assert "requirements-ci-win-py311.lock" in test_script
    assert "python.exe -m pip check" in test_script
    assert "python.exe -m compileall -q src tests" in test_script
    assert "python.exe -m pytest -q tests" in test_script


def test_runtime_lock_pins_all_direct_runtime_dependencies() -> None:
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    runtime_lock = (ROOT / "requirements-win-py311.lock").read_text(encoding="utf-8")

    for package in ("ttkbootstrap", "matplotlib", "numpy", "playsound"):
        assert any(line.lower().startswith(f"{package.lower()}==") for line in runtime_lock.splitlines())
        assert any(line.lower().startswith(f"{package.lower()}") for line in requirements.splitlines())

    assert "ttkbootstrap>=2.2.7" in requirements
    assert "ttkbootstrap==2.2.7" in runtime_lock
    assert "pillow" not in requirements.lower()
    assert "pillow==13.0.0" in runtime_lock.lower()
    assert "pydub" not in requirements.lower()
    assert "pydub" not in runtime_lock.lower()
    assert "pytest" not in runtime_lock.lower()
    assert "pyinstaller" not in runtime_lock.lower()


def test_ci_lock_pins_test_and_packaging_tools() -> None:
    ci_lock = (ROOT / "requirements-ci-win-py311.lock").read_text(encoding="utf-8")
    toolchain_lock = (ROOT / "requirements-toolchain-win-py311.lock").read_text(encoding="utf-8")

    assert "pytest==9.2.0" in ci_lock
    assert "pyinstaller==6.22.3" in ci_lock
    assert "pip==26.3" in toolchain_lock
    assert "setuptools==84.2.1" in toolchain_lock
    assert "wheel==0.48.0" in toolchain_lock
