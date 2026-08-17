---
name: centro-daily-recipe-audit
description: Use when performing the 5-step daily operational audit for Centro Restaurants across recipes, sales mix, inventory depletions, purchases, waste, and COGS variance. Applies 3-way triage and root cause isolation.
---

# Centro Daily Recipe & Operational Audit

Operates the SOP daily operating cycle to reconcile sales and recipes against physical stock.

## 5-Step Daily Operating Sequence

1. **Step 1: Identify the Source**:
   - Check `Centro_Data_Index.md` for the correct canonical file paths and period parameters.
2. **Step 2: Audit the Data**:
   - Verify non-empty keys, duplicate IDs, invalid units, zero costs, and merged cells.
3. **Step 3: Standardize & Validate**:
   - Convert all recipe measurements to lowercase base units (`kg`, `g`, `L`, `ml`, `each`, `piece`) using `Centro_Unit_Conversions.xlsx`.
4. **Step 4: Reconcile with Oracle Rules**:
   - Validate menu item links, verify menu levels, and ensure negative modifier links (`-1`) are preserved.
5. **Step 5: Prepare for Approval & Stage**:
   - Separate explained vs. unexplained variance and compile audit change log.

## 3-Way Triage Framework

When discrepancies or COGS drift occur, isolate the root cause immediately:
- **A. Pricing Root**: Check 4-decimal unit cost accuracy in `Centro_Item_Master.xlsx`, vendor quote variance, and invoice unit conversion.
- **B. Recipe Root**: Verify ingredient gross/net yields, check modifier links (e.g. "No Cheese" offsets), and check portion multiplier levels (Level 2 = 2.0x).
- **C. Movement Root**: Audit receiving status in transit, verify count cycle date locking, and check recorded waste/transfers.
