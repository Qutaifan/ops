# Centro Restaurants — Oracle Inventory Control Operational Mandates

## 1. File Authority & Directory Routing
- Canonical Master Files live in `01_Reference/` (`Centro_Item_Master.xlsx`, `Centro_Recipe_Master.xlsx`, `Centro_MenuItem_Links.xlsx`, `Centro_Unit_Conversions.xlsx`, `Centro_Cost_Centers.xlsx`).
- Dated operational files live in `02_Operations/` (`Centro_<Subject>_<Scope>_<YYYY-MM>.xlsx`).
- Never reference or cite files in `_Archive/`.

## 2. Oracle Data Integrity Constraints
- Currency Standard: Always use JOD formatted to 3 decimal places (0.000); unit costs must carry 4 decimal places (0.0000). Never use 2 decimals or non-JOD currency symbols.
- Base Units: Allowed base units are strictly lowercase: `kg`, `g`, `L`, `ml`, `each`, `piece`. All non-base units (e.g., portion, cup, can) must have explicit conversion factors defined in `Centro_Unit_Conversions.xlsx`.
- Negative Quantity Modifier Rule: Modifier links (e.g., "No Cheese", "No Ketchup") must be preserved with negative quantities (-1) to ensure proper depletion offset without creating redundant recipes.
- Menu Level Portion Multipliers: Portion variants must utilize menu levels (e.g., Level 2 with a 2.0 multiplier for large sizes).
- All-or-Nothing Import Rule: Oracle rejects entire batches upon encountering a single invalid row. Every batch must pass schema validation before staging.

## 3. Cost Center & Workflow Enforcements
- Standard Stores vs. Warehouses: Distribution hubs must be flagged as Warehouse; receiving outlets must enforce `Using Transit` for two-step stock movement verification.
- Stock Take Date Locking: `Do not Populate Date in Inventory Counts by Default` must remain active to prevent historical back-dating.
- Master Cost Centers: Propagate menu item links centrally from the Master Cost Center using scheduled auto-link sync jobs.

## 4. Operational Guardrails
- Treat negative menu-item link multipliers as valid. Modifier links such as "no ketchup" can add stock back, and filtering them out creates phantom variance.
- Portion variants are represented by menu levels and should be handled as part of the recipe linkage logic, not as a special-case cleanup.
- Chef-provided values such as yields, loss percentages, and portion sizes are operational facts and should be flagged for review rather than silently adjusted.
- Oracle import files are all-or-nothing. One invalid row can reject the entire payload; validate import-ready files before submitting them.
- Never fabricate missing values or silently guess a unit cost; flag the gap and keep the source traceable.

## 5. Working Approach for AI Agents
1. Start by identifying the right source file in [Centro_Data_Index.md](Centro_Data_Index.md).
2. Match the task to the relevant skill before making assumptions or transformations.
3. Preserve the original raw data; work on a copy and record material changes.
4. Keep outputs audit-friendly: explicit assumptions, clear formulas, and traceable source references.
5. Prefer derived analysis outputs in `03_Analysis/` and keep raw operational data untouched.

## 6. Relevant Skills
- [skills/centro-data-hygiene/SKILL.md](skills/centro-data-hygiene/SKILL.md) — cleaning, deduplication, and standardization of Excel data.
- [skills/centro-recipe-costing/SKILL.md](skills/centro-recipe-costing/SKILL.md) — recipe costing and food cost calculations.
- [skills/centro-cogs-variance/SKILL.md](skills/centro-cogs-variance/SKILL.md) — theoretical vs actual usage, COGS, and variance analysis.
- [skills/oracle-im-import-format/SKILL.md](skills/oracle-im-import-format/SKILL.md) — Oracle Inventory Management import formatting and validation.

Key Takeaway: Centralizing naming standards, currency precision (JOD 3 decimal places), and Oracle configuration rules in AGENTS.md guarantees multi-session consistency.
