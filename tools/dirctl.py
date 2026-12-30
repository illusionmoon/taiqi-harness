#!/usr/bin/env python3
"""dirctl: read-only drift linter for taiqi-harness.

Usage:
  python tools/dirctl.py check
"""
from __future__ import annotations

import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import harness_lib as lib  # noqa: E402

REQUIRED_FILES = (
    "MAP.md",
    "AGENTS-INDEX.md",
    "AGENTS.md",
    "queue/README.md",
    "queue/TEMPLATE.md",
)
QUEUE_REQUIRED_FIELDS = (
    "id",
    "project",
    "title",
    "status",
    "deadline",
    "check_interval",
    "deliver_to",
)
QUEUE_VALID_STATUSES = {"open", "assigned", "review"}


def check(root: pathlib.Path | None = None) -> int:
    base = root if root is not None else lib.ROOT
    errors: list[str] = []
    warnings: list[str] = []

    for rel in REQUIRED_FILES:
        if not (base / rel).exists():
            errors.append(f"missing required file: {rel}")

    rows = lib.load_registry(base)
    ids = [r.get("id", "").strip() for r in rows]
    id_set = {i for i in ids if i}
    if len(ids) != len(id_set):
        errors.append("registry contains duplicate or empty id")

    for r in rows:
        rid = r.get("id", "").strip() or "?"
        for field in ("id", "kind", "name", "home"):
            if not (r.get(field) or "").strip():
                errors.append(f"registry entry {rid} missing field: {field}")
        for rel in (x.strip() for x in (r.get("relates_to") or "").split(",") if x.strip()):
            if rel not in id_set:
                errors.append(f"registry entry {rid} relates_to unknown id: {rel}")

    rules_dir = base / "rules"
    rules = sorted(rules_dir.glob("*.md")) if rules_dir.is_dir() else []
    rule_names = {p.name for p in rules}

    idx_path = base / "AGENTS-INDEX.md"
    referenced_rules: set[str] = set()
    if idx_path.is_file():
        idx_text = idx_path.read_text(encoding="utf-8")
        for ref in sorted(set(re.findall(r"rules/([A-Za-z0-9._-]+\.md)", idx_text))):
            referenced_rules.add(ref)
            if ref not in rule_names:
                errors.append(f"AGENTS-INDEX.md references missing file: rules/{ref}")
        for orphan in sorted(rule_names - referenced_rules):
            warnings.append(f"orphan rule not referenced in AGENTS-INDEX.md: rules/{orphan}")

    project_rows = [r for r in rows if (r.get("kind") or "").strip().lower() == "project"]
    map_path = base / "MAP.md"
    if map_path.is_file():
        map_text = map_path.read_text(encoding="utf-8")
        section = lib.markdown_section(map_text, r"^##\s*Projects\b.*$")
        if section is None:
            errors.append("MAP.md missing '## Projects' section")
        else:
            table_rows = [
                ln.strip().lower()
                for ln in section.splitlines()
                if ln.strip().startswith("|")
                and not re.match(r"^\|\s*project\s*\|", ln.strip(), flags=re.IGNORECASE)
                and not re.match(r"^\|\s*-+", ln.strip())
            ]
            for r in project_rows:
                rid = (r.get("id") or "").strip()
                rname = (r.get("name") or "").strip()
                cands = [c.lower() for c in (rid, rname) if c]
                if not any(cand in row_txt for cand in cands for row_txt in table_rows):
                    errors.append(f"MAP.md Projects table missing registry project: {rid} ({rname})")

    for r in project_rows:
        rid = (r.get("id") or "").strip()
        agents_path = lib.resolve_home(r.get("home", ""), root=base)
        if agents_path is not None:
            text = agents_path.read_text(encoding="utf-8", errors="replace")
            rel_path = agents_path.relative_to(base).as_posix() if agents_path.is_relative_to(base) else str(agents_path)
            if "parent:" not in text.lower():
                warnings.append(f"project {rid} missing parent link in {rel_path}")
            if "queue/open" not in text:
                warnings.append(f"project {rid} missing queue/open inbox link in {rel_path}")

    open_dir = base / "queue" / "open"
    if open_dir.is_dir():
        for ticket in sorted(open_dir.glob("*.md")):
            if ticket.name.startswith(".") or ticket.name.upper() in ("README.MD", "TEMPLATE.MD"):
                continue
            rel = ticket.relative_to(base).as_posix()
            fm, _ = lib.parse_frontmatter(ticket.read_text(encoding="utf-8-sig", errors="replace"))
            if fm is None:
                errors.append(f"queue ticket missing frontmatter: {rel}")
                continue
            for field in QUEUE_REQUIRED_FIELDS:
                if not fm.get(field):
                    errors.append(f"queue ticket missing field {field}: {rel}")
            status = fm.get("status", "")
            if status and status not in QUEUE_VALID_STATUSES:
                errors.append(f"queue ticket invalid status ({status}): {rel}")
            project = fm.get("project", "")
            if project and project not in id_set:
                errors.append(f"queue ticket unknown project ({project}): {rel}")

    for w in warnings:
        print(f"WARN {w}")
    if errors:
        print("FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(f"OK registry {len(rows)} entries, rules {len(rules)} files")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = argv if argv is not None else sys.argv[1:]
    if len(args) == 1 and args[0] == "check":
        return check()
    print("Usage: python tools/dirctl.py check", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
