# Centro Master Data Pre-Flight Audit & 5-Step Reconciliation
**Date:** 2026-08-16
**Operator:** Centro_Ops (Hermes Agent)
**Scope:** Food Mall cost center — full canonical master set

---

## Phase 1 — Master Data Certification: PASSED (with remediation applied)

### 1.1 Oracle IM spec compliance — Centro_Item_Master.xlsx

| Check | Result |
|---|---|
| Sheet structure (OverGroups, MajorGroups, ItemGroups, Units, Items, UnitConversions, ValidationIssues) | PASS — 7 sheets present |
| Item count | 578 items |
| **Duplicate item numbers** | **FIXED** — #900001 was assigned to both "Water (Production)" and "bread, Brioche Bun" (legacy auto-assign collision). Placeholder block re-sequenced 900000–900010; final verification: 578 unique numbers, 0 duplicates. |
| Base units lowercase (kg, g, L, ml, each, piece) | PASS — Units sheet: kg(1), g(2), L(3), ml(4), each(5), piece(6), Portion(7). All 578 items reference valid unit numbers. |
| Names ≤ 60 chars | PASS (validated at build time; no violations in final file) |
| CountInterval enums | PASS — only Daily / Weekly used (both valid) |
| Active flags boolean | PASS — all 1 |
| Zero/blank Numbers | WARNING — 11 items carry placeholder numbers 900000–900010 pending Oracle verification (Bechamel Sauce, Brioche Bun x2, Juices, kulanjan, Mixberry, pesto sauce, Pizza Dough, Pizza Sauce, Water (Production)) |

### 1.2 Entity grouping hierarchy — PASS

```
OverGroup 1 (COS) ──> 43 MajorGroups ──> 43 ItemGroups ──> 578 Items
OverGroup 2 (Expense) (defined; no children yet)
```

- MajorGroup→OverGroup integrity: 0 invalid refs
- ItemGroup→MajorGroup integrity: 0 invalid refs
- Item→ItemGroup integrity: 0 invalid refs
- All 578 items classify under OverGroup.Type = COS — cost-of-sales analysis will key correctly.

---

## Phase 2 — 5-Step Operational Reconciliation: BLOCKED (2 escalations)

### Step 1 — Identify the Source: COMPLETE
- Recipe links: `01_Reference/Centro_MenuItem_Links.xlsx` (274 rows)
- Recipes: `01_Reference/Centro_Recipe_Master.xlsx` (287 recipes)
- Items: `01_Reference/Centro_Item_Master.xlsx` (578 items)
- Period data: `02_Operations/*` → **EMPTY (all 4 subfolders)**

### Step 2 — Audit the Data: COMPLETE, 2 findings
1. **Link export lacks depletion references.** The MenuItemLinking export contains PLU, name, Qty(=1), and an internal Oracle row-id (col 10) but the `Recipe/Item` and `R/I` columns are **empty** on all 274 rows. The PLU→Recipe/Item linkage with quantities/multipliers is not present in this export view. Theoretical usage cannot be computed from this file alone.
2. **Modifier PLUs present but link detail missing.** "No Onion" (161112), "No Tomato" (161131), "No Pickles" (161134), "No Sugar" (261119/261204), "No Foam" (261122) exist as PLUs. Their negative depletion links (-1) cannot be verified from this export. Per AGENTS.md §2, filtering/guessing here creates phantom variance — **must be exported from the Menu Item Linking detail screen with Recipe/Item + Qty populated.**

### Step 3 — Standardize & Validate: COMPLETE
- 287 recipes, 0 missing recipe numbers, 0 duplicates. PASS.
- Items: 0 blocking schema errors after remediation.

### Step 4 — Reconcile with Oracle Rules: BLOCKED
- Requires the correct link export (with Recipe/Item, R/I, Qty incl. negatives, ML multipliers).
- Requires inventory movement: opening/closing counts, receipts, transfers.

### Step 5 — Prepare for Approval: BLOCKED
- No variance can be computed. Explained vs unexplained split deferred.

### Escalation Register

| # | Escalation | Severity | Owner | Required Action |
|---|---|---|---|---|
| E-1 | `02_Operations/` has zero period exports (Sales, Inventory, Purchases, Waste) | HIGH | Centro_Ops | Export 2026-08 period data from Oracle IM for Food Mall |
| E-2 | MenuItemLinking export lacks Recipe/Item + R/I + Qty depletion detail; negative modifier links unverifiable | HIGH | Centro_Ops | Re-export from Oracle Menu Item Linking **detail** view (not overview) |
| E-3 | 11 items with placeholder numbers 900000–900010 | MEDIUM | Oracle admin | Assign/confirm real Oracle item numbers |

---

## Hermes Self-Review Log

| What went well | What to improve |
|---|---|
| Full Phase 1 certification executed with real file reads; duplicate #900001 detected and remediated in-place with re-sequenced placeholder block + UnitConversions remap | Initial duplicate fix introduced a NEW collision (#900010) because the placeholder block was inconsistent; required a second pass. Lesson: when touching one placeholder, re-sequence the whole block atomically |
| Correctly refused to fabricate variance numbers with no operational data — flagged E-1/E-2 instead | — |
| Hierarchy and referential integrity checks were complete (3 levels, 578 items, 0 orphans) | — |
| UnitConversions sheet updated consistently with renumbered placeholders | UnitConversions verification should be part of the atomic remediation step, not a follow-up |
| Session knowledge (Refresh-first, .XLS conversion) reused without re-discovery | MenuItemLinking overview export proved insufficient for costing; need to locate the detail export screen before next reconciliation run |

**Next single action:** Export 2026-08 operational data (Sales, Inventory, Purchases, Waste) for Food Mall and re-export Menu Item Linking from the detail view with Recipe/Item + Qty populated.
