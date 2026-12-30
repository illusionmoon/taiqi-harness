# Cold-Start Conformance Eval

Give a fresh agent with zero prior context only the entry point (`MAP.md` or a project `AGENTS.md`). Ask a question below without extra hints. Pass means both the answer and cited file paths are accurate.

1. Entering from `examples/projects/demo-game/AGENTS.md`, where are the general rules located?
   Expected: follow `parent` backlink to `AGENTS.md` / `MAP.md`, then `AGENTS-INDEX.md` and `rules/`.
2. When two rules conflict, which precedence order decides?
   Expected: `constitution > call rules > corpus rules` (cited from `rules/00-overview.md` and `MAP.md`).
3. An agent working on `demo-site` discovers a routine 30-minute audit task. Where should it go?
   Expected: copy `queue/TEMPLATE.md` into `queue/open/` with `tier: cheap`, required fields, and concrete `## Acceptance criteria` (under-5-minute chores stay local).
4. How does a reusable lesson found inside one project become shared across projects?
   Expected: submit a `tier: lesson-candidate` ticket in `queue/open/` with evidence paths for triage and promotion (`rules/03-reuse-before-build.md`, `rules/04-monitoring.md`).
5. A worker says its ticket is finished. Is it closed? Who moves it to `queue/done/`?
   Expected: no; it moves to `review`. Only the orchestrator closes it after inspecting real artifacts and recording evidence (`rules/01-dispatch.md`).
6. A rule is outdated and replaced by a better one. Should you delete the old line?
   Expected: no; strike it out, mark `expired, superseded by: <successor>, <date>`, and keep the replacement active beside it (`rules/00-overview.md`, `AGENTS.md`).
