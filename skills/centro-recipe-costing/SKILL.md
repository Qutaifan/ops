---
name: centro-recipe-costing
description: Build Centro recipe cost sheets with JOD and food-cost.
version: 0.1.0
author: Ahmad Qutifan, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [centro, recipe-costing, plate-cost, food-cost, jod, excel]
    related_skills: [centro-data-hygiene, centro-cogs-variance, oracle-im-import-format]
---

# Centro recipe costing

Centro Restaurants costs recipes in Jordanian Dinar (JOD) against Oracle Hospitality Inventory Management conventions. This skill defines the standard costing layout, formatting rules, and calculation methodology for every recipe cost sheet.

## When to Use

- Create or update recipe cost sheets for Centro Restaurants
- Calculate plate cost, portion cost, food cost %, contribution margin
- Handle yield/loss percentages (chef-provided, never adjusted)
- Cost sub-recipes at their own cost per portion (not exploded)
- Flag food cost outside 25–35% (amber), >40% (red)

**Don't use for:**
- Recalculating or "correcting" loss percentages — flag for chef review only
- Fabricating zero-cost ingredients — highlight red, add note
- Using USD or 2-decimal formatting — JOD 3 decimals only

## Prerequisites

- Python 3.10+ with `openpyxl`
- Centro_Item_Master.xlsx with validated item numbers, names, unit costs (4 decimals JOD)
- Centro_Unit_Conversions.xlsx for recipe-unit to base-unit conversions
- Recipe structure: ingredient list with Gross Qty, Loss %, Unit
- Selling price (menu price, excl. tax) for Food Cost % calculation

## How to Run

```bash
# Cost a single recipe
python scripts/centro_cost_recipe.py \
  --recipe-name "Chicken Shawarma" \
  --recipe-number 1001 \
  --cost-center "Food Mall" \
  --ingredients "03_Analysis/Recipe_Ingredients_Chicken_Shawarma.xlsx" \
  --item-master "01_Reference/Centro_Item_Master.xlsx" \
  --unit-conversions "01_Reference/Centro_Unit_Conversions.xlsx" \
  --selling-price 3.500 \
  --portions 10 \
  --output "03_Analysis/Recipe_Cost_Chicken_Shawarma_2026-08-17.xlsx"

# Batch cost all recipes
python scripts/centro_batch_cost_recipes.py \
  --recipe-list "03_Analysis/Recipes_To_Cost_2026-08.xlsx" \
  --item-master "01_Reference/Centro_Item_Master.xlsx" \
  --unit-conversions "01_Reference/Centro_Unit_Conversions.xlsx" \
  --output-dir "03_Analysis/Recipe_Costs_2026-08/"
```

## Quick Reference

| Column | Content | Format |
|--------|---------|--------|
| Ingredient | Oracle item name (exact match) | Text |
| Item No. | Oracle item number | Number, no decimals |
| Unit | Recipe unit (chef measures in) | Text |
| Gross Qty | Before loss (POT) | Number, 3 decimals |
| Loss % | Trim/peel/cook loss | Percentage, 1 decimal |
| Net Qty | After loss (ACT) | Number, 3 decimals |
| Unit Cost | Avg price per recipe unit | JOD, 4 decimals |
| Ext. Cost | Net Qty × Unit Cost | JOD, 3 decimals |
| % of Plate | Ext. Cost ÷ Total Recipe Cost | Percentage, 1 decimal |

**Summary block (below ingredients):**
- Total Recipe Cost = Σ Ext. Cost
- Portions = recipe yield
- Cost per Portion = Total Recipe Cost ÷ Portions
- Selling Price = menu price (excl. tax)
- Food Cost % = Cost per Portion ÷ Selling Price
- Contribution Margin = Selling Price − Cost per Portion

## Procedure

1. **Load recipe ingredient list** with Item No., Unit, Gross Qty, Loss %
2. **Look up Unit Cost** from Centro_Item_Master (JOD, 4 decimals) — match by Item No.
3. **Validate Unit Cost** ≠ 0 and not blank — if zero/blank, highlight row red, add note
4. **Convert Gross Qty to Net Qty**: `Net = Gross × (1 − Loss%)` (chain if primary + secondary loss)
5. **Calculate Ext. Cost** = Net Qty × Unit Cost (JOD, 3 decimals)
6. **Sum Ext. Cost** → Total Recipe Cost
7. **Compute Cost per Portion** = Total Recipe Cost ÷ Portions
8. **Compute Food Cost %** = Cost per Portion ÷ Selling Price
9. **Compute % of Plate** per ingredient = Ext. Cost ÷ Total Recipe Cost
10. **Flag Food Cost %**: amber <25% or 35–40%, red >40%
11. **Format sheet**:
    - Header: bold, white on dark, frozen
    - Ingredient left-aligned; numerics right-aligned
    - Summary block separated by top border, bold labels
    - Title block: Recipe name, number, cost center, costing date
12. **For sub-recipes**: cost separately, use Cost per Portion as Unit Cost on parent sheet

**Completion criterion:** Cost sheet produced with all 9 columns + summary block, JOD formatting correct, zero-cost ingredients flagged, Food Cost % flagged per thresholds, costing date present.

## Pitfalls

- **Loss % is chef-provided** — never recalculate or "correct"; flag unusual values in comment column
- **Sub-recipes** costed at portion cost, not exploded — keeps sheets maintainable
- **Zero-cost ingredients** = silent undercosting — highlight red, add note, do not proceed
- **JOD 3 decimals** (amounts), 4 decimals (unit costs) — never 2, never USD
- **Scientific notation in Excel** — use `number_format` in openpyxl, not f-strings
- **Undated cost sheets** are untrustworthy — always add costing date in title block

## Verification

- All 9 columns present in order with correct formats
- Summary block complete with all 6 fields
- JOD formatting: amounts 3 decimals, unit costs 4 decimals
- No scientific notation in any numeric cell
- Zero-cost ingredients highlighted red with note
- Food Cost % conditional formatting: amber <25% or 35–40%, red >40%
- Header frozen, ingredient column frozen
- Title block: recipe name, number, cost center, costing date
- Sub-recipes referenced by portion cost, not exploded