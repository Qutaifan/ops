# Centro Executive Review Log — 2026-08 (All Locations)

> SIMULATED TEST DATA. All figures are pipeline-validation outputs, not production.

## 1. Top-10 Variance Drivers — 3-Way Triage

| # | Location | Ingredient | Var Value (JOD) | Var % | Root | Action |
|---|---|---|---|---|---|---|
| 1 | FoodMall | Beef, Ribeye | 53.158 | 4.4% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 2 | FoodMall | Chicken, Breast, Boneless | 49.305 | 1.5% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 3 | FoodMall | Lamb, Leg | 46.828 | 1.1% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 4 | FoodMall | Beef, Minced | 45.761 | 1.3% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 5 | FoodMall | Beef, Hot Dog | 45.100 | N/A* | Recipe Logic | Unlinked PLU consuming stock invisibly — link in Oracle Menu Item Linking detail view or de-list PLU |
| 6 | QutaifanHub | Chicken, Breast, Boneless | 29.586 | 1.6% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 7 | QutaifanHub | Lamb, Leg | 28.083 | 1.6% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 8 | QutaifanHub | Beef, Minced | 27.479 | 1.3% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |
| 9 | QutaifanHub | Beef, Hot Dog | 27.060 | N/A* | Recipe Logic | Unlinked PLU consuming stock invisibly — link in Oracle Menu Item Linking detail view or de-list PLU |
| 10 | FoodMall | Flour, Zero | 20.802 | 5.2% | Movement | Unexplained positive consumption — investigate portioning, theft, unrecorded production; confirm count cycle dates and transit status |

*N/A = zero theoretical usage — the unlinked-PLU finding itself.

## 2. Unlinked PLUs (phantom variance source)

- **Focaccia (115602)** — sold at both locations, no recipe link → flour/bread moves invisibly.
- **Hotdog (115505)** — sold at both locations, no recipe link → beef hotdog moves invisibly.

## 3. Food Cost % Red Alerts (>40%)

- None. All items within 40% on TEST specs.

Amber items (<25% or >35%): 23

## 4. Controller Next Actions

1. Replace TEST link specs with Oracle Menu Item Linking **detail** export (Recipe/Item + Qty).
2. Link or de-list Focaccia & Hotdog PLUs — currently driving unexplained variance.
3. Verify 11 placeholder item numbers (900000–900010) against live Oracle before import.
4. Re-run pipeline against real 2026-08 exports; compare against this TEST baseline.
5. For Dogs quadrant (low pop, low CM): review de-listing or re-costing.
