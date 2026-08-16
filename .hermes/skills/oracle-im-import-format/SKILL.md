---
name: oracle-im-import-format
description: Use when preparing or validating Oracle Inventory Management import files for Centro Restaurants. Applies Oracle import readiness, JOD formatting, schema validation, and all-or-nothing batch rules.
---

# Oracle IM import format

Before sending an Oracle Inventory Management batch, validate it as if the whole file must pass together.

Requirements:
- Use valid schema and required fields for each row.
- Keep JOD values at 3 decimals and unit costs at 4 decimals.
- Use approved lowercase base units only.
- Preserve negative modifier rows and menu-level links for valid depletion logic.
- Do not leave blank required cells.
- Validate cost centers and stock logic before staging the file.

If any row fails validation, stop. Oracle rejects the whole batch.
