"""Shared stdlib-only helpers for taiqi-harness tools."""
from __future__ import annotations

import csv
import pathlib
import re
from typing import Optional

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_registry(root: Optional[pathlib.Path] = None) -> list[dict[str, str]]:
    base = root if root is not None else ROOT
    reg = base / "registry" / "registry.tsv"
    if not reg.exists():
        return []
    with reg.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def parse_frontmatter(text: str) -> tuple[Optional[dict[str, str]], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None, text
    data: dict[str, str] = {}
    for raw in lines[1:end_idx]:
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1].strip()
        data[key] = val
    body = "\n".join(lines[end_idx + 1 :])
    return data, body


def resolve_home(home: str, root: Optional[pathlib.Path] = None) -> Optional[pathlib.Path]:
    """Return the AGENTS.md (or markdown) path for a registry home, if it exists."""
    raw = (home or "").strip()
    if not raw or raw == "-":
        return None
    base = root if root is not None else ROOT
    p = pathlib.Path(raw)
    if not p.is_absolute():
        p = base / p
    if p.suffix.lower() == ".md":
        return p if p.is_file() else None
    candidate = p / "AGENTS.md"
    return candidate if candidate.is_file() else None


def markdown_section(text: str, heading_regex: str) -> Optional[str]:
    match = re.search(heading_regex, text, flags=re.MULTILINE | re.IGNORECASE)
    if not match:
        return None
    rest = text[match.end() :]
    next_h = re.search(r"^##\s+", rest, flags=re.MULTILINE)
    return rest[: next_h.start()] if next_h else rest
