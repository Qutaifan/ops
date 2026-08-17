---
name: centro-cogs-variance
description: Analyze Centro COGS, theoretical vs actual, and variance.
version: 0.1.0
author: Ahmad Qutifan, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [centro, cogs, variance, inventory, cost-analysis, jod]
    related_skills: [centro-recipe-costing, centro-data-hygiene, oracle-im-import-format]
---

# Centro COGS and variance analysis

Variance analysis is only useful if the operator can trace and act on it. Every figure produced here must carry its inputs. This skill applies Centro's variance methodology, separates explained from unexplained variance, and produces standard JOD-formatted reports.

## When to Use

- Analyze cost of goods sold, theoretical vs actual ingredient usage
- Investigate inventory variance, stock variance, COGS percentage, cost-of-sales drift
- Separate explained variance (waste, production, staff meals, unlinked items) from unexplained
- Produce standard variance reports sorted by Variance Value descending (by money, not %)

**Don't use for:**
- Auto-explaining variances — present anomalies as anomalies
- Blending explained/unexplained into one number — always split
- Single-period COGS % — requires 6+ periods with trend

## Prerequisites

- Python 3.10+ with `pandas`, `openpyxl`
- Centro data exports in `02_Operations/`:
  - Sales (PLU-level)
  - Inventory (opening/closing/transfers)
  - Purchases (receipts)
  - Waste (recorded)
  - MenuItemLinking (DETAIL view with Recipe/Item + Quantity)
- Recipe costs from `centro-recipe-costing` or Oracle RecipeIngredients
- JOD currency: 3 decimals for amounts, 4 for unit costs

## How to Run

```bash
# Full variance analysis for a period
python scripts/centro_variance_analysis.py \
  --period "2026-08" \
  --cost-center "Food Mall" \
  --sales "02_Operations/Sales_2026-08_FoodMall.xlsx" \
  --inventory "02_Operations/Inventory_2026-08_FoodMall.xlsx" \
  --purchases "02_Operations/Purchases_2026-08_FoodMall.xlsx" \
  --waste "02_Operations/Waste_2026-08_FoodMall.xlsx" \
  --menu-links "02_Operations/MenuItemLinking_Detail_2026-08_FoodMall.xlsx" \
  --recipe-costs "03_Analysis/Recipe_Costs_2026-08.xlsx" \
  --output "03_Analysis/Variance_2026-08_FoodMall.xlsx"
```

## Quick Reference

| Task | Command Pattern |
|------|-----------------|
| Full variance analysis | `centro_variance_analysis.py --period <YYYY-MM> --cost-center <name> --sales <f> --inventory <f> --purchases <f> --waste <f> --menu-links <f> --recipe-costs <f> --output <f>` |
| COGS drift trend | `centro_cogs_drift.py --periods 6 --output <f>` |
| Unlinked PLU report | `centro_unlinked_Plus.py --sales <f> --menu-links <f> --output <f>` |
| Explained variance breakdown | `centro_explained_variance.py --variance-report <f> --waste <f> --production <f> --output <f>` |

## Procedure

1. **Load all source files** into DataFrames; validate required columns exist
2. **Compute theoretical usage** per ingredient:
   - For each sold menu item: `sold_qty × link_multiplier × ingredient_net_qty`
   - Sum across all sold items → theoretical_usage
   - **Include negative link_multipliers** (modifiers like "no ketchup" add stock back)
3. **Compute actual usage** per ingredient:
   - `opening + receipts + transfers_in - transfers_out - closing`
4. **Calculate variance**: `actual - theoretical` (positive = more consumed = costs money)
5. **Separate explained variance**:
   - Sum recorded waste quantities × unit cost
   - Sum production/transfer quantities × unit cost
   - Sum staff meals × unit cost
   - Sum unlinked PLU consumption (from sales with no recipe link) × unit cost
6. **Unexplained variance** = total variance - explained variance
7. **Build standard report** with all 13 columns (Ingredient through Variance Value)
8. **Sort by Variance Value descending**
9. **Add summary block**: period, cost center, totals, COGS%, unlinked count, zero-cost count, explained/unexplained split
10. **Apply conditional formatting**: green ±2%, amber ±2–5%, red >5%
11. **Freeze header row + ingredient column**; add generation date + source period

**Completion criterion:** Report produced with summary block, explained/unexplained split in value, unlinked PLU count surfaced at top, all amounts in JOD with correct decimals.

## Pitfalls

- **Negative link_multipliers** — dropping them creates phantom variance on modifier-heavy menus
- **Theoretical = 0 but actual > 0** → show "N/A" for %, flag row (stock moved for unaccounted item)
- **Unlinked PLUs** are the #1 cause of large unexplained variance — count and surface at top
- **Scientific notation in Excel output** — use `number_format` in openpyxl, not f-strings
- **Currency** — JOD 3 decimals (amounts), 4 decimals (unit costs). Never USD, never 2 decimals
- **Cost-of-sales drift** needs 6+ periods; flag movement >2pp vs trailing average

## Verification

- Report opens in Excel with correct formatting (no scientific notation)
- Summary block present with all 6 required fields
- Explained + unexplained = total variance (within rounding)
- Unlinked PLU count > 0 surfaced at top of report
- Sort order: Variance Value descending
- JOD formatting: amounts 3 decimals, unit costs 4 decimals
- Conditional formatting applied on Variance %
- Generation date and source period stated