---
name: oracle-im-import-format
description: Prepare and validate spreadsheet data for Oracle IM import.
version: 0.1.0
author: Ahmad Qutifan, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [centro, oracle-im, master-data, import, validation, pre-flight]
    related_skills: [centro-data-hygiene, centro-recipe-costing, centro-cogs-variance]
---

# Oracle IM master data import format

Oracle Hospitality Inventory Management validates master data server-side and rejects the entire payload on any violation. This skill applies Oracle's documented field constraints so imports succeed on first attempt.

## When to Use

- Prepare items, item groups, major groups, over groups, units, vendors, price quotes, recipes, or recipe ingredients for Oracle import
- Validate files against Oracle Master Data Web Services API specification before submission
- Run pre-flight checklist: empty/over-length names, zero/blank numbers, orphan references, invalid enums, duplicate numbers, zero conversion factors, base-unit changes, currency codes
- Produce import-ready files with exact Oracle sheet names and column headers

**Don't use for:**
- Fixing data governance issues (competing masters) — use `centro-data-hygiene`
- Operational decisions (TaxNumber assignment, CountInterval choice) — flag for human
- Partial validation — Oracle is all-or-nothing; run full checklist

## Prerequisites

- Python 3.10+ with `openpyxl`, `pandas`
- Access to Oracle database for existence checks (or confirmation from DBA)
- Source files in `01_Reference/` or `03_Analysis/`
- Oracle Master Data Web Services API spec for reference

## How to Run

```bash
# Pre-flight validation on an import candidate
python scripts/oracle_im_preflight.py \
  --input "03_Analysis/Centro_Master_Data_Import_2026-08-17.xlsx" \
  --output "03_Analysis/Centro_Master_Data_Import_2026-08-17_preflight.xlsx" \
  --oracle-check true
```

## Quick Reference

| Check | Rule |
|-------|------|
| All Number fields | Non-zero, ≤ 20 digits |
| All Name fields | Non-empty, ≤ 60 chars |
| Active | Boolean (1 or 0) |
| Unit Conversion.Factor | Non-zero |
| Unit Conversion.Operation | Exactly "Multiply" or "Divide" |
| OverGroup Type | Exactly "COS" or "Expense" |
| MajorGroup TaxNumber | Must exist in Oracle |
| Item CountInterval | Exactly: Daily, Weekly, Monthly, Yearly, OnDemand, Never |
| Item UnitNumber | Cannot change to different base unit on existing items |
| Currency codes | ≤ 10 chars |
| RecipeIngredient Quantity | Non-zero |

## Procedure

1. **Load import candidate** workbook (one sheet per entity type)
2. **Validate sheet names** match exactly: `Units`, `OverGroups`, `MajorGroups`, `ItemGroups`, `Items`, `Vendors`, `PriceQuotes`, `RecipeGroups`, `Recipes`, `RecipeIngredients`
3. **Run universal checks** on all sheets: Number fields ≠ 0, ≤ 20 digits; Name fields ≠ empty, ≤ 60 chars; Active ∈ {0,1}
4. **Run entity-specific checks** (see Quick Reference table)
5. **Resolve references**: every ItemGroupNumber, MajorGroupNumber, OverGroupNumber, UnitNumber, VendorNumber must resolve to a row in the file OR be confirmed to exist in Oracle
6. **Check enum values** exactly (case-sensitive): CountInterval, OverGroup Type, Conversion Operation
7. **Check duplicate numbers** within each entity type
8. **Flag base-unit changes** on existing items — Oracle rejects these
9. **Produce findings table**: Row, Sheet, Field, Value, Rule broken, Severity (blocking/warning)
10. **Sort by severity** — blocking errors first, warnings after
11. **If 0 blocking errors**, declare file import-ready

**Completion criterion:** Pre-flight report shows 0 blocking errors; all references resolved; findings table complete.

## Pitfalls

- **All-or-nothing import** — one bad row fails entire payload; pre-flight must be exhaustive
- **TaxNumber** must exist in Oracle before MajorGroup import — cannot be created via import
- **CountInterval** enum is case-sensitive: `Daily` not `daily`, `OnDemand` not `On Demand`
- **Conversion Operation** must be exactly `Multiply` or `Divide` — no synonyms
- **Base-unit changes** on existing items are rejected — flag loudly, don't attempt
- **Leading apostrophes / text-formatted numbers** are a common silent failure — validate number columns are true numeric
- **Currency codes** over 10 chars fail (e.g., "Jordanian Dinar" fails; use "JOD")

## Verification

- Pre-flight report generated with findings table
- 0 blocking errors confirmed
- All orphan references resolved (in-file or Oracle-confirmed)
- Enum values exact match (case-sensitive)
- Sheet names match Oracle specification exactly
- Column headers match Oracle field names exactly
- Number columns formatted as numbers (not text) in output
- Duplicate numbers check passed per entity type