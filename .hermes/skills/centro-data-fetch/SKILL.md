---
name: centro-data-fetch
description: Use when locating the right raw file, source table, or export for a Centro operational question. Applies the data index, file authority, and source priority rules.
---

# Centro data fetch

Before answering any Centro question, identify the authoritative source:

1. Check `Centro_Data_Index.md`.
2. Prefer `01_Reference/` master files for canonical setup data.
3. Prefer `02_Operations/` files for period-specific operational facts.
4. Use `03_Analysis/` only for derived outputs.
5. Ignore `_Archive/` for current decisions.

Report which file was used, why it is authoritative, and what period or scope it covers.
