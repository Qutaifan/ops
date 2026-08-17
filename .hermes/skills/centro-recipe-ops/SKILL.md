---
name: centro-recipe-ops
description: Use when costing recipes, analyzing plate costs, configuring sub-recipes, or managing menu-item links for Centro Restaurants. Enforces the standard costing layout, JOD 4-decimal unit costs, yield loss calculations, and food cost percentage threshold alerts.
---

# Centro Recipe Costing & Operations

Recipe costing is the operational foundation for food cost analysis, plate margins, and inventory depletion.

## Standard Cost Sheet Layout

Recipe cost sheets must follow this standardized column order:

| Column | Content | Format |
|---|---|---|
| **Ingredient** | Item name matching Oracle Item Master | Text |
| **Item No.** | Oracle item number | Number |
| **Unit** | Recipe measurement unit | Text |
| **Gross Qty** | As-Purchased / POT quantity | Number, 3 decimals |
| **Loss %** | Trim, peel, or cook loss | Percentage, 1 decimal |
| **Net Qty** | As-Used / ACT quantity: `Gross Qty × (1 − Loss %)` | Number, 3 decimals |
| **Unit Cost** | Average price per recipe unit | JOD, 4 decimals (`0.0000`) |
| **Ext. Cost** | `Net Qty × Unit Cost` | JOD, 3 decimals (`0.000`) |
| **% of Plate** | `Ext. Cost ÷ Total Recipe Cost` | Percentage, 1 decimal |

### Summary Block
- **Total Recipe Cost**: Sum of `Ext. Cost`
- **Portions**: Number of portions yielded
- **Cost per Portion**: `Total Recipe Cost ÷ Portions`
- **Selling Price**: Menu price (excluding tax)
- **Food Cost %**: `Cost per Portion ÷ Selling Price`
- **Contribution Margin**: `Selling Price − Cost per Portion`

## Review & Threshold Rules
- **Threshold Triggers**: Flag Food Cost % in **Amber** if $<25\%$ or $>35\%$; flag in **Red** if $>40\%$.
- **Chained Losses**: If secondary loss applies: $\text{Net} = \text{Gross} \times (1 - \text{Loss}_1) \times (1 - \text{Loss}_2)$.
- **Sub-Recipes**: Cost sub-recipes at their own portion cost as a single ingredient line on the parent sheet with a dedicated sub-recipe sheet.
- **Zero-Cost Alert**: Zero or blank unit costs are critical errors that artificially depress plate cost.
