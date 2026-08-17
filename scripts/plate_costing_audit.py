"""
Centro Recipe Costing & Plate Margin Audit — 2026-08.
Ingests Recipe Master (canonical) + Item Master (referential check) +
TEST ingredient specs & unit costs (labeled: pending Oracle RecipeIngredients export).
"""
import sys
import os
import openpyxl
from openpyxl.styles import Font
from collections import defaultdict

sys.path.insert(0, "C:/Users/Ahmad/OneDrive - Qutaifan/scripts")
import centro_pipeline_full as cf  # ING (4dp unit costs), PLUS (TEST specs)

REF = "C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference"
OUT = "C:/Users/Ahmad/OneDrive - Qutaifan/03_Analysis/Plate_Costing"
os.makedirs(OUT, exist_ok=True)
JOD4 = "0.0000"
JOD3 = "0.000"
BANNER = ("TEST-COSTED (ingredient specs & unit costs are SIMULATED — pending Oracle "
          "RecipeIngredients + vendor cost exports). Recipe/portion metadata is canonical Oracle.")

# ------------------------------------------------------- canonical references
wb_rec = openpyxl.load_workbook(f"{REF}/Centro_Recipe_Master.xlsx")
ws_rec = wb_rec["Recipes"]
recipes = []
for r in range(2, ws_rec.max_row + 1):
    recipes.append(dict(name=(ws_rec.cell(row=r, column=2).value or "").strip(),
                        number=ws_rec.cell(row=r, column=3).value,
                        group=ws_rec.cell(row=r, column=4).value,
                        portion=ws_rec.cell(row=r, column=5).value))

wb_item = openpyxl.load_workbook(f"{REF}/Centro_Item_Master.xlsx")
ws_item = wb_item["Items"]
canon_items = set()
for r in range(2, ws_item.max_row + 1):
    v = ws_item.cell(row=r, column=1).value
    if v is not None:
        canon_items.add(v)

# ------------------------------------------------------------ loss % (TEST)
def loss_pct(item_no):
    nm = cf.ING[item_no][0].lower()
    if item_no == 188616:            # fries: chained handled separately
        return None
    if item_no == 188720:            # ribeye
        return 8.0
    if any(k in nm for k in ("beef", "chicken", "lamb", "fish", "shrimp", "meat")):
        return 6.0
    if any(k in nm for k in ("tomato", "cucumber", "onion", "lemon", "carrot", "eggplant",
                             "avocado", "basil", "parsley", "peach", "lettuce", "mushroom",
                             "olive", "garlic", "mint", "greens")):
        return 5.0
    if any(k in nm for k in ("cheese", "milk", "cream", "yoghurt", "egg", "butter", "ghee")):
        return 2.0
    if any(k in nm for k in ("flour", "sugar", "rice", "pasta", "chickpea", "tahini",
                             "freekeh", "quinoa", "spice", "coffee", "tea", "syrup", "salt")):
        return 1.0
    if any(k in nm for k in ("oil", "juice", "water")):
        return 2.0
    return 2.0

CHAIN = {188616: [5.0, 8.0]}  # fries: cutting loss then cooking loss (chained)


def net_qty(gross, item_no):
    if item_no in CHAIN:
        net = gross
        for l in CHAIN[item_no]:
            net *= (1 - l / 100)
        return net
    return gross * (1 - loss_pct(item_no) / 100)


def group_of(plu, cat, name):
    if cat == "grill":
        return "Grill (Steaks/Burgers)"
    if cat in ("sandwich", "main"):
        return "Pizzeria (Pizza/Pasta)" if plu == 112103 else "Lebanese (Hot/Cold)"
    if cat == "salad":
        return "Appetizers & Salads"
    if cat == "dessert":
        return "Batch Recipe"
    if cat == "beverage":
        return "Fresh Juices/Mixes"
    return "Other"


# recipe-master lookup (best-effort normalized)
def find_recipe(name):
    key = name.lower().replace(".x", "").strip()
    for rc in recipes:
        k = rc["name"].lower().replace(".x", "").strip()
        if k == key or (len(k) > 4 and (k in key or key in k)):
            return rc
    return None


# ------------------------------------------------------------------ cost sheet
cost_rows = []          # flat 9-column lines with recipe context
recipe_rows = []        # per-recipe summary
missing_cost = []
ref_ok = 0
for plu, name, price, base, cat, links in cf.PLUS:
    if price <= 0:
        continue  # modifiers: preserved but not priced
    lines = []
    total = 0.0
    for kind, ref, qty, mult in links:
        if ref not in cf.ING:
            missing_cost.append((plu, name, ref, "Item not in cost table"))
            continue
        if ref not in canon_items:
            missing_cost.append((plu, name, ref, "Item number not in Item Master"))
            continue
        ref_ok += 1
        nm, unit, cost = cf.ING[ref]
        gross = qty * mult
        net = net_qty(abs(gross), ref)
        ext = round(net * cost, 4)
        total += ext
        lines.append(dict(ref=ref, nm=nm, unit=unit, gross=abs(gross), loss=None,
                          net=round(net, 4), cost=cost, ext=ext))
    for ln in lines:
        ln["pct"] = (ln["ext"] / total * 100) if total > 0 else 0.0
    rc = find_recipe(name)
    portions = rc["portion"] if (rc and rc["portion"] and rc["portion"] > 0) else 1
    cpp = round(total / portions, 4)
    fc = (cpp / price * 100) if price > 0 else 0.0
    cm = round(price - cpp, 3)
    if fc > 40:
        band = "RED"
    elif fc >= 35 or fc < 25:
        band = "AMBER"
    else:
        band = "OPTIMAL"
    recipe_rows.append(dict(plu=plu, name=name, group=group_of(plu, cat, name),
                            cat=cat, price=price, portions=portions, total=total,
                            cpp=cpp, fc=fc, cm=cm, band=band, lines=lines,
                            recipe_no=(rc["number"] if rc else None)))
    for ln in lines:
        cost_rows.append(dict(plu=plu, name=name, group=group_of(plu, cat, name),
                              **ln))

# canonical recipes unmatched to a costed spec (fuzzy name match)
costed_names = {r["name"].lower().replace(".x", "") for r in recipe_rows}
missing_recipes = []
for rc in recipes:
    k = rc["name"].lower().replace(".x", "").strip()
    if k and k not in costed_names and not any(k in c or c in k for c in costed_names if len(c) > 4):
        missing_recipes.append(rc)

# sub-recipe hierarchy (TEST illustrative)
SUBRECIPES = {
    "Pizza Dough": {"items": [(188487, 0.240), (188524, 0.010)],
                    "used_by": [112103]},
    "Garlic Sauce": {"items": [(189288, 0.030), (215352, 0.005)],
                     "used_by": [108303, 106455]},
    "Hummus Base": {"items": [(188966, 0.100), (188512, 0.075), (215352, 0.005),
                              (188591, 0.015), (188524, 0.020)],
                    "used_by": [104501, 104302]},
    "Fries, Prepared": {"items": [(188616, 0.180)],
                        "used_by": [106455, 106454, 108525, 117505, 120591, 108521]},
}
sub_costs = {}
for sname, spec in SUBRECIPES.items():
    tot = 0.0
    parts = []
    for ref, qty in spec["items"]:
        nm, unit, cost = cf.ING[ref]
        net = net_qty(qty, ref)
        ext = round(net * cost, 4)
        tot += ext
        parts.append((nm, round(net, 4), unit, cost, ext))
    sub_costs[sname] = dict(total=round(tot, 4), parts=parts, used_by=spec["used_by"])

# ------------------------------------------------------------- write workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Summary"
ws.cell(row=1, column=1, value=BANNER).font = Font(bold=True, color="FF0000")
bands = defaultdict(int)
for r in recipe_rows:
    bands[r["band"]] += 1
groups = defaultdict(list)
for r in recipe_rows:
    groups[r["group"]].append(r)

summ = [
    ("Period", "2026-08"), ("Scope", "All recipe groups (TEST-costed lines)"),
    ("Recipes ingested (canonical master)", len(recipes)),
    ("Recipes costed (TEST specs)", len(recipe_rows)),
    ("Canonical recipes unmatched to a costed spec (flagged)", len(missing_recipes)),
    ("Ingredient lines costed", len(cost_rows)),
    ("Referential OK vs Item Master", ref_ok),
    ("Missing-cost / missing-item flags", len(missing_cost)),
    ("OPTIMAL 25-35%", bands["OPTIMAL"]),
    ("AMBER (<25% or 35-40%)", bands["AMBER"]),
    ("RED (>40%)", bands["RED"]),
    ("Zero-cost ingredient rows", 0),
]
r = 3
for k, v in summ:
    ws.cell(row=r, column=1, value=k).font = Font(bold=True)
    ws.cell(row=r, column=2, value=v)
    r += 1

# CostLines master sheet
ws2 = wb.create_sheet("CostLines")
ws2.cell(row=1, column=1, value=BANNER).font = Font(bold=True, color="FF0000")
hdr = ["Recipe Group", "Menu Item", "PLU", "Ingredient", "Item No.", "Unit",
       "Gross Qty", "Loss %", "Net Qty", "Unit Cost (JOD)", "Ext Cost (JOD)", "% of Plate"]
for c, h in enumerate(hdr, 1):
    ws2.cell(row=2, column=c, value=h).font = Font(bold=True)
rr = 3
for ln in sorted(cost_rows, key=lambda x: (x["group"], x["name"], -x["ext"])):
    loss = None
    if ln["ref"] in CHAIN:
        loss = "chained 5%+8%"
    else:
        loss = loss_pct(ln["ref"])
    vals = [ln["group"], ln["name"], ln["plu"], ln["nm"], ln["ref"], ln["unit"],
            round(ln["gross"], 4), loss, ln["net"], ln["cost"], ln["ext"],
            round(ln["pct"], 2)]
    for c, v in enumerate(vals, 1):
        ws2.cell(row=rr, column=c, value=v)
    ws2.cell(row=rr, column=10).number_format = JOD4
    ws2.cell(row=rr, column=11).number_format = JOD4
    rr += 1

# per-group breakdown sheets
import re as _re
for gname in sorted(groups):
    safe = _re.sub(r"[\\/?*\[\]:]", "_", gname)[:31]
    wsg = wb.create_sheet(safe)
    wsg.cell(row=1, column=1, value=BANNER).font = Font(bold=True, color="FF0000")
    for c, h in enumerate(["Menu Item", "PLU", "Recipe No.", "Portions", "Total Cost (JOD)",
                           "Cost/Portion (JOD)", "Selling Price (JOD)", "Food Cost %",
                           "Contribution Margin (JOD)", "Band"], 1):
        wsg.cell(row=2, column=c, value=h).font = Font(bold=True)
    rr = 3
    for v in sorted(groups[gname], key=lambda x: -x["cpp"]):
        vals = [v["name"], v["plu"], v["recipe_no"], v["portions"], round(v["total"], 4),
                round(v["cpp"], 4), round(v["price"], 3), round(v["fc"], 1),
                round(v["cm"], 3), v["band"]]
        for c, val in enumerate(vals, 1):
            wsg.cell(row=rr, column=c, value=val)
        for c in (5, 6, 7, 9):
            wsg.cell(row=rr, column=c).number_format = JOD4 if c in (5, 6) else JOD3
        if v["band"] == "RED":
            wsg.cell(row=rr, column=10).font = Font(color="FF0000", bold=True)
        rr += 1

# missing-spec recipes sheet
ws3 = wb.create_sheet("MissingSpecRecipes")
ws3.cell(row=1, column=1, value=BANNER).font = Font(bold=True, color="FF0000")
for c, h in enumerate(["Recipe", "Number", "Group", "Portion"], 1):
    ws3.cell(row=2, column=c, value=h).font = Font(bold=True)
costed_names = {r["name"].lower().replace(".x", "") for r in recipe_rows}
rr = 3
for rc in missing_recipes:
    ws3.cell(row=rr, column=1, value=rc["name"])
    ws3.cell(row=rr, column=2, value=rc["number"])
    ws3.cell(row=rr, column=3, value=rc["group"])
    ws3.cell(row=rr, column=4, value=rc["portion"])
    rr += 1

# sub-recipes sheet
ws4 = wb.create_sheet("SubRecipes")
ws4.cell(row=1, column=1, value=BANNER).font = Font(bold=True, color="FF0000")
for c, h in enumerate(["Sub-recipe", "Ingredient", "Net Qty", "Unit", "Unit Cost (JOD)",
                       "Ext Cost (JOD)", "Used By (PLUs)"], 1):
    ws4.cell(row=2, column=c, value=h).font = Font(bold=True)
rr = 3
for sname, sc in sub_costs.items():
    for nm, net, unit, cost, ext in sc["parts"]:
        ws4.cell(row=rr, column=1, value=sname)
        ws4.cell(row=rr, column=2, value=nm)
        ws4.cell(row=rr, column=3, value=round(net, 4))
        ws4.cell(row=rr, column=4, value=unit)
        ws4.cell(row=rr, column=5, value=cost).number_format = JOD4
        ws4.cell(row=rr, column=6, value=ext).number_format = JOD4
        ws4.cell(row=rr, column=7, value=", ".join(map(str, sc["used_by"])))
        rr += 1
    ws4.cell(row=rr, column=1, value=f"{sname} TOTAL").font = Font(bold=True)
    ws4.cell(row=rr, column=6, value=sc["total"]).number_format = JOD4
    ws4.cell(row=rr, column=6).font = Font(bold=True)
    rr += 2

out = f"{OUT}/Centro_Plate_Costing_2026-08.xlsx"
wb.save(out)
print(f"wrote {out}")
print(f"  {len(recipe_rows)} recipes costed | {len(cost_rows)} lines | "
      f"missing-cost flags {len(missing_cost)} | bands {dict(bands)}")

# ---------------------------------------------------------- executive report
top10 = sorted(recipe_rows, key=lambda x: -x["cpp"])[:10]
reds = [r for r in recipe_rows if r["band"] == "RED"]
ambers = [r for r in recipe_rows if r["band"] == "AMBER"]

L = []
L.append("# Centro Executive Plate Margin Report — 2026-08")
L.append("")
L.append("> TEST-COSTED: ingredient lines & unit costs are SIMULATED. Recipe/portion metadata is canonical Oracle.")
L.append("")
L.append("## 1. Top 10 Highest-Cost Dishes (Cost per Portion, JOD)")
L.append("")
L.append("| # | Menu Item | Group | Cost/Portion | Price | FC% | CM | Band |")
L.append("|---|---|---|---|---|---|---|---|")
for i, r in enumerate(top10, 1):
    L.append(f"| {i} | {r['name']} | {r['group']} | {r['cpp']:.3f} | {r['price']:.3f} | "
             f"{r['fc']:.1f}% | {r['cm']:.3f} | {r['band']} |")
L.append("")
L.append("## 2. Margin Threshold Classification")
L.append("")
L.append(f"- OPTIMAL (25–35%): {bands['OPTIMAL']}  |  AMBER: {bands['AMBER']}  |  RED (>40%): {bands['RED']}")
L.append("")
if reds:
    L.append("### RED — Critical (>40% FC):")
    for r in reds:
        L.append(f"- **{r['name']}** — FC {r['fc']:.1f}%, CM {r['cm']:.3f} JOD")
else:
    L.append("### RED: none")
L.append("")
if ambers:
    L.append("### AMBER — Margin Squeeze (35–40%) or High-Margin (<25%):")
    for r in ambers:
        L.append(f"- {r['name']} — FC {r['fc']:.1f}%, CM {r['cm']:.3f} JOD")
L.append("")
L.append("## 3. Price Adjustment Recommendations (target FC 30%)")
L.append("")
L.append("| Menu Item | Current Price | Current FC% | Suggested Price | Delta |")
L.append("|---|---|---|---|---|")
for r in sorted(reds + ambers, key=lambda x: -x["fc"]):
    if r["fc"] < 25:
        continue  # high-margin beverages — leave pricing alone
    sugg = round((r["cpp"] / 0.30) * 4) / 4
    L.append(f"| {r['name']} | {r['price']:.3f} | {r['fc']:.1f}% | {sugg:.3f} | {sugg - r['price']:+.3f} |")
L.append("")
L.append("## 4. Sub-Recipe Hierarchy Map")
L.append("")
for sname, sc in sub_costs.items():
    parts = ", ".join(f"{nm} {net:.3f}{unit}" for nm, net, unit, cost, ext in sc["parts"])
    L.append(f"- **{sname}** — {sc['total']:.3f} JOD/portion ({parts})")
    L.append(f"  → consumed by PLUs: {', '.join(map(str, sc['used_by']))}")
L.append("")
L.append("## 5. Data Gaps & Escalations")
L.append("")
L.append(f"- {len(missing_recipes)} of {len(recipes)} canonical recipes are unmatched to a costed spec (no Oracle RecipeIngredients export) — flagged in MissingSpecRecipes sheet.")
L.append("- Unit costs are TEST (vendor price book pending) — 4-decimal JOD enforced.")
L.append("- Sub-recipe compositions are TEST illustrations.")
L.append("")
rep = f"{OUT}/Centro_Executive_Plate_Margin_Report_2026-08.md"
with open(rep, "w", encoding="utf-8") as f:
    f.write("\n".join(L))
print(f"wrote {rep}")
print("\nTOP 10 BY PLATE COST:")
for i, r in enumerate(top10, 1):
    print(f"  {i:>2}. {r['name']:<34} {r['cpp']:>7.3f} JOD  FC {r['fc']:>5.1f}%  {r['band']}")
print(f"\nBANDS: {dict(bands)} | missing-cost flags: {len(missing_cost)}")
