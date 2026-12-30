# Entry Card Template

Place this YAML block near the top of every project's `AGENTS.md` so both humans and `tools/dirctl.py` can trace ownership, upstream rules, and task routing.

```yaml
---
id: project-id-lowercase-hyphen
parent: MAP.md
inbox: queue/open/
name: Human-readable project name
home: path/to/project
owner: current-responsible-seat
rules: path/to/project/AGENTS.md
knowledge: path/to/corpus-or-notes
acceptance: One-sentence objective acceptance criterion
status: Current status with YYYY-MM-DD date
relates_to: [related-project-id]
depends_on: [dependency-project-id]
supersedes: previous-entry-id-if-replacing
valid_from: YYYY-MM-DD
---
```

## Field Notes
- **`parent`**: Backlink to the top-level control plane (`MAP.md` / `AGENTS.md`). Lets any agent entering directly inside a project discover global rules and precedence.
- **`inbox`**: Unified async queue path (`queue/open/`). Agents delegate under-5-minute chores locally and submit async tasks, reviews, or lesson candidates here.
- **`valid_from` & `supersedes`**: Keep rule history intact by marking replaced entries expired instead of deleting them.
- **Markdown is truth**: Keep `registry/registry.tsv` aligned with project entry cards; run `python tools/dirctl.py check` after edits.
