"""Zero-dependency AST syntax and 100-character line-length lint checker."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = ("src", "tests", "tools", "experiments")
MAX_LEN = 100
LONG_LINE_ALLOWLIST = {"tools/render_diagrams.py", "tools/build_explorer.py"}


def main() -> int:
    violations: list[str] = []
    file_count = 0
    for folder in SCAN_DIRS:
        base = ROOT / folder
        if not base.exists():
            continue
        for py_file in sorted(base.rglob("*.py")):
            file_count += 1
            rel = str(py_file.relative_to(ROOT))
            text = py_file.read_text(encoding="utf-8")
            try:
                ast.parse(text, filename=rel)
            except SyntaxError as exc:
                violations.append(f"{rel}:{exc.lineno}: syntax error: {exc.msg}")
            if rel in LONG_LINE_ALLOWLIST:
                continue
            for idx, line in enumerate(text.splitlines(), 1):
                if len(line) > MAX_LEN:
                    violations.append(f"{rel}:{idx}: line exceeds {MAX_LEN} chars ({len(line)})")

    if violations:
        for item in violations:
            print(item)
        print(f"FAIL: {len(violations)} lint violation(s) across {file_count} files.")
        return 1
    print(f"PASS: lint clean across {file_count} Python files (<= {MAX_LEN} chars).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
