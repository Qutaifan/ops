---
name: oracle-im-import-format
description: Use when preparing, auditing, or staging master data imports for Oracle Hospitality Inventory Management. Applies Oracle server-side validation rules, hierarchy constraints, CountInterval enums, and all-or-nothing batch rules.
---

# Oracle Hospitality IM Import Specifications

Oracle Inventory Management validates all data server-side and enforces an **all-or-nothing** batch rejection rule.

## 1. Grouping Hierarchy & Foreign Key Dependencies
Data must be ordered and validated according to the Oracle entity hierarchy:
```
OverGroup   (Type: COS | Expense)
  └── MajorGroup   (TaxNumber)
        └── ItemGroup
              └── Item   (UnitNumber, CountInterval)
```
Recipes sit alongside: `RecipeGroup` + `MajorGroup` $\rightarrow$ `Recipe` $\rightarrow$ `RecipeIngredient` (`ItemNumber`, `UnitNumber`, `Quantity` non-zero).

## 2. Field Specifications
- **Numbers**: Non-zero, $\le 20$ digits, unique within entity type.
- **Names**: Non-blank, $\le 60$ characters.
- **Base Units**: Strictly lowercase: `kg`, `g`, `L`, `ml`, `each`, `piece`.
- **Unit Conversions**: `Conversion.Factor` $\ne 0$, `Conversion.Operation` $\in$ `{Multiply, Divide}`.
- **CountInterval**: Must be one of: `Daily`, `Weekly`, `Monthly`, `Yearly`, `OnDemand`, `Never`.
- **OverGroup.Type**: Must be `COS` or `Expense`.

## 3. Excel Sheet Structure
Import workbooks must use dedicated sheets named: `Units`, `OverGroups`, `MajorGroups`, `ItemGroups`, `Items`, `Vendors`, `PriceQuotes`, `RecipeGroups`, `Recipes`, `RecipeIngredients`.
