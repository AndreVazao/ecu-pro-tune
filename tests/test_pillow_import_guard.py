from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_application_code_does_not_import_pillow_or_imagemath():
    """Keep Pillow/ImageMath out of application code until the CVE is patched."""
    application_files = list((ROOT / "src").rglob("*.py"))
    application_files.extend(
        path for path in ROOT.glob("*.py") if path.name != Path(__file__).name
    )

    forbidden_imports: list[str] = []
    for path in application_files:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, UnicodeDecodeError, SyntaxError) as exc:
            raise AssertionError(f"Could not inspect application source {path}: {exc}") from exc

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "PIL" or alias.name.startswith("PIL."):
                        forbidden_imports.append(f"{path.relative_to(ROOT)}:{node.lineno}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module == "PIL" or module.startswith("PIL."):
                    forbidden_imports.append(f"{path.relative_to(ROOT)}:{node.lineno}")

    assert not forbidden_imports, (
        "Application code must not import Pillow/PIL or ImageMath while "
        "CVE-2026-137940 is temporarily excepted: "
        + ", ".join(forbidden_imports)
    )
