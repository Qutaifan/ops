# Centro Recipe Costing and Variance Decision Tree

This is a practical decision guide for recipe costing and variance work in Centro’s Oracle Inventory Management context.

## 1. Starting question: is the issue in pricing, recipe logic, or stock movement?

### A. Pricing issue
Ask:
- Is the unit cost missing, wrong, or formatted incorrectly?
- Is the item still active and mapped to the correct vendor or recipe?
- Did a vendor price variance or master cost update change the base reference?

Action:
- Validate the item master and unit cost precision.
- Check the vendor pricing record.
- Confirm the value is not a guessed or averaged cost.

### B. Recipe logic issue
Ask:
- Is the recipe missing ingredient logic or conversion logic?
- Is a menu level or portion multiplier being ignored?
- Are modifier links being filtered out?

Action:
- Rebuild the recipe from the master recipe file.
- Reconfirm menu item links, levels, and negative modifiers.
- Validate conversion factors to base units.

### C. Stock movement issue
Ask:
- Did actual stock movement differ from expected depletion?
- Was there a transfer, receiving action, or count that changed the physical base?
- Is the count date valid for the selected inventory cycle?

Action:
- Review movement records and count cycles.
- Cross-check transfer and receiving status.
- Confirm the date and period do not create back-dating or mismatched inventory timing.

## 2. Variance decision flow

### 2.1 Calculate theoretical usage
Theoretical usage should be built from:
- menu item links
- recipe ingredients
- portion multipliers
- negative modifier links

If negative modifier links are removed, variance will be artificially inflated or distorted.

### 2.2 Compare with actual usage
Use:
- inventory counts
- stock movement records
- transfer and receiving activity
- sales-linked depletion logic

### 2.3 Classify the variance
- Explained variance: valid operational causes, pricing differences, or transfer effects
- Unexplained variance: unknown mismatch, unsupported data gap, or corrupt mapping

### 2.4 Escalate if needed
Escalate if:
- the variance cannot be traced to a valid operational driver
- a recipe link or cost center setup is wrong
- the file has known data quality defects
- the variance exceeds tolerance without a reviewable explanation

## 3. Recipe costing rules

- Use JOD with correct decimal precision.
- Use base units and valid conversions.
- Keep unit cost traceable to the underlying item master.
- Preserve yields, losses, and portion sizes for review rather than silently adjusting them.
- Flag any blank or inconsistent cost inputs.

## 4. Final decision rule

If the issue cannot be traced to a valid source record, valid recipe logic, or a valid stock movement event, do not “correct” it silently. Flag the item, document the gap, and escalate for review.
