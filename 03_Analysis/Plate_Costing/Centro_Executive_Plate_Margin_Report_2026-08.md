# Centro Executive Plate Margin Report — 2026-08

> TEST-COSTED: ingredient lines & unit costs are SIMULATED. Recipe/portion metadata is canonical Oracle.

## 1. Top 10 Highest-Cost Dishes (Cost per Portion, JOD)

| # | Menu Item | Group | Cost/Portion | Price | FC% | CM | Band |
|---|---|---|---|---|---|---|---|
| 1 | Kebab/Mashawi | Grill (Steaks/Burgers) | 5.231 | 24.000 | 21.8% | 18.769 | AMBER |
| 2 | Whole Angus Fillet Tenderloin | Grill (Steaks/Burgers) | 4.038 | 22.000 | 18.4% | 17.962 | AMBER |
| 3 | Leg of Lamb | Grill (Steaks/Burgers) | 3.588 | 18.000 | 19.9% | 14.412 | AMBER |
| 4 | Beef Stroganoff | Lebanese (Hot/Cold) | 3.072 | 11.500 | 26.7% | 8.428 | OPTIMAL |
| 5 | Whole Seabass Fish | Grill (Steaks/Burgers) | 3.010 | 16.000 | 18.8% | 12.990 | AMBER |
| 6 | Bbq Ribs | Grill (Steaks/Burgers) | 3.001 | 16.000 | 18.8% | 12.999 | AMBER |
| 7 | Beef with Mushrooms | Lebanese (Hot/Cold) | 2.790 | 10.500 | 26.6% | 7.710 | OPTIMAL |
| 8 | Mansaf/Lamb | Lebanese (Hot/Cold) | 2.548 | 9.000 | 28.3% | 6.452 | OPTIMAL |
| 9 | Chicken Sliders | Lebanese (Hot/Cold) | 2.440 | 8.500 | 28.7% | 6.060 | OPTIMAL |
| 10 | Mongolian Beef with Rice | Lebanese (Hot/Cold) | 2.290 | 9.000 | 25.4% | 6.710 | OPTIMAL |

## 2. Margin Threshold Classification

- OPTIMAL (25–35%): 20  |  AMBER: 24  |  RED (>40%): 0

### RED: none

### AMBER — Margin Squeeze (35–40%) or High-Margin (<25%):
- Eggplant Mutabbal — FC 21.5%, CM 1.963 JOD
- Greek Salad — FC 21.1%, CM 3.155 JOD
- Spicy Chicken Salad — FC 20.8%, CM 4.353 JOD
- Whole Angus Fillet Tenderloin — FC 18.4%, CM 17.962 JOD
- Kunafa — FC 19.6%, CM 2.813 JOD
- Tiramisu — FC 19.6%, CM 3.215 JOD
- 1 Scoop Ice Cream — FC 24.7%, CM 0.941 JOD
- Iced Tea (Peach) — FC 4.3%, CM 1.915 JOD
- Lemon and Mint — FC 6.6%, CM 2.335 JOD
- Carrot Juice — FC 5.5%, CM 2.363 JOD
- Iced Mocha (White Chocolate) — FC 12.5%, CM 3.063 JOD
- Iced Raspberry — FC 11.1%, CM 2.667 JOD
- Light Coffee — FC 4.3%, CM 1.674 JOD
- Medium Coffee — FC 7.8%, CM 2.074 JOD
- Sweet Coffee — FC 3.7%, CM 2.166 JOD
- Chicken Avocado — FC 20.8%, CM 4.357 JOD
- Avocado On Toast — FC 18.3%, CM 3.268 JOD
- Cheese Rolls — FC 14.2%, CM 2.574 JOD
- Sweet & Sour Chicken — FC 16.8%, CM 6.242 JOD
- Kebab/Mashawi — FC 21.8%, CM 18.769 JOD
- Bbq Ribs — FC 18.8%, CM 12.999 JOD
- Leg of Lamb — FC 19.9%, CM 14.412 JOD
- Whole Seabass Fish — FC 18.8%, CM 12.990 JOD
- Extra Avocado — FC 17.1%, CM 0.829 JOD

## 3. Price Adjustment Recommendations (target FC 30%)

| Menu Item | Current Price | Current FC% | Suggested Price | Delta |
|---|---|---|---|---|

## 4. Sub-Recipe Hierarchy Map

- **Pizza Dough** — 0.216 JOD/portion (Flour, Zero 0.238kg, Oil, Olive 0.009L)
  → consumed by PLUs: 112103
- **Garlic Sauce** — 0.057 JOD/portion (Yoghurt, Plain 0.029kg, Garlic 0.005kg)
  → consumed by PLUs: 108303, 106455
- **Hummus Base** — 0.601 JOD/portion (Dry Chickpeas 0.099kg, Tahini 0.074kg, Garlic 0.005kg, Lemon 0.014kg, Oil, Olive 0.019L)
  → consumed by PLUs: 104501, 104302
- **Fries, Prepared** — 0.236 JOD/portion (Fries, McCain 9mm 0.157kg)
  → consumed by PLUs: 106455, 106454, 108525, 117505, 120591, 108521

## 5. Data Gaps & Escalations

- 278 of 287 canonical recipes are unmatched to a costed spec (no Oracle RecipeIngredients export) — flagged in MissingSpecRecipes sheet.
- Unit costs are TEST (vendor price book pending) — 4-decimal JOD enforced.
- Sub-recipe compositions are TEST illustrations.

## 6. RED-Trigger Sensitivity (cost inflation needed to reach >40% FC)

| Menu Item | Current FC% | Cost inflation to RED |
|---|---|---|
| 2 Scoop Ice Cream | 30.9% | +29.4% |
| Freekeh /Chicken | 30.4% | +31.6% |
| Chicken Sliders | 28.7% | +39.4% |
| Arabic Chicken Shawarma | 28.5% | +40.4% |
| Mansaf/Lamb | 28.3% | +41.3% |
| Mini Chicken Burger | 28.3% | +41.3% |
| Kebab Sandwich | 28.3% | +41.3% |
| Lamb Shawarma | 28.3% | +41.3% |
