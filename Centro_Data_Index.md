# Centro Restaurants — Data Index

This is the authoritative map of Centro's business data in the Qutaifan tenant.
When answering questions about Centro, use this file to determine which file is
the correct source. If two files could answer a question, the one named here wins.

Organisation: Qutaifan
Operation: Centro Restaurants
Currency: Jordanian Dinar (JOD) — 3 decimal places
Back office: Oracle Hospitality Enterprise Back Office (Reporting & Analytics, Inventory Management)

---

## Folder map

| Folder | Contains | Authority |
|---|---|---|
| `01_Reference/` | Master data. One authoritative file per subject. | **Canonical** |
| `02_Operations/` | Dated operational exports — sales, inventory, purchases, waste | Canonical for its period |
| `03_Analysis/` | Derived analysis — COGS, variance, menu engineering | Derived |
| `04_Oracle/` | Oracle documentation, import files, configuration | Reference |
| `05_Documents/` | Contracts, policies, SOPs | Reference |
| `skills/` | Copilot custom skills | Tooling |
| `_Archive/` | Superseded and historical. **Not authoritative. Do not cite.** | Excluded |

---

## Authoritative reference files

These are the single sources of truth. Any other file claiming to cover the same
subject is superseded and belongs in `_Archive/`.

| File | Subject | Status |
|---|---|---|
| `01_Reference/Centro_Item_Master.xlsx` | All inventory items, units, item groups, costs | to be established |
| `01_Reference/Centro_Recipe_Master.xlsx` | All recipes, ingredients, yields, portions | to be established |
| `01_Reference/Centro_MenuItem_Links.xlsx` | PLU to recipe/item mapping, incl. levels and modifiers | to be established |
| `01_Reference/Centro_Unit_Conversions.xlsx` | Unit conversion factors | to be established |
| `01_Reference/Centro_Cost_Centers.xlsx` | Locations, cost centers, revenue centers | to be established |

---

## Naming convention

`Centro_<Subject>_<Scope>_<YYYY-MM>.xlsx`

- Dated files: `Centro_Sales_AllLocations_2026-08.xlsx`
- Living master files carry no date: `Centro_Recipe_Master.xlsx`
- Never use `v2`, `final`, `FINAL`, `Copy of`, `Book1`, or untitled defaults
- Superseded files get a `SUPERSEDED_` prefix and move to `_Archive/`

---

## Data conventions

**Currency** — JOD, 3 decimal places (fils). Unit costs carry 4 decimals.
Never format Centro figures as USD or with 2 decimals.

**Units** — base units are `kg`, `g`, `L`, `ml`, `each`, `piece` (lowercase).
Recipe units (cup, tsp, portion) must carry a conversion factor to a base unit.

**Names** — Title Case, singular, general word first (`Chicken Breast Boneless`).
Arabic names live in a separate `Name (AR)` column, never mixed with English.

**Grouping hierarchy** — OverGroup (COS or Expense) → MajorGroup → ItemGroup → Item.
Cost-of-sales analysis keys off `OverGroup.Type = COS`, never off name matching.

**Chef-provided data** — loss percentages, yields, and portion sizes are operational
figures from the kitchen. Flag anomalies for review; never recalculate or correct them.

---

## Known constraints

**Oracle imports are all-or-nothing.** One invalid row rejects the entire file.
Validate against `skills/oracle-im-import-format` before importing.

**Menu item links can carry negative quantities.** Modifier links such as "no ketchup"
add stock back. Any theoretical-usage calculation must include them; filtering them
out produces systematic phantom variance that looks plausible.

**Portion variants use menu levels.** A large portion linked at level 2 with a
multiplier of 2.0 depletes two portions of the base recipe.

---

## Custom skills

| Skill | Use for |
|---|---|
| `centro-recipe-costing` | Recipe cost sheets, plate cost, food cost % |
| `centro-cogs-variance` | Theoretical vs actual usage, COGS drift |
| `oracle-im-import-format` | Preparing and validating Oracle master data imports |
| `centro-data-hygiene` | Cleaning, deduplicating, standardising data files |

---

*Last updated: 2026-08-16*
