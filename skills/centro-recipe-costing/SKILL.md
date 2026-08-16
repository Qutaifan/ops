---
name: centro-recipe-costing
description: Use when working with Centro Restaurants recipe cost sheets, recipe costing, food cost percentage, plate cost, or portion costing in Excel. Applies Centro's standard costing layout, JOD currency formatting, yield and loss handling, and food-cost-percentage calculation. Trigger on requests mentioning recipe cost, plate cost, food cost %, portion cost, COS, or cost of sales for a recipe.
---

# Centro recipe costing

Centro Restaurants costs recipes in Jordanian Dinar (JOD) against Oracle Hospitality Inventory Management conventions. Follow this layout and these rules for every recipe cost sheet.

## Standard cost sheet columns

Build recipe cost sheets with these columns, in this order:

| Column | Content | Format |
|---|---|---|
| Ingredient | Item name, matching the Oracle item name exactly | Text |
| Item No. | Oracle item number | Number, no decimals |
| Unit | Recipe unit (the unit the chef measures in) | Text |
| Gross Qty | Quantity before loss (as-purchased / POT quantity) | Number, 3 decimals |
| Loss % | Trim, peel, cook loss | Percentage, 1 decimal |
| Net Qty | Quantity after loss (as-used / ACT quantity) | Number, 3 decimals |
| Unit Cost | Average price per recipe unit | JOD, 4 decimals |
| Ext. Cost | Net Qty × Unit Cost | JOD, 3 decimals |
| % of Plate | Ext. Cost ÷ Total Recipe Cost | Percentage, 1 decimal |

Below the ingredient rows, add a summary block:

- **Total Recipe Cost** — sum of Ext. Cost
- **Portions** — number of portions the recipe yields
- **Cost per Portion** — Total Recipe Cost ÷ Portions
- **Selling Price** — menu price, excluding tax
- **Food Cost %** — Cost per Portion ÷ Selling Price
- **Contribution Margin** — Selling Price − Cost per Portion

## Rules

**Currency is JOD with 3 decimal places.** Jordanian Dinar uses 3 decimals (fils), not 2. Unit costs carry 4 decimals because ingredient costs are often fractions of a fils per gram. Never format Centro costs as USD or with 2 decimals.

**Never recalculate or "correct" loss percentages.** Loss and secondary loss figures are chef-provided operational data. If a loss figure looks unusual, flag it in a comment column for chef review — do not adjust it.

**Net Qty = Gross Qty × (1 − Loss %).** If both a primary and secondary loss apply, chain them: Net = Gross × (1 − Loss1) × (1 − Loss2).

**Sub-recipes are costed at their own cost per portion**, not exploded into raw ingredients on the parent sheet. Show the sub-recipe as a single ingredient line with its portion cost as the Unit Cost. Keep a separate sheet for the sub-recipe itself.

**Flag food cost outside 25–35%.** Highlight the Food Cost % cell amber below 25% or above 35%, red above 40%. These are review triggers, not errors.

**Zero-cost ingredients are an error condition.** If Unit Cost is 0 or blank, highlight the row red and add a note. A recipe with a zero-cost ingredient produces a plate cost that is silently too low.

## Formatting

- Header row: bold, white text on dark background, frozen
- Ingredient names left-aligned; all numeric columns right-aligned
- Summary block visually separated by a top border and bold labels
- Recipe name, recipe number, and cost center in a title block above the table
- Add the costing date — ingredient prices move, so an undated cost sheet is untrustworthy

## Showing the work

When asked for a cost figure, show the calculation, not just the answer. A plate cost a chef or controller cannot trace back to ingredient lines will not be trusted or acted on.
