---
name: centro-data-entry
description: Use when capturing or entering Centro sales, inventory, purchases, waste, or recipe records into structured Excel or Oracle-ready tables. Applies naming rules, unit constraints, and source traceability requirements.
---

# Centro data entry

Capture data in a structured, traceable manner:

- Use the canonical source file or the approved operational file for the period.
- Preserve the original raw file and work on a copy.
- Use lowercase base units: `kg`, `g`, `L`, `ml`, `each`, `piece`.
- Keep Arabic names in `Name (AR)` columns only.
- Keep JOD values at 3 decimals and unit costs at 4 decimals.
- Record missing values as blank and flag them for review.
- Preserve negative modifier rows and menu-level multipliers as valid data.

When entering data, do not silently normalize or merge rows unless the rule is explicit and the change is documented.
