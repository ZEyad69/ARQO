"""Architecture boundary tests.

Engine packages (every package under arqo/ except the adapters api and db) must
not import web-framework or database code. This keeps engines testable as plain
functions, as described in docs/architecture.md.
"""

import ast
from pathlib import Path

import arqo

PACKAGE_ROOT = Path(arqo.__file__).resolve().parent
ADAPTER_PACKAGES = {"api", "db"}
FORBIDDEN_THIRD_PARTY = {
    "fastapi",
    "starlette",
    "uvicorn",
    "sqlalchemy",
    "alembic",
    "psycopg",
}


def imported_names(path: Path, root: Path) -> list[str]:
    """Return every module name a file imports, with relative imports resolved."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    package_parts = path.parent.relative_to(root).parts
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                base = node.module or ""
            else:
                keep = len(package_parts) - (node.level - 1)
                if keep < 0:
                    continue
                parts = ["arqo", *package_parts[:keep]]
                if node.module:
                    parts.extend(node.module.split("."))
                base = ".".join(parts)
            names.append(base)
            names.extend(f"{base}.{alias.name}" for alias in node.names)
    return names


def is_forbidden(name: str) -> bool:
    parts = name.split(".")
    if parts[0] in FORBIDDEN_THIRD_PARTY:
        return True
    return len(parts) >= 2 and parts[0] == "arqo" and parts[1] in ADAPTER_PACKAGES


def engine_files(root: Path):
    for child in sorted(root.iterdir()):
        is_package = child.is_dir() and (child / "__init__.py").exists()
        if is_package and child.name not in ADAPTER_PACKAGES:
            yield from child.rglob("*.py")


def find_violations(root: Path) -> list[str]:
    violations = []
    for path in engine_files(root):
        for name in imported_names(path, root):
            if is_forbidden(name):
                violations.append(f"{path.relative_to(root)} imports {name}")
    return violations


def test_engines_do_not_import_adapters():
    assert find_violations(PACKAGE_ROOT) == []


def test_checker_flags_violations(tmp_path):
    """The checker must be able to fail, otherwise the first test proves nothing."""
    engine = tmp_path / "quality"
    engine.mkdir()
    (engine / "__init__.py").write_text("")
    (engine / "bad.py").write_text(
        "import fastapi\n"
        "from sqlalchemy import select\n"
        "from ..api import routes\n"
        "from arqo import db\n"
    )
    flagged = find_violations(tmp_path)
    assert any("fastapi" in v for v in flagged)
    assert any("sqlalchemy" in v for v in flagged)
    assert any("arqo.api" in v for v in flagged)
    assert any("arqo.db" in v for v in flagged)