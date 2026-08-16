---
name: centro-data-fix
description: Use when correcting issues in Centro Excel or CSV data after the source has been identified and the issue has been classified. Applies controlled, traceable fixes with audit logging and no silent guesses.
---

# Centro data fix

Fix data only after identifying the exact source rule and the exact issue.

Rules:
- Preserve the original raw file; work on a copy.
- Log every material change: old value, new value, reason, and who approved it.
- Do not convert unknown values into guessed values.
- Do not auto-delete negative modifier rows or menu-level portion variants.
- Convert units only when the conversion factor is explicit.

If the required fix is not supported by the source data, stop and flag the gap.
