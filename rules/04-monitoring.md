# Monitoring and Incident Escalation

- **Script-first monitoring (valid_from: 2026-12-30)**: Use deterministic scripts or hooks for routine polling, drift detection, and queue scanning. Wake an LLM only when exit codes indicate judgment or action is required.
- **Mechanism over repeated reminders (valid_from: 2026-12-30)**: When the same failure mode happens a third time, do not add another prose warning. Change the mechanism (automated check, gate, schema validation, or safer workflow).
- **Avoid alert fatigue (valid_from: 2026-12-30)**: Track ticket state cleanly (`open`, `assigned`, `review`) so healthy active tasks do not repeatedly trigger wakeup alerts before their deadline.
- **Lesson feedback loop (valid_from: 2026-12-30)**: Route candidate cross-project lessons through `queue/open/` with `tier: lesson-candidate` and concrete evidence paths so triage happens on a predictable cadence.
