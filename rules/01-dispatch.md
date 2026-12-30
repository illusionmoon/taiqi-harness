# Dispatch and Task Closure

- **Orchestrator-workers pattern (valid_from: 2026-12-30)**: Use stronger reasoning models for planning, routing, and review. Route bounded, well-specified execution tasks to lower-cost worker seats.
- **Two-tier chore routing (valid_from: 2026-12-30)**: Delegate tasks under 5 minutes locally inside the current session to a cheaper model. File async, batchable, or cross-project tasks into `queue/open/` using `queue/TEMPLATE.md`.
- **Required dispatch kit (valid_from: 2026-12-30)**: Every delegated ticket must state an objective goal, input paths, concrete acceptance criteria, evidence output location (`deliver_to`), check interval (`check_interval`), and deadline (`deadline`). Reject vague tickets before dispatch.
- **Worker self-report does not close a task (valid_from: 2026-12-30)**: A worker reporting "done" moves the ticket to `review`, not `done`. Closure requires the orchestrator to inspect concrete artifacts, record evidence in the ticket, and move it to `queue/done/`.
- **Single-file cross-session review (valid_from: 2026-12-30)**: When agents in separate sessions or tools need design feedback, submit a `tier: arch-review` ticket pointing to the proposal file and a `deliver_to` reply path.
