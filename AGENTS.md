# AGENTS.md — Control Plane Maintenance Manual

Any AI agent or human maintainer can maintain this repository by following these rules.

## Workflow
1. Read `MAP.md` first, then `AGENTS-INDEX.md` and the specific rule files relevant to your task.
2. Markdown is truth. `registry/registry.tsv` and generated indexes are derived views that must stay aligned with Markdown.
3. After any edit, run `python tools/dirctl.py check` (and `python tools/queue_watch.py scan` when touching `queue/`). Commit only when green.
4. Write commit messages that state: who changed it, why, and what it supersedes.
5. Never delete outdated rules. Strike out the old text, mark it `expired, superseded by: <successor>, <YYYY-MM-DD>`, and add the active entry beside it. Agents obey active entries only.
6. Mark unknown facts as `unverified`. Never guess numbers, dates, links, licenses, or command outputs.
7. Stop and ask the human owner before anything involving money, accounts, logins, publishing, deletion, or irreversible changes.
8. Decide technical trade-offs from evidence rather than bouncing routine engineering choices back to the human owner.

## Chores and Routing
- **Under 5 minutes**: delegate locally inside the current session to a cheaper model or sub-agent.
- **Async / cross-project / review / lesson candidates**: copy `queue/TEMPLATE.md` into `queue/open/<id>.md`, fill all required fields and acceptance criteria, and commit/push. `tools/queue_watch.py` wakes the orchestrator when work is ready.

## Repository Structure
- `MAP.md`: top-level navigation map (pointers only).
- `AGENTS-INDEX.md`: index from work type to `rules/*.md`.
- `rules/`: active generic calling rules (single source of truth).
- `registry/`: structured project table (`registry.tsv`) and `entry-card-template.md`.
- `queue/`: file-based async queue (`open/`, `done/`, `TEMPLATE.md`, `README.md`).
- `eval/`: cold-start conformance questions (`questions.md`).
- `tools/`: read-only checks (`dirctl.py`, `queue_watch.py`, `harness_lib.py`).
- `examples/`: sample projects demonstrating `parent` and `inbox` links.
