# CLAUDE.md

- A sector is a folder in `segments/`. Selling to a new sector means a new folder, not engine changes.
- No requirement or obligation without a literal quote and its page: `bid.pliego.check()` must pass, and `build.py` exits 1 if it doesn't.
- The model reads and drafts. Numbers, thresholds and decisions come from code.
- A bid file (`segments/<sector>/expedientes/<id>/`) moves one stage at a time. A person signs each stage with `python -m bid.expediente firmar`; the model never signs.
- Assumptions are shown as assumptions. Demo companies, tenders and awards are fictional and say so.
- Done means `ruff check .`, `python -m pytest` and `python build.py` pass.
