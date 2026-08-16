# Centro Oracle Import Validation Checklist

This checklist is for Oracle Hospitality Inventory Management and related master-data files. It is designed to stop all-or-nothing batch rejection before a file is staged.

## 1. Pre-flight gate

Before any file is imported:
- Confirm the correct source file from [Centro_Data_Index.md](../Centro_Data_Index.md).
- Validate that the file is a copy, not the raw source.
- Confirm the date, scope, and cost center mapping.
- Check that no archived or superseded file is being used.

## 2. Required field and schema checks

### Core fields
- Required names are not blank.
- Item or recipe numbers are not blank or duplicated.
- Cost center references exist and are valid.
- Vendor references exist and match approved account format.
- Parent hierarchies are valid before child rows are used.

### Units
- Unit values must be lowercase and match the approved base list: `kg`, `g`, `L`, `ml`, `each`, `piece`.
- Any non-base unit requires an explicit conversion factor in the conversion master.
- Do not mix units within a column.
- Do not leave a recipe unit unconverted.

### Currency and amounts
- Reporting values use Jordanian Dinar with 3 decimals.
- Unit costs use 4 decimals.
- Do not format amounts as USD or with 2-decimal values.
- Check zero or negative values only where the business rule allows them.

### Names and text quality
- Keep names in Title Case.
- Keep Arabic in a dedicated `Name (AR)` column.
- Remove leading/trailing whitespace and double spaces.
- Reject merged cells or decorative blank rows inside the data block.
- Do not allow notes or totals within the working table.

## 3. Oracle-specific checks

### Inventory and master data
- Validate item-group, major-group, and over-group structure.
- Ensure all referenced groups exist in the same payload or in the Oracle database.
- Confirm recipe records reference valid groups and valid ingredients.
- Confirm menu item links are valid for the assigned cost center.

### Cost center configuration
- Mark distribution hubs as Warehouse where applicable.
- Use transit logic for receiving outlets that require two-step acceptance.
- Ensure the master cost center is set for propagation rules.
- Validate that menu item links will be copied correctly via scheduler jobs.

### Inventory counts
- Confirm the count date is not auto-populated unless intentionally required.
- Do not backdate inventory counts.
- Verify the count cycle and financial period constraints.

## 4. Negative quantity rule

- Modifier links such as “No Cheese” or “No Ketchup” must be kept as negative quantity links.
- Do not filter out negative values in recipe depletion logic.
- Negative modifiers are valid, especially when they reduce depletion or reverse consumption.

## 5. Recipe and variance validation

Before approval:
- Reconcile recipe ingredient quantities to the expected base units.
- Confirm each recipe unit has a conversion path.
- Check that menu-level portion multipliers match the intended variant size.
- Compare theoretical depletion with physical stock movement.
- Separate explained and unexplained variance.

## 6. Reject and escalate conditions

Reject the file immediately if:
- a required field is blank
- a unit lacks conversion support
- a row references a missing parent record
- a name breaks Oracle length or formatting rules
- a duplicate item or recipe number exists
- currency precision is incorrect
- the file contains orphan ingredient references
- negative modifier logic was stripped out incorrectly

Escalate to the process owner if:
- a chef value looks unusual but is operationally valid
- a recipe yield or loss percentage changes unexpectedly
- there are multiple possible explanations for a variance

## 7. Final release gate

A file is ready for Oracle only when:
- all required fields are populated
- units are valid and converted
- currency precision is correct
- cost centers and groups are valid
- recipe logic is preserved
- negative modifier logic is intact
- variance review is documented

If any single condition fails, the batch is not ready for import.
