# Centro Oracle Knowledge Base

This knowledge base is assembled from the Oracle Hospitality reference documents used in this workspace and tailored to Centro Restaurants operations in Qutaifan.

## Source documents

- [../04_Oracle/Documentation/e65823.md](../04_Oracle/Documentation/e65823.md) — Oracle Hospitality Reporting and Analytics Advanced, Release 8.5.0
- [../04_Oracle/Documentation/e66666.md](../04_Oracle/Documentation/e66666.md) — Oracle Hospitality Inventory Management User Manual, Release 8.5
- [../04_Oracle/Documentation/e70169.md](../04_Oracle/Documentation/e70169.md) — Oracle Hospitality Reporting and Analytics User Guide, Release 8.5.1
- [../04_Oracle/Documentation/e72216.md](../04_Oracle/Documentation/e72216.md) — Oracle Hospitality Forecasting and Budget User Guide, Release 8.5
- [../04_Oracle/Documentation/e77654.md](../04_Oracle/Documentation/e77654.md) — Oracle Hospitality Labor Management User Guide, Release 8.5
- [../04_Oracle/Documentation/e90996.md](../04_Oracle/Documentation/e90996.md) — Oracle Hospitality Labor Management Scheduler API reference

---

## 1. Required operational rules for Centro

These are the non-negotiable rules that should shape all work in this project.

### 1.1 File and source authority
- Use [Centro_Data_Index.md](../Centro_Data_Index.md) as the authoritative map for what each file means.
- Canonical master files belong in `01_Reference/`.
- Dated operational exports belong in `02_Operations/`.
- Derived analysis belongs in `03_Analysis/`.
- Oracle documentation and import artifacts belong in `04_Oracle/`.
- Never cite or rely on files in `_Archive/`.

### 1.2 Oracle data integrity
- JOD reporting values use 3 decimal places; unit costs use 4 decimal places.
- Base units are restricted to `kg`, `g`, `L`, `ml`, `each`, and `piece`.
- Any non-base unit must have a valid conversion factor defined in the conversion file.
- Negative quantity modifier links are valid and must be retained.
- Portion variants are managed by menu levels, not by ad hoc cleanup.
- Oracle imports are all-or-nothing; one invalid row can reject the whole batch.

### 1.3 Cost center governance
- Standard stores and distribution warehouses must be configured appropriately in Oracle.
- Distribution hubs should be flagged as warehouses.
- Receiving outlets should use transit logic for two-step stock acceptance.
- Master cost centers should propagate menu item link updates to assigned cost centers through scheduled auto-link jobs.
- Inventory count dates should not be auto-populated by default in order to avoid back-dating.

### 1.4 Variance discipline
- Theoretical depletion must be reconciled against physical inventory activity.
- Modifier links such as “No Cheese” or “No Ketchup” offset recipe depletion and should remain negative when applicable.
- Do not silently remove negatives; doing so creates phantom variance.
- Differences between theoretical and actual usage should be separated into explained and unexplained variance.

---

## 2. Oracle modules and what they do

### 2.1 Reporting and Analytics
Oracle Reporting and Analytics gives operational visibility across sales, labor, COGS, performance, and transaction detail.

Key themes from the guides:
- Standard and custom report execution
- Exporting report output for analysis
- Daily operations and summary reporting
- Cost of goods sold and sales mix views
- Audit and analysis queries for transaction traceability
- Microsoft Excel/iQuery integration for custom reporting

Operational implication for Centro:
- Use Reporting and Analytics to verify sales patterns, cost performance, and operational variances using the same data logic as the Oracle back office.
- Keep report outputs traceable back to source files and inventory data.

### 2.2 Inventory Management
Oracle Inventory Management is the operational core for cost center control, purchasing, recipe linking, transfers, and counts.

Key themes from the Inventory Management guide:
- Cost centers and master cost centers
- Menu item auto-link from master cost centers to assigned cost centers
- Using transit for receiving and transfer control
- Vendor price variance review and rejection
- Recipe quantities and ingredient deletion control
- Inventory count configuration and manual date selection
- Suspended inventory documents and item group or storage location detail

Operational implication for Centro:
- Cost center setup and menu link propagation must be treated as configuration discipline, not data cleanup.
- Inventory count date locking is important to prevent historical back-dating and audit drift.

### 2.3 Forecasting and Budget
Oracle Forecasting and Budget supports operational planning and performance evaluation against expected demand.

Key themes from the guide:
- Manual and automated forecast creation
- Forecast approval workflows
- Forecast profile configuration
- Historical seed data and performance evaluation
- Event-based impact modeling and future planning
- Variance thresholds used to rate forecast performance

Operational implication for Centro:
- Forecasting should be used as a planning baseline, not as a substitute for stock count reconciliation.
- The model should be calibrated to actual sales behavior and location-specific drivers.

### 2.4 Labor Management
Oracle Labor Management covers HR administration, forecasting, scheduling, and payroll-related operational planning.

Key themes from the guide:
- Labor and forecasting reason codes
- User roles, privileges, and access management
- Employee administration and change tracking
- Human resources and payroll configuration
- Time clock and schedule integration
- Forecasting support for staffing requirements

Operational implication for Centro:
- Labor data is part of operational planning and should be governed with the same discipline as sales and inventory data.
- Schedule uploads and employee records must be treated as controlled master data.

### 2.5 Labor Management Scheduler API
The Scheduler API enables schedule upload and integration with external systems.

Key API themes:
- Upload and import schedule data into Labor Management
- Interface with external scheduling systems
- Control schedule creation and enforcement at clock-in/out points

Operational implication for Centro:
- Any labor scheduling integration should preserve data integrity and be validated before upload.

---

## 3. Working rules for this project

### 3.1 Required data handling rules
- Keep original source data intact and operate on copies.
- Never overwrite master files in place.
- Track material corrections in a traceable log.
- Do not fill blank values with guesses.
- Do not silently “fix” chef-provided values such as yields, loss percentages, or portion sizes.
- Do not merge near-duplicate records without review.

### 3.2 Reporting and audit mindset
- Every operational number should be able to trace back to a source record or logic rule.
- When variance appears, determine whether it is explained by pricing, recipes, transfers, or actual count differences.
- Present variance with direction and context, not as a single flat percentage.

### 3.3 Oracle trust model
- Treat every import as a controlled batch.
- Validate schema, units, conversion factors, currency precision, required fields, and category references before staging.
- Avoid ambiguous master data because Oracle will reject the entire payload if a single row is invalid.

---

## 4. Project-specific synthesis for Centro

### 4.1 Inventory and recipe control
Centro’s inventory and recipe logic should center on:
- recipe master references
- menu item linking by cost center
- item and recipe unit conversions
- valid ingredient and modifier treatment
- reconciliation of theoretical usage and actual counts

### 4.2 Sales and COGS analysis
Oracle Reporting and Analytics supports analysis of:
- COGS by item group, summary, and detail
- sales mix
- labor analysis
- operational trends by day and day part

This aligns directly with Centro’s need to reconcile inventory movement against menu demand and product mix.

### 4.3 Forecasting and staffing consistency
Forecasting and Labor Management should support one planning model:
- expected demand from historical and event contexts
- staffing need derived from operational volume
- variance review for forecast performance
- schedule control tied to approved staffing requirements

---

## 5. Recommended next steps

1. Build a concise fact table for each Oracle entity: cost center, item, recipe, menu link, vendor, forecast profile, and labor role.
2. Map each operational workflow to the relevant Oracle module and data file in this workspace.
3. Turn this document into the master reference for subsequent SOP and import-validation guidance.
4. Add domain-specific checklists for each data handoff: imports, recipe costing, stock counts, and variance review.

This knowledge base should be treated as the operational baseline for Oracle Hospitality work in Centro, with the underlying Oracle product manuals as the authoritative technical reference layer.
