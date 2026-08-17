---
name: centro-data-entry
description: Use when entering, staging, or structuring Centro master records, sales lines, stock counts, purchase orders, or recipe registers. Enforces lowercase units, Title Case naming, JOD decimal precision, and negative modifier retention.
---

# Centro Data Entry & Structured Ingestion

Data entry standards ensure downstream mathematical integrity and error-free Oracle imports.

## Entry Rules

1. **Naming & Scripts**:
   - Item and recipe names in Title Case (`Chicken Breast Boneless`).
   - Arabic names placed in the `Name (AR)` column only.
2. **Units & Precision**:
   - Base units strictly lowercase: `kg`, `g`, `L`, `ml`, `each`, `piece`.
   - Recipe quantities formatted to 3 decimals.
   - Unit costs formatted to 4 decimals (`0.0000` JOD).
   - Total amounts formatted to 3 decimals (`0.000` JOD).
3. **Modifiers & Portions**:
   - Modifier exclusion links entered with `-1` quantity.
   - Portion size multipliers entered with appropriate Menu Level (e.g. Level 2 = 2.0x).
4. **Clean Tables**:
   - Single header row at row 1, no merged cells, no embedded summary notes or subtotals in data rows.
