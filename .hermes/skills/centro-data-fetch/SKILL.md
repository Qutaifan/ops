---
name: centro-data-fetch
description: Use when locating, retrieving, or verifying the authoritative source file, table, or export for any Centro operational task. Applies the data index, file hierarchy, and source priority rules.
---

# Centro Data Fetch & Source Resolution

Authoritative source resolution is the mandatory first step before reading or processing any business data for Centro Restaurants in the Qutaifan tenant.

## Source Priority Rules

Always consult [`Centro_Data_Index.md`](../../Centro_Data_Index.md) and [`AGENTS.md`](../../AGENTS.md) to determine file authority:

1. **`01_Reference/` (Canonical Masters)**:
   - `Centro_Item_Master.xlsx` — Authoritative list of all inventory items, base units, item groups, and unit costs.
   - `Centro_Recipe_Master.xlsx` — Authoritative master recipes, ingredients, yields, and portion sizes.
   - `Centro_MenuItem_Links.xlsx` — PLU-to-recipe mappings, including portion levels and modifier links.
   - `Centro_Unit_Conversions.xlsx` — Authoritative non-base unit conversion factors.
   - `Centro_Cost_Centers.xlsx` — Master cost centers, stores, warehouses, and revenue centers.
2. **`02_Operations/` (Period Operational Exports)**:
   - Canonical only for the specific dated period (e.g. `Centro_Sales_AllLocations_2026-08.xlsx`).
   - Includes subdirectories: `Sales/`, `Inventory/`, `Purchases/`, `Waste/`.
3. **`03_Analysis/` (Derived Analysis Outputs)**:
   - Derived COGS, variance, and menu engineering models (e.g. `Centro_COGS_Variance_AllLocations_2026-08.xlsx`).
   - Derived outputs must never be treated as the root source of truth.
4. **`05_Documents/` (Operational Policies & Knowledge Base)**:
   - Authoritative operational standards, SOPs, checklists, and decision trees.
5. **`_Archive/` (Strictly Excluded)**:
   - Historical or superseded files. **Never reference, cite, or use archive files for operational decisions.**

## Operational Checklist

- [ ] Match the request against the authoritative file table in `Centro_Data_Index.md`.
- [ ] Confirm the date range and cost center scope before loading operational data.
- [ ] Ensure that a working copy is created before processing data; never operate directly on the raw master file.
