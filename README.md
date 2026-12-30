# taiqi-harness

A Git-backed control plane for multi-agent work: one map, one source of truth, rule precedence, supersession chains, drift linting, and a file-based task/review/lesson queue.

[中文文档](./README.zh-CN.md)

## Why
- Agents from different vendors and sessions do not share memory; instructions scattered across chats drift quickly.
- Rules copied into multiple folders diverge silently until agents follow contradictory guidance.
- Reusable lessons discovered inside one project stay trapped there instead of flowing upstream.
- Expensive reasoning models burn budget on routine chores when there is no lightweight routing queue.

## Core Concepts
- **Map (`MAP.md`)**: Top-level entry point linking rules, knowledge, projects, and human owner boundaries.
- **Registry (`registry/registry.tsv`)**: Single structured table of all maps and projects, cross-checked against `MAP.md`.
- **Entry Card (`registry/entry-card-template.md`)**: Standard metadata block for every project `AGENTS.md`, including `parent` (uplink to the control plane) and `inbox` (where to drop async tickets).
- **Rule Precedence**: When instructions conflict, resolve in strict order: `constitution > call rules > corpus rules`.
- **Supersession Chains**: Never delete old rules in place. Strike them out, mark `expired, superseded by: <successor>, <date>`, and add the replacement beside them so AI agents only follow active entries.
- **Queue Tiers (`queue/`)**: One Markdown file per async item in `queue/open/` with four tiers:
  - `cheap`: routine chores routed to low-cost worker seats.
  - `arch-review`: cross-session design or architecture reviews with replies written back to `deliver_to`.
  - `lesson-candidate`: potentially reusable lessons waiting for triage and promotion.
  - `decide`: items needing orchestrator or human-owner judgment.
- **Script-First Monitoring**: Deterministic scripts (`tools/dirctl.py`, `tools/queue_watch.py`) watch health, deadlines, and new tickets. The orchestrator LLM only wakes when exit codes signal work.

## Architecture

```mermaid
flowchart LR
    P["Project AGENTS.md\n(parent + inbox)"] --> M["MAP.md / AGENTS.md\n(Control Plane)"]
    M --> R["rules/\n(Single Source of Truth)"]
    P --> Q["queue/open/\n(cheap | arch-review |\nlesson-candidate | decide)"]
    Q --> W["tools/queue_watch.py\n+ tools/dirctl.py"]
    W -->|"exit 10 / 1\n(wakeup)"| O["Orchestrator\n(Assign + Verify)"]
    O -->|"artifact verified"| D["queue/done/"]
```

## 30-Second Quickstart
Requires Python 3.9+ (standard library only, zero external packages).

```bash
git clone <your-repo-url> taiqi-harness
cd taiqi-harness
python tools/dirctl.py check
python tools/queue_watch.py scan --strict
python -m unittest discover -s tests -v
```

To submit an async ticket:

```bash
cp queue/TEMPLATE.md queue/open/20261230-demo-game-check-assets.md
# Edit frontmatter and Acceptance criteria, then re-run:
python tools/queue_watch.py scan --strict
```

## Cron Example (Script-First Wakeup)
Run the watcher on a schedule and wake the orchestrator only on exit code `10` (actionable work) or `1` (lint/format error). Exit `0` means idle and costs zero LLM tokens.

```cron
*/15 * * * * cd /path/to/taiqi-harness && git pull --ff-only -q && python3 tools/queue_watch.py scan --strict --json
```

## Design Principles
1. **Markdown is truth**: TSV tables, indexes, and caches are derived views that can be checked or rebuilt.
2. **Zero runtime dependencies**: Both `dirctl.py` and `queue_watch.py` use only the Python standard library.
3. **Human stays on high-value boundaries**: Direction, logins, identity, spending, publishing, deletion, and irreversible actions always wait for human approval.
4. **Evidence closes work**: A worker saying "done" is not closure; the orchestrator inspects concrete artifacts before moving a ticket to `queue/done/`.

## Status
v0.1.0 starter release. Issues, ideas, and feedback are welcome.

## License
Licensed under the [Apache License 2.0](./LICENSE).
