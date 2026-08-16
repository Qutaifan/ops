---
name: centro-data-validation
description: Use when validating a Centro dataset before it is used for costing, variance analysis, or Oracle import. Checks required fields, unit integrity, date logic, and Oracle constraints.
---

# Centro data validation

Validate datasets before accepting them for downstream use.

Check these items:
- required fields are present
- unit values are valid and lowercase
- dates are not mis-set or defaulted
- duplicates are detected
- negative modifier links are preserved
- menu levels and multipliers are explicit
- JOD and unit-cost formatting matches the rules
- Oracle import rows are complete and valid

If a record fails validation, do not proceed with downstream stages. Flag the record and explain the blocking rule.
