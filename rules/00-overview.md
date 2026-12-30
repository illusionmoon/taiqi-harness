# Overview, Precedence, and Supersession

- **How to read rules (valid_from: 2026-12-30)**: Start from `MAP.md`, consult `AGENTS-INDEX.md`, then read every rule file matching the task. Read project `AGENTS.md` files for project-specific rules only.
- **Single source of truth (valid_from: 2026-12-30)**: Active calling rules live in `rules/` only. Do not maintain diverging copies in multiple folders or chat threads.
- **Conflict precedence (valid_from: 2026-12-30)**: Resolve rule conflicts in order: `constitution > call rules > corpus rules`. Lessons learned are informative context; calling rules are binding operational constraints; constitution-level rules override both.
- **Supersession format (valid_from: 2026-12-30)**: Never delete outdated rules. Strike out the old line with `expired, superseded by: <successor>, <YYYY-MM-DD>`, and add the replacement beside it. Agents act only on active lines.
  - ~~All rules are updated by overwriting the existing bullet in place.~~ expired, superseded by: Supersession format, 2026-12-30
- **Evidence over guessing (valid_from: 2026-12-30)**: Verify files, versions, statuses, and counts from concrete outputs. When something cannot be checked, write `unverified`.
