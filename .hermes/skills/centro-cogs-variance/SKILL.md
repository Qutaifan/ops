---
name: centro-cogs-variance
description: Use when calculating and analyzing Cost of Goods Sold (COGS), theoretical vs actual usage, inventory variance, and cost drift for Centro Restaurants. Enforces negative modifier link preservation, explained vs unexplained variance separation, and JOD value-based ranking.
---

# Centro COGS & Variance Methodology

Variance analysis quantifies discrepancies between expected recipe depletion and actual inventory movement.

## Core Mathematical Formulations

### 1. Theoretical Usage (Depletion)
$$\text{Theoretical Usage}(i) = \sum_{m \in \text{Sold Menu Items}} \text{Sold Qty}_m \times \text{Link Multiplier}_{m,i} \times \text{Ingredient Net Qty}_{m,i}$$

*Note: Modifier links like "No Cheese" or "No Ketchup" have negative multipliers (`-1.0`). Never filter them out, as doing so inflates theoretical usage and creates phantom variance.*

### 2. Actual Stock Usage
$$\text{Actual Usage}(i) = \text{Opening}_i + \text{Receipts}_i + \text{Transfers Net}_i - \text{Closing}_i$$

### 3. Variance & Percentage
$$\text{Variance Qty} = \text{Actual Usage} - \text{Theoretical Usage}$$
$$\text{Variance \%} = \frac{\text{Variance Qty}}{\text{Theoretical Usage}} \quad (\text{if Theoretical} = 0 \text{ and Actual} > 0, \text{flag as unlinked item})$$
$$\text{Variance Value (JOD)} = \text{Variance Qty} \times \text{Unit Cost (4 decimals)}$$

## Variance Classification & Sorting
- **Explained Variance**: Recorded waste, damaged goods, staff meals, and known unlinked PLUs.
- **Unexplained Variance**: Residual discrepancies.
- **Sorting Rule**: Always sort by **Variance Value descending (in JOD)**. A high % variance on a low-cost spice is trivial; a 3% variance on prime protein represents major financial exposure.
