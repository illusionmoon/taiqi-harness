# Contributing to taiqi-harness

Thank you for helping improve this starter control plane for multi-agent work.

## Before opening a pull request
1. Keep tools strictly on the Python standard library (Python 3.9+, zero third-party dependencies).
2. Markdown files are the source of truth; keep derived state rebuildable.
3. Run all local checks and confirm everything is green:
   ```bash
   python tools/dirctl.py check
   python tools/queue_watch.py scan
   python -m unittest discover -s tests -v
   ```
4. Never commit personal paths, private domains, credentials, or machine-specific configuration.

## Rule updates
Do not silently delete rules when behavior changes. Mark the old rule as expired with a successor and effective date, then add the new rule beside it.

## License
By contributing, you agree that your contributions are licensed under the Apache License 2.0.
