# Centro Oracle FAQ

## 1. What is the correct source of truth?
Use [Centro_Data_Index.md](../Centro_Data_Index.md). It defines which files are authoritative, which are operational, and which are derived analysis.

## 2. What folder should I use for a file?
- `01_Reference/` for master files
- `02_Operations/` for dated operational files
- `03_Analysis/` for derived analysis outputs
- `04_Oracle/` for Oracle docs and import artifacts
- `05_Documents/` for working procedure documents

## 3. Can I use numbers with 2 decimal places for JOD?
No. For Centro work, use JOD with 3 decimal places for reporting values and 4 decimal places for unit costs.

## 4. Are negative modifier links valid?
Yes. Modifier links such as “No Ketchup” can legitimately be negative and should remain in the logic.

## 5. Why must I preserve negative modifier links?
Removing them creates phantom variance and misstates usage.

## 6. What is the rule for units?
Base units are limited to `kg`, `g`, `L`, `ml`, `each`, and `piece`. Any other unit requires a valid conversion factor.

## 7. What if a recipe or item has a missing cost?
Do not guess. Flag the missing value and keep it traceable.

## 8. What if the issue is a chef-provided yield or loss number?
Flag it for review. Do not silently adjust a kitchen-provided fact.

## 9. Are Oracle import files forgiving?
No. Oracle uses an all-or-nothing validation model. One invalid row can reject the whole batch.

## 10. What should I check before importing data?
Validate schema, required fields, unit conversion, cost precision, hierarchy, cost centers, and recipe links.

## 11. What is the correct approach to a variance review?
Calculate theoretical usage, compare it to actual movement, then separate explained versus unexplained variance.

## 12. Can I clean or overwrite source files in place?
No. Always work from a copy and keep the original source intact.

## 13. What should I do if a variance is not explained?
Document the issue, keep the source trail, and escalate for review rather than forcing a silent fix.

## 14. Why is cost center configuration critical?
Cost center logic impacts stock flow, transfer behavior, menu link propagation, and period control.

## 15. What is the purpose of the master cost center?
It centralizes menu item link setup so assigned cost centers can inherit the same linkage logic through a scheduled job.

## 16. What is the standard around inventory count dates?
Dates should not be auto-populated by default. This prevents historical back-dating.

## 17. What is the role of Reporting and Analytics?
It provides operational reporting, summary analysis, COGS visibility, and transaction-level audit support.

## 18. What is the role of Forecasting and Budget?
It helps plan future operational demand and evaluate forecast performance.

## 19. What is the role of Labor Management?
It supports HR administration, staffing, forecasting, pay rules, and schedule management.

## 20. Where should I go when I need a process answer?
Start with [Centro_Data_Index.md](../Centro_Data_Index.md), then use the relevant working document in [05_Documents](.) and the Oracle reference docs in [04_Oracle/Documentation](../04_Oracle/Documentation/).
