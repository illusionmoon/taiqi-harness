# MAP — Top-Level Entry Point

Start here before working on any project. This file holds pointers only; details live in linked files.

## Rules
- Rule index: [AGENTS-INDEX.md](./AGENTS-INDEX.md)
- Active rule files: `rules/` (single source of truth)
- Precedence: `constitution > call rules > corpus rules`
- Maintenance manual: [AGENTS.md](./AGENTS.md)

## Knowledge
Point this section to your separate corpus, lessons, or RAG repository so long-term domain notes stay decoupled from calling rules.

## Projects
Every project declares `parent` and `inbox` in its own `AGENTS.md`. `tools/dirctl.py check` verifies that every project in `registry/registry.tsv` appears below.

| Project | Home | Status |
|---|---|---|
| Demo game (`demo-game`) | `examples/projects/demo-game` | example |
| Demo site (`demo-site`) | `examples/projects/demo-site` | example |

## Owner decides
The human owner retains final say over:
- Direction and priorities
- Account logins and identity verification
- Spending, payments, and contracts
- External publishing, deletion, and irreversible changes
