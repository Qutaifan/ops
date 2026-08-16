---
name: oracle-im-import-format
description: Use when preparing, validating, or cleaning spreadsheet data for import into Oracle Hospitality Inventory Management — items, item groups, major groups, over groups, units, vendors, price quotes, recipes, or recipe ingredients. Applies Oracle's documented field constraints and validation rules so the import does not fail. Trigger on requests mentioning Oracle import, master data import, item master, IM upload, import file, or preparing data for Oracle.
---

# Oracle IM master data import format

Oracle Hospitality Inventory Management validates master data server-side and rejects the entire payload on any violation. Validate against these rules **before** the file goes near Oracle. Every constraint below comes from Oracle's Master Data Web Services API specification.

## The grouping hierarchy

Master data must respect this hierarchy. A child cannot reference a parent that does not exist in either the import file or the Oracle database already.

```
OverGroup   (Type: COS or Expense)
  └── MajorGroup   (has TaxNumber)
        └── ItemGroup
              └── Item   (has UnitNumber, CountInterval)
```

Recipes sit alongside, referencing both a RecipeGroup and a MajorGroup.

**Cost-of-sales analysis keys off `OverGroup.Type = COS`.** Never classify cost-of-sales items by matching on names — use the OverGroup type.

## Field constraints — validate every one

### Universal rules
- All `Number` fields: **cannot be zero**, maximum 20 digits
- All `Name` fields: **cannot be empty**, maximum 60 characters
- `Active` is a boolean (1 or 0)

### Unit
- `Number` — non-zero, ≤ 20 digits
- `Name` and `OrderName` — non-empty, ≤ 60 chars
- `Conversion.Factor` — **cannot be zero**
- `Conversion.ToUnitNumber` — cannot be zero
- `Conversion.Operation` — must be exactly `Multiply` or `Divide`

Conversion semantics: `Multiply` means UnitQty = ToUnitQty × Factor. `Divide` means UnitQty = ToUnitQty ÷ Factor. Example: a "Case of 24 Bottles" unit converting to "Bottle" is either Multiply with factor 0.041666… or Divide with factor 24.

### OverGroup
- `Type` — must be exactly `COS` or `Expense`
- Cannot be deactivated while active MajorGroups reference it

### MajorGroup
- `TaxNumber` — must already exist in the Oracle database
- Cannot change an existing MajorGroup's OverGroup to one of a **different Type**

### ItemGroup
- `MajorGroupNumber` must exist in the file or the database
- Cannot change an existing ItemGroup's MajorGroup to one of a different Type

### Item
- `UnitNumber` and `ItemGroupNumber` — non-zero, ≤ 20 digits
- `ItemGroup` must exist in the file or database
- `CountInterval` — must be exactly one of: `Daily`, `Weekly`, `Monthly`, `Yearly`, `OnDemand`, `Never`
- **Cannot change an existing Item's UnitNumber to a unit with a different base unit**
- Cannot change an existing Item's ItemGroup to one of a different Type

### Vendor
- `Name` ≤ 60 chars; `Phone` ≤ 60; `ContactName` ≤ 60; `Currency` ≤ 10 chars

### PriceQuote
- `VendorNumber`, `ItemNumber`, `UnitNumber` — all non-zero, ≤ 20 digits
- `VendorItemNumber` — non-empty, ≤ 20 characters
- Vendor, Item, and Unit must all exist in the file or database
- Each offer needs `Price` and `ValidFrom`

### Recipe
- `RecipeGroup` and `MajorGroup` must exist in the file or database
- `Name` non-empty, ≤ 60 chars

### RecipeIngredient
- `ItemNumber`, `UnitNumber`, `Quantity` — **none may be zero**
- Referenced Item must exist in the file or database

## Pre-flight validation checklist

Before declaring a file import-ready, check and report on every one of these:

1. **Empty or over-length names** — any Name field blank or > 60 chars
2. **Zero or blank numbers** — any Number, UnitNumber, ItemGroupNumber, or Quantity equal to 0 or empty
3. **Orphan references** — every ItemGroupNumber, MajorGroupNumber, OverGroupNumber, UnitNumber, VendorNumber resolves to a row in the file or is confirmed to exist in Oracle
4. **Invalid enum values** — CountInterval, OverGroup Type, and Conversion Operation must match the allowed lists exactly, including case
5. **Duplicate numbers** — the same Number used twice within one entity type
6. **Zero conversion factors**
7. **Base-unit changes** on existing items — flag loudly; Oracle rejects these
8. **Currency codes** over 10 characters

Present findings as a table: Row, Sheet, Field, Value, Rule broken. Sort by severity — blocking errors first, warnings after.

## Import is all-or-nothing

Oracle validates the entire payload before importing anything. One bad row fails the whole file. This is why pre-flight validation matters more than it would for a forgiving system — and why the checklist above should be run in full, not sampled.

## Error codes

If an import does fail, Oracle returns one of three codes:

| Code | Meaning | What to do |
|---|---|---|
| 1000 | General Exception | Check payload structure |
| 1001 | Connectivity Exception | Retry with backoff — transient |
| 1002 | Data Validation Exception | Read the message; it names the failing rule and value |

## Output format

When producing an import-ready file, use one sheet per entity type, named exactly: `Units`, `OverGroups`, `MajorGroups`, `ItemGroups`, `Items`, `Vendors`, `PriceQuotes`, `RecipeGroups`, `Recipes`, `RecipeIngredients`. Column headers should match the Oracle field names exactly (Number, Name, UnitNumber, ItemGroupNumber, CountInterval, Active, and so on). Keep number columns formatted as numbers, not text — leading apostrophes and text-formatted numbers are a common source of silent failure.
