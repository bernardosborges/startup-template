"""Claude Code hook: save each approved plan into docs/plans/.

Runs on PostToolUse for ExitPlanMode, which only fires when a plan is
approved. Claude Code keeps plans in ~/.claude/plans/ and ignores the
project-level plansDirectory setting, so this copies them into the repo.
"""

import json
import os
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path


def _slug(plan: str) -> str:
    lines = plan.strip().splitlines()
    first_line = lines[0] if lines else "plan"
    title = re.sub(r"^#+\s*(plan:\s*)?", "", first_line, flags=re.IGNORECASE)
    ascii_title = (
        unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    )
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")
    return slug[:60].rstrip("-") or "plan"


def main() -> None:
    payload = json.load(sys.stdin)
    plan = payload.get("tool_response", {}).get("plan", "")
    if not plan:
        return

    project_dir = Path(os.environ.get("CLAUDE_PROJECT_DIR", payload.get("cwd", ".")))
    plans_dir = project_dir / "docs" / "plans"
    plans_dir.mkdir(parents=True, exist_ok=True)

    stem = f"{datetime.now().astimezone():%Y-%m-%d-%H%M}-{_slug(plan)}"
    target = plans_dir / f"{stem}.md"
    counter = 2
    while target.exists():
        target = plans_dir / f"{stem}-{counter}.md"
        counter += 1
    target.write_text(plan)

    relative = target.relative_to(project_dir)
    message = (
        f"The approved plan was saved to {relative}. If this plan is a ROADMAP "
        "step, rename it to NN-<slug>.md to match its row, fill the header from "
        "docs/plans/_template.md and set the row to 'em andamento'. "
        "Otherwise, leave it as is."
    )
    output = {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": message,
        }
    }
    print(json.dumps(output))


if __name__ == "__main__":
    main()
