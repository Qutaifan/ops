---
name: centro-inventory-control
description: Use when reconciling Centro inventory counts, stock movement, transfers, receiving, and waste against Oracle Hospitality configuration and recipe depletion. Enforces date locking, warehouse transit logic, and period control.
---

# Centro Inventory Control & Stock Reconciliation

Inventory control requires strict alignment between physical movements, cost center settings, and recipe depletions.

## Governance & Configuration Rules

1. **Warehouse vs. Store Configuration**:
   - Distribution hubs must be flagged as `Warehouse`.
   - Receiving outlets must enforce `Using Transit` for two-step stock movement verification.
2. **Count Date Locking**:
   - `Do not Populate Date in Inventory Counts by Default` must remain active to prevent historical back-dating.
   - Count cycles and financial period boundaries must be verified before count entry.
3. **Master Cost Center Propagation**:
   - Maintain master cost center relationships so menu-item link updates propagate automatically to branch cost centers via scheduled sync jobs.

## Stock Reconciliation Formula

$$\text{Actual Usage} = \text{Opening Stock} + \text{Receipts} + \text{Transfers In} - \text{Transfers Out} - \text{Closing Stock}$$

- Cross-check actual movement against theoretical recipe depletion.
- Record waste and spoilage as explained variance.
