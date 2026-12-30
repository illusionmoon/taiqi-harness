# Acceptance and Verification Reporting

- **Bind acceptance to user-visible outcomes (valid_from: 2026-12-30)**: Before verifying behavior, state the change the end user should actually perceive or obtain. Event logs or passing unit tests alone do not prove user-facing quality.
- **Separate evidence layers (valid_from: 2026-12-30)**: Report program records, generated output samples, and human verification separately. Never collapse them into a single "verified" claim.
- **State untested scope explicitly (valid_from: 2026-12-30)**: If real-device testing, human perception checks, or production smoke tests were not run, say so directly in the final report.
- **Controlled comparisons (valid_from: 2026-12-30)**: When diagnosing a perceptual or behavioral defect, isolate one variable at a time so confounding cues do not mask the result.
