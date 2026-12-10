# Dependency management and Windows reproducibility

## Supported locked environment

The checked-in version constraints target **64-bit Windows, CPython 3.11**. The versions were transcribed from the successful Windows CI run #269 on 2026-12-08, including the resolved transitive dependencies and the build tools actually used by that run. CI must continue to verify the constraints on a clean Windows runner.

The Python patch release is intentionally requested as `3.11` by `actions/setup-python`, rather than freezing the runner to the historical 3.11.9 patch. Security patch updates should remain possible; the dependency constraints do not claim to freeze the interpreter or the hosted Windows image.

## Dependency usage audit

The application source imports `ttkbootstrap`, `matplotlib` and `playsound` directly. `numpy` is retained as an explicit compatibility pin for the Matplotlib numerical stack. Tkinter is part of the Python standard library.

`Pillow` has no direct application import, but a clean installation of the pinned GUI dependency set resolves it transitively; it therefore remains pinned in the runtime constraints. `pydub` had no corresponding import or functional use in the current application or test source and was not installed by the clean locked environment, so it was removed from the runtime requirements. Reintroduce it only with a code path and test that actually needs it.

## Files and responsibilities

- `requirements.txt`: direct application/runtime dependency ranges.
- `requirements-win-py311.lock`: exact runtime package versions and their transitive runtime constraints for Windows CPython 3.11 x64.
- `requirements-dev.txt`: test-only dependencies, currently pytest.
- `requirements-build.txt`: Windows packaging dependency declaration, currently PyInstaller.
- `requirements-ci-win-py311.lock`: exact additional versions for test and packaging dependencies, including their transitive dependencies.
- `requirements-toolchain-win-py311.lock`: exact pip, setuptools and wheel versions used to bootstrap the environment.

The installer installs `requirements.txt` with `requirements-win-py311.lock` as a constraints file. The CI installs the development and build inputs with `requirements-ci-win-py311.lock`. The local build script uses the same build inputs and CI constraints. This keeps pytest and PyInstaller out of a normal runtime installation.

## Installation and build

Runtime installation on Windows:

```powershell
python -m pip install --upgrade -r requirements-toolchain-win-py311.lock
python -m pip install -r requirements.txt -c requirements-win-py311.lock
python -m pip check
```

Full test/build environment:

```powershell
python -m pip install --upgrade -r requirements-toolchain-win-py311.lock
python -m pip install -r requirements-dev.txt -r requirements-build.txt -c requirements-ci-win-py311.lock
python -m pip check
python -m pytest -q
```

## Controlled update procedure

1. Change direct dependency ranges in `requirements.txt` only when there is a concrete compatibility or security reason.
2. Update the runtime pins in `requirements-win-py311.lock` and the test/build pins in `requirements-ci-win-py311.lock` together. Update bootstrap pins separately in `requirements-toolchain-win-py311.lock`.
3. Run the installer smoke, full tests, PyInstaller build, packaged startup and release ZIP verification on Windows CPython 3.11.
4. Run `pip check` and the dependency vulnerability audit against both the declared runtime requirements and the pinned CI/build set. Review advisories before changing versions.
5. Record the exact CI run, Python version, resolved versions and test/build outcome in the PR. Do not silently regenerate pins in a normal feature change.

## Security and reproducibility limits

These files pin package **versions**, including transitive dependencies, but do not yet include wheel/sdist hashes. They therefore improve repeatability and prevent unreviewed version drift, but they are not a cryptographic, hash-verified lock. They also do not freeze the Python patch release, Windows hosted image, compiler/toolchain image, or external services. A future hash-lock phase should generate and validate hashes for all supported Windows artifacts before enabling `--require-hashes`.

The current CI vulnerability audit in PR #25 audits `requirements.txt` as declared runtime dependencies. The pinned build/test set must also be included in the security-audit policy before release readiness is claimed. No version pin or successful `pip-audit` run is a guarantee of zero vulnerabilities.
