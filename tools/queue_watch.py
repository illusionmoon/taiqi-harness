#!/usr/bin/env python3
"""queue_watch: read-only scanner for taiqi-harness async queue.

Usage:
  python tools/queue_watch.py scan [--json] [--strict]

Exit codes:
  without --strict: 0 if no invalid tickets and dirctl passes, else 1
  with --strict:    1 if invalid tickets or dirctl fails; 10 if wakeup needed; 0 if idle
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import harness_lib as lib  # noqa: E402

REQUIRED_FIELDS = (
    "id",
    "project",
    "title",
    "status",
    "from",
    "tier",
    "created",
    "deadline",
    "check_interval",
    "deliver_to",
)
VALID_STATUSES = {"open", "assigned", "review"}
PLACEHOLDER_RE = re.compile(
    r"^(?:replace with verifiable condition\s*\d*|tbd|todo|none|n/a|\.\.\.)$",
    re.IGNORECASE,
)


def has_acceptance_criteria(body: str) -> bool:
    section = lib.markdown_section(body, r"^##\s*(?:Acceptance criteria|完成标准)\b.*$")
    if section is None:
        return False
    for raw in section.splitlines():
        line = raw.strip()
        if not line:
            continue
        cleaned = re.sub(r"^(?:[-*+]|\d+\.)\s*", "", line)
        cleaned = re.sub(r"^\[[ xX]\]\s*", "", cleaned).strip()
        if cleaned and not PLACEHOLDER_RE.match(cleaned):
            return True
    return False


def parse_deadline(raw: str) -> tuple[bool, bool, str | None]:
    now = datetime.datetime.now()
    s = raw.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            d = datetime.datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            return False, False, None
        return True, now.date() > d, s
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}", s):
        norm = re.sub(r"\s+", " ", s)
        try:
            dt = datetime.datetime.strptime(norm, "%Y-%m-%d %H:%M")
        except ValueError:
            return False, False, None
        return True, now > dt, norm
    return False, False, None


def run_dirctl(root: pathlib.Path) -> tuple[bool, list[str]]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(
        [sys.executable, str(root / "tools" / "dirctl.py"), "check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    output = (proc.stdout or "") + (proc.stderr or "")
    lines = [ln for ln in output.splitlines() if ln.strip()]
    return proc.returncode == 0, lines


def scan_queue(root: pathlib.Path | None = None) -> dict[str, Any]:
    base = root if root is not None else lib.ROOT
    reg_ids = {r["id"].strip() for r in lib.load_registry(base) if r.get("id")}
    dirctl_ok, dirctl_output = run_dirctl(base)
    open_dir = base / "queue" / "open"

    new_open: list[dict[str, Any]] = []
    awaiting_review: list[dict[str, Any]] = []
    overdue: list[dict[str, Any]] = []
    assigned_active: list[dict[str, Any]] = []
    invalid: list[dict[str, Any]] = []

    tickets = (
        sorted(
            p
            for p in open_dir.glob("*.md")
            if not p.name.startswith(".")
            and p.name.upper() not in ("README.MD", "TEMPLATE.MD")
        )
        if open_dir.is_dir()
        else []
    )

    for path in tickets:
        rel = path.relative_to(base).as_posix()
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        fm, body = lib.parse_frontmatter(text)
        errs: list[str] = []
        if fm is None:
            invalid.append({"file": rel, "errors": ["missing frontmatter (--- block)"]})
            continue
        for field in REQUIRED_FIELDS:
            if not fm.get(field):
                errs.append(f"missing required field: {field}")
        status = fm.get("status", "")
        if status and status not in VALID_STATUSES:
            errs.append(f"invalid status: {status} (expected open/assigned/review)")
        project = fm.get("project", "")
        if project and project not in reg_ids:
            errs.append(f"unknown project id: {project}")
        dl_raw = fm.get("deadline", "")
        is_overdue = False
        dl_norm: str | None = None
        if dl_raw:
            dl_valid, is_overdue, dl_norm = parse_deadline(dl_raw)
            if not dl_valid:
                errs.append(f"invalid deadline format: {dl_raw} (expected YYYY-MM-DD or YYYY-MM-DD HH:MM)")
        if not has_acceptance_criteria(body):
            errs.append("missing '## Acceptance criteria' section or concrete criterion")
        if errs:
            invalid.append({"file": rel, "id": fm.get("id", ""), "errors": errs})
            continue

        item: dict[str, Any] = {
            "file": rel,
            "id": fm["id"],
            "project": project,
            "title": fm["title"],
            "status": status,
            "from": fm["from"],
            "tier": fm["tier"],
            "assignee": fm.get("assignee", ""),
            "created": fm["created"],
            "deadline": dl_norm,
            "check_interval": fm["check_interval"],
            "deliver_to": fm["deliver_to"],
            "overdue": is_overdue,
        }
        if is_overdue:
            overdue.append(item)
        if status == "open":
            new_open.append(item)
        elif status == "review":
            awaiting_review.append(item)
        elif status == "assigned" and not is_overdue:
            assigned_active.append(item)

    needs_wakeup = bool(new_open or awaiting_review or overdue or invalid or not dirctl_ok)
    return {
        "needs_wakeup": needs_wakeup,
        "dirctl_ok": dirctl_ok,
        "dirctl_output": dirctl_output,
        "counts": {
            "new_open": len(new_open),
            "awaiting_review": len(awaiting_review),
            "overdue": len(overdue),
            "assigned_active": len(assigned_active),
            "invalid": len(invalid),
        },
        "new_open": new_open,
        "awaiting_review": awaiting_review,
        "overdue": overdue,
        "assigned_active": assigned_active,
        "invalid": invalid,
    }


def print_human(result: dict[str, Any]) -> None:
    c = result["counts"]
    print(f"dirctl: {'OK' if result['dirctl_ok'] else 'FAIL'}")
    for line in result["dirctl_output"]:
        print(f"  {line}")
    print(
        f"queue: open={c['new_open']} review={c['awaiting_review']} "
        f"overdue={c['overdue']} assigned_active={c['assigned_active']} invalid={c['invalid']}"
    )
    for label, key in (
        ("OPEN", "new_open"),
        ("REVIEW", "awaiting_review"),
        ("OVERDUE", "overdue"),
        ("ASSIGNED", "assigned_active"),
    ):
        for item in result[key]:
            print(
                f"  [{label}] {item['id']} ({item['project']}) "
                f"due={item['deadline']} {item['title']} -> {item['file']}"
            )
    for item in result["invalid"]:
        print(f"  [INVALID] {item['file']}: {'; '.join(item['errors'])}")
    print("WAKEUP" if result["needs_wakeup"] else "IDLE")


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Read-only queue scanner for taiqi-harness")
    sub = parser.add_subparsers(dest="command", required=True)
    p_scan = sub.add_parser("scan", help="Scan queue/open and run dirctl check")
    p_scan.add_argument("--json", action="store_true", help="Emit JSON output")
    p_scan.add_argument(
        "--strict",
        action="store_true",
        help="Return 0 when idle, 10 when wakeup needed, 1 on invalid ticket or dirctl failure",
    )
    args = parser.parse_args(argv)

    result = scan_queue()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result)

    has_error = bool(result["invalid"]) or not result["dirctl_ok"]
    if args.strict:
        if has_error:
            return 1
        return 10 if result["needs_wakeup"] else 0
    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main())
