# Changelog

## 0.1.0 - 2026-12-30
Initial release:
- Control plane map (`MAP.md`), maintenance manual (`AGENTS.md`), rule index (`AGENTS-INDEX.md`), and five generic starter rules (`rules/`).
- Registry table (`registry/registry.tsv`) and entry card template (`registry/entry-card-template.md`) with `parent`, `inbox`, `valid_from`, and `supersedes`.
- File-based async queue (`queue/`) supporting `cheap`, `arch-review`, `lesson-candidate`, and `decide` tiers.
- Zero-dependency Python standard library tools (`tools/dirctl.py`, `tools/queue_watch.py`, `tools/harness_lib.py`).
- Cross-platform unit tests (`tests/`), cold-start eval questions (`eval/questions.md`), and example projects (`examples/projects/`).
