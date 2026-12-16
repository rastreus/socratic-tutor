"""CLI: python -m tutor_check <workspace> [--json]

Exit status: 0 when the workspace has no violations, 1 otherwise,
2 for usage errors.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .validate import validate_workspace


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    as_json = "--json" in argv
    if len(args) != 1:
        print("usage: python -m tutor_check <workspace> [--json]", file=sys.stderr)
        return 2
    ws = Path(args[0])
    if not ws.is_dir():
        print(f"error: {ws} is not a directory", file=sys.stderr)
        return 2
    report = validate_workspace(ws)
    if as_json:
        print(
            json.dumps(
                {
                    "workspace": str(ws),
                    "ok": report.ok,
                    "has_event_log": report.has_event_log,
                    "violations": [
                        {"law": v.law, "line": v.line, "message": v.message}
                        for v in report.violations
                    ],
                    "warnings": report.warnings,
                    "state": report.summary(),
                },
                indent=2,
            )
        )
    else:
        print(report.render())
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
