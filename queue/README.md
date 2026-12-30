# queue — Unified Async Queue

One Markdown file per ticket. Git keeps the history; deterministic scripts handle scanning so orchestrator LLMs only wake when action is required.

## Two-Tier Routing
- **Under 5 minutes**: delegate locally inside the current session to a cheaper model. Do not file a ticket when handoff overhead exceeds execution time.
- **Async / cross-project / review / lessons**: copy `TEMPLATE.md` to `queue/open/<id>.md`, fill every required field, and commit/push.

## Directories
- `queue/open/`: active tickets (`open`, `assigned`, `review`).
- `queue/done/`: verified closed or cancelled tickets (kept for audit history).
- `queue/TEMPLATE.md`: ticket template.

## Tiers (`tier` field)
- `cheap`: routine chores assigned to low-cost worker seats.
- `arch-review`: cross-session design or architecture reviews; reply written to `deliver_to`.
- `lesson-candidate`: potentially reusable cross-project lessons with concrete evidence paths.
- `decide`: items requiring orchestrator or human-owner decisions.

## Status Lifecycle
`open` (waiting for assignment) -> `assigned` (in progress) -> `review` (worker submitted evidence, awaiting verification) -> `done` / `cancelled` (moved to `queue/done/`).

A worker reporting completion moves a ticket to `review`, not `done`. Only after inspecting real artifacts and completing the verification record should the orchestrator close it.

## Validation Gates
- Required frontmatter fields: `id`, `project` (must exist in `registry/registry.tsv`), `title`, `status`, `from`, `tier`, `created`, `deadline` (`YYYY-MM-DD` or `YYYY-MM-DD HH:MM`), `check_interval`, `deliver_to`.
- Required body section: `## Acceptance criteria` with at least one concrete, non-placeholder criterion.
- Run `python tools/dirctl.py check` for baseline checks and `python tools/queue_watch.py scan --strict` for full validation and wakeup codes.
