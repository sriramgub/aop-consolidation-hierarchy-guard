"""Zero-dependency repository hygiene, CSS path, and dual-publish verification gate."""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
TEXT_EXTS = {
    ".py", ".md", ".json", ".sql", ".yml", ".yaml",
    ".sh", ".bat", ".toml", ".html", ".css",
}
SKIP_DIRS = {".git", "__pycache__", ".venv", "build", "dist"}
CSS_URL_RE = re.compile(r'url\(["\']?([^"\')]+)["\']?\)')


def main() -> int:
    errors: list[str] = []

    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_EXTS:
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        if "\u2014" in content:
            errors.append(f"Em dash found in {path.relative_to(ROOT)}")

    readme = ROOT / "README.md"
    if readme.exists():
        top_lines = "\n".join(readme.read_text(encoding="utf-8").splitlines()[:35])
        if re.search(r"#[0-9A-Fa-f]{6}\b", top_lines):
            errors.append("Hex color code found in top 35 lines of README.md")

    wf = ROOT / ".github" / "workflows" / "ci.yml"
    if not wf.exists():
        errors.append("Missing .github/workflows/ci.yml")
    elif yaml is not None:
        try:
            parsed = yaml.safe_load(wf.read_text(encoding="utf-8"))
            if not isinstance(parsed, dict) or "jobs" not in parsed:
                errors.append("ci.yml missing jobs key")
        except yaml.YAMLError as exc:
            errors.append(f"Invalid YAML in ci.yml: {exc}")

    for req in (
        "index.html",
        "styles.css",
        ".nojekyll",
        "docs/index.html",
        "docs/styles.css",
        "docs/.nojekyll",
        "docs/bg-sage-silk.jpg",
        "docs/banner.svg",
        "docs/architecture.svg",
        "assets/social-preview.png",
        "verify.bat",
    ):
        if not (ROOT / req).exists():
            errors.append(f"Missing required artifact: {req}")

    for css_rel in ("styles.css", "docs/styles.css"):
        cp = ROOT / css_rel
        if not cp.exists():
            continue
        css_text = cp.read_text(encoding="utf-8")
        if "--wallpaper-url" in css_text:
            errors.append(f"Forbidden --wallpaper-url indirection in {css_rel}")
        for match in CSS_URL_RE.finditer(css_text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "data:")):
                continue
            if not (cp.parent / target).resolve().exists():
                errors.append(f"Broken CSS url('{target}') in {css_rel}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        return 1

    print("PASS: repository hygiene, zero-em-dash, CSS paths, and dual-publish checks succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
