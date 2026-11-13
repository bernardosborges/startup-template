"""Rename this project after creating a repo from the template.

Usage, from the repo root:
    python3 scripts/init_project.py my-new-app

Reads the current name from package.json, so it also works for a second rename.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]{1,38}[a-z0-9]$")


def _replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if old not in text:
        sys.exit(f"Expected {old!r} in {path.relative_to(ROOT)}, but it isn't there.")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/init_project.py <new-name>")
    new = sys.argv[1]
    if not NAME_PATTERN.match(new):
        sys.exit("Use 3-40 lowercase letters, digits and hyphens, e.g. my-new-app.")

    package_json = ROOT / "package.json"
    old = json.loads(package_json.read_text(encoding="utf-8"))["name"]
    if old == new:
        sys.exit(f"The project is already named {new!r}.")

    _replace_once(package_json, f'"name": "{old}"', f'"name": "{new}"')
    _replace_once(
        ROOT / "supabase" / "config.toml",
        f'project_id = "{old}"',
        f'project_id = "{new}"',
    )
    _replace_once(ROOT / "README.md", f"# {old}\n", f"# {new}\n")

    # The lockfile stores the name too; regenerate it instead of editing it by hand
    subprocess.run(["npm", "install", "--package-lock-only"], cwd=ROOT, check=True)

    print(f"Renamed {old!r} to {new!r}. Next:")
    print("  1. Fill in docs/SPEC.md and the Project section of CLAUDE.md.")
    print("  2. Follow 'Getting started' in README.md.")
    print(f"  3. Review with `git diff` and commit: chore: rename project to {new}")


if __name__ == "__main__":
    main()
