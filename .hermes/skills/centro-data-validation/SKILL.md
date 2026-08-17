---
name: centro-data-validation
description: Use when validating Centro datasets, master files, or operational exports before recipe costing, COGS analysis, or Oracle staging. Enforces required fields, unit normalization, decimal precision, and Oracle IM all-or-nothing batch constraints.
---

# Centro Data Validation

Pre-flight validation protects against data corruption, calculation errors, and Oracle batch rejection.

## Core Validation Checks

### 1. Mandatory Schema & Header Rules
- Single header row on row 1, no merged cells, no decorative blank lines.
- Item numbers, recipe numbers, and group numbers must be non-zero positive integers ($\le 20$ digits).
- Names must be $\le 60$ characters, Title Case, and non-empty.

### 2. Unit Integrity
- Base units must strictly be lowercase: `kg`, `g`, `L`, `ml`, `each`, `piece`.
- Any non-base unit (`portion`, `cup`, `can`, `tsp`, `oz`) must have an active non-zero conversion factor in `Centro_Unit_Conversions.xlsx`.
- Columns must not contain mixed units.

### 3. Currency & Numeric Formatting
- Reporting amounts: **JOD formatted to 3 decimal places** (`0.000` fils).
- Unit costs: **JOD formatted to 4 decimal places** (`0.0000`).
- No currency formatted as USD or with 2 decimals.
- Numeric fields stored as actual numbers, not strings or text with leading apostrophes.

### 4. Oracle Hierarchy & References
- `OverGroup.Type` must be strictly `COS` or `Expense`.
- Parent keys (`OverGroupNumber`, `MajorGroupNumber`, `ItemGroupNumber`, `UnitNumber`) must resolve to existing records.
- CountInterval must be one of: `Daily`, `Weekly`, `Monthly`, `Yearly`, `OnDemand`, `Never`.

### 5. Recipe & Modifier Constraints
- Negative quantity modifier links (`-1`) are valid and must be preserved.
- Menu levels and portion multipliers (e.g. Level 2 with 2.0x) must be explicit.
- Chef-provided yields and loss percentages must not be silently altered.
