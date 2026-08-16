---
name: centro-cogs-variance
description: Use when analysing Centro Restaurants cost of goods sold, theoretical vs actual ingredient usage, inventory variance, stock variance, COGS percentage, or cost-of-sales drift in Excel. Applies Centro's variance methodology, separates explained from unexplained variance, and shows the calculation inputs. Trigger on requests mentioning variance, theoretical vs actual, COGS, cost of sales drift, usage variance, or stock discrepancy.
---

# Centro COGS and variance analysis

Variance analysis is only useful if the operator can trace and act on it. Every figure produced here must carry its inputs.

## The two calculations

**Theoretical usage** — what the recipes say should have been consumed, given what was sold:

```
theoretical_usage(ingredient, period) =
    Σ over sold menu items:
        sold_qty × link_multiplier × ingredient_net_qty
```

`link_multiplier` comes from Oracle menu item linking. It **can be negative** — modifier links like "no ketchup" add stock back. Never filter negative-quantity links out of the calculation; on a modifier-heavy menu, dropping them produces systematic phantom variance that looks completely plausible.

Portion variants also live here: a large portion linked at level 2 with multiplier 2.0 depletes two portions of the base recipe.

**Actual usage** — what inventory movement says was consumed:

```
actual_usage(ingredient, period) =
    opening_stock + receipts + transfers_in
                  − transfers_out − closing_stock
```

**Variance:**

```
variance      = actual − theoretical
variance_pct  = variance ÷ theoretical      (guard against theoretical = 0)
```

Positive variance means more was consumed than the recipes account for — the direction that costs money.

## Separate explained from unexplained variance

Never present a single blended variance number. Split it:

**Explained variance** — legitimate causes that should be quantified and set aside:
- Recorded waste and damage
- Production and transfer steps
- Staff meals
- Menu items sold but not linked to any recipe (these consume stock invisibly)

**Unexplained variance** — the residual. This is the number that warrants investigation.

A blended figure invites the response "well, some of that is waste" and the analysis dies there. The split forces the conversation to the residual.

## Standard variance report layout

| Column | Content | Format |
|---|---|---|
| Ingredient | Oracle item name | Text |
| Item No. | Oracle item number | Number |
| Unit | Base unit | Text |
| Opening | Opening stock qty | 3 decimals |
| Receipts | Purchases received | 3 decimals |
| Transfers Net | In minus out | 3 decimals |
| Closing | Closing stock qty | 3 decimals |
| Actual Usage | Calculated | 3 decimals |
| Theoretical | Calculated from sales × recipes | 3 decimals |
| Variance Qty | Actual − Theoretical | 3 decimals |
| Variance % | Variance ÷ Theoretical | 1 decimal |
| Unit Cost | Average cost | JOD, 4 decimals |
| Variance Value | Variance Qty × Unit Cost | JOD, 3 decimals |

Sort by **Variance Value descending** — by money, not by percentage. A 200% variance on an item worth 0.030 JOD is noise; a 4% variance on the main protein is the whole month's margin.

## Rules

**Currency is JOD, 3 decimals.** Never 2, never USD.

**Guard divide-by-zero.** Where theoretical usage is 0 but actual usage is not, show "N/A" for the percentage and flag the row — it means stock moved for an item no recipe accounts for, which is itself the finding.

**Flag unlinked menu items prominently.** Sold PLUs with no recipe link are the single most common cause of large unexplained variance. Count them and surface the count at the top of the report, not buried.

**Cost-of-sales drift** is COGS % tracked period over period, not a point-in-time number. Show at least 6 periods with a trend, and flag movement greater than 2 percentage points against the trailing average.

**Do not auto-explain a variance.** If a figure looks anomalous, present it as anomalous. Inventing a plausible cause is how a reporting system loses credibility the first time the invented cause turns out to be wrong.

## Summary block

Head every variance report with:

- Period and cost center
- Total theoretical cost, total actual cost, total variance value
- COGS % actual vs theoretical
- Count of unlinked menu items
- Count of items with zero cost
- Explained vs unexplained split, in value

## Formatting

Conditional formatting on Variance %: green within ±2%, amber ±2–5%, red beyond ±5%. Freeze the header row and the ingredient name column. Include the report generation date and the source data period — a variance report without a stated period is unusable a week later.
