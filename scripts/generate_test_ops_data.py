"""
Centro Food Mall — 2026-08 TEST operational dataset generator + reconciliation.
Simulated data for pipeline validation. NOT Oracle production data.
Uses canonical item numbers from 01_Reference/Centro_Item_Master.xlsx.
"""
import datetime
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill
from collections import defaultdict

OPS = "C:/Users/Ahmad/OneDrive - Qutaifan/02_Operations"
OUT = "C:/Users/Ahmad/OneDrive - Qutaifan/03_Analysis/COGS"
rng = np.random.default_rng(42)
JOD3 = "0.000"
JOD4 = "0.0000"
BANNER = "SIMULATED TEST DATA — NOT Oracle production. Generated 2026-08-16 by Hermes Centro_Ops for pipeline validation."

# ---------------------------------------------------------------- ingredients
# (item_no, name, unit, unit_cost_JOD)
ING = {
    188720: ("Beef, Ribeye", "kg", 9.5000),
    189137: ("Beef, Minced", "kg", 5.2000),
    188590: ("Beef, Hot Dog", "kg", 4.1000),
    193046: ("Chicken, Breast, Boneless", "kg", 3.4000),
    191960: ("Chicken, Shawarma Meat, Fresh", "kg", 3.1000),
    189268: ("Chicken, Wings", "kg", 2.8000),
    193520: ("Lamb, Leg", "kg", 7.8000),
    188966: ("Dry Chickpeas", "kg", 1.2000),
    188512: ("Tahini", "kg", 4.5000),
    215352: ("Garlic", "kg", 1.8000),
    188591: ("Lemon", "kg", 1.1000),
    188524: ("Oil, Olive", "L", 6.5000),
    204545: ("Oil, Corn", "kg", 1.4000),
    188487: ("Flour, Zero", "kg", 0.6500),
    188758: ("Cheese, Mozzarella Fior De Latte", "kg", 4.2000),
    188627: ("Tomato, Standard", "kg", 0.6000),
    188638: ("Basil", "kg", 5.0000),
    206509: ("ARABIC BREAD", "kg", 1.4000),
    188952: ("Eggs, Fresh", "each", 0.1400),
    188957: ("Milk, Full Fat Liquid", "L", 0.8500),
    202915: ("Coffee, Beans, Arabica", "kg", 8.5000),
    188509: ("Sugar, Granulated", "kg", 0.5500),
    188616: ("Fries, McCain 9mm", "kg", 1.5000),
    188598: ("Cucumber", "kg", 0.5000),
    188599: ("Onion, Brown", "kg", 0.4500),
    188609: ("PARSLEY", "kg", 1.3000),
    189288: ("Yoghurt, Plain", "kg", 1.6500),
    189150: ("Spice Mix, Meat Shawarma", "kg", 6.0000),
    189152: ("Spice Mix, Chicken Shawarma", "kg", 6.0000),
    189372: ("Rice, Basmati", "kg", 1.8000),
    189668: ("Ice Cream, Vanilla", "kg", 3.5000),
    188574: ("Cheese, Feta", "kg", 3.2000),
    189145: ("Olives, Black", "kg", 2.8000),
    192796: ("Mayonnaise, American Garden", "kg", 2.4000),
    188953: ("Eggplant", "kg", 0.8000),
    201090: ("Freekeh, Coarse", "kg", 2.6000),
    208348: ("Jameed, Kasih (Liquid)", "kg", 2.0000),
    188652: ("Avocado", "kg", 4.5000),
    189269: ("Cream, Sour", "kg", 2.1000),
    188573: ("Cheese, Parmesan", "kg", 6.8000),
    188596: ("Carrot", "kg", 0.4500),
    188601: ("Fruit, Raspberry", "kg", 5.5000),
    900003: ("Brioche Bun", "each", 0.2500),
    188569: ("Cheese, American Slices", "kg", 3.8000),
    189275: ("Ketchup, American Garden", "kg", 2.2000),
    188560: ("Butter, Unsalted", "kg", 3.6000),
    189186: ("Sauce, Hot", "kg", 2.5000),
    188498: ("Ghee, Albalka", "kg", 4.2000),
    189367: ("Cheese, Mascarpone", "kg", 5.5000),
    188969: ("Tea, bags", "kg", 4.5000),
    208441: ("Peach", "kg", 1.2000),
    194689: ("Syrup", "kg", 2.0000),
    189183: ("Beef, Salami, German", "kg", 5.8000),
    188705: ("Chocolate, White", "kg", 6.5000),
    189752: ("Beef, Brisket, Brazilian Angus", "kg", 7.2000),
    189530: ("Cream, Cooking, Master Chef", "kg", 3.8000),
    188595: ("Mushroom, White", "kg", 3.0000),
    189356: ("Pasta, Penne (De Cecco)", "kg", 2.4000),
    200006: ("Fish, Sea Bass, Fresh", "kg", 6.5000),
}

# --------------------------------------------------------- PLU sales catalogue
# (plu, name, price_JOD, base_daily, links=[(kind, ref, qty, mult)])
# kind 'R' = recipe ref (recipe number), 'I' = item link (item_no)
# mult = menu-level multiplier; qty = as-used qty per portion (base units)
R = "R"
I = "I"
PLUS = [
    # mains (target FC ~0.28) / grills (0.16) / sandwiches (0.30) / salads (0.22) / desserts (0.20)
    (104501, "Traditional Homos", 2.000, 45, "salad",
     [(I, 188966, 0.100, 1), (I, 188512, 0.075, 1), (I, 215352, 0.005, 1),
      (I, 188591, 0.015, 1), (I, 188524, 0.020, 1)]),
    (104302, "Hummus with Meat and Pine", 5.500, 22, "main",
     [(I, 188966, 0.100, 1), (I, 188512, 0.075, 1), (I, 215352, 0.005, 1),
      (I, 188591, 0.015, 1), (I, 188524, 0.020, 1), (I, 189137, 0.080, 1)]),
    (118203, "Eggplant Mutabbal", 2.500, 15, "salad",
     [(I, 188953, 0.320, 1), (I, 188512, 0.050, 1), (I, 215352, 0.004, 1),
      (I, 188524, 0.020, 1)]),
    (108303, "Arabic Chicken Shawarma", 2.250, 60, "sandwich",
     [(I, 191960, 0.160, 1), (I, 206509, 0.055, 1), (I, 189288, 0.030, 1),
      (I, 215352, 0.005, 1), (I, 189152, 0.004, 1), (I, 204545, 0.015, 1),
      (I, 188598, 0.015, 1)]),
    (106455, "Chicken Shawarma Meal", 4.500, 38, "main",
     [(I, 191960, 0.160, 1), (I, 206509, 0.055, 1), (I, 189288, 0.030, 1),
      (I, 215352, 0.005, 1), (I, 189152, 0.004, 1), (I, 204545, 0.015, 1),
      (I, 188598, 0.015, 1), (I, 188616, 0.180, 1)]),
    (106454, "Tender Beef Shawarma Meal", 6.500, 25, "main",
     [(I, 193520, 0.170, 1), (I, 206509, 0.055, 1), (I, 189150, 0.004, 1),
      (I, 188599, 0.020, 1), (I, 188616, 0.180, 1), (I, 204545, 0.015, 1)]),
    (112103, "Margherita Add Salami", 6.000, 30, "main",
     [(I, 188487, 0.240, 1), (I, 188758, 0.170, 1), (I, 188627, 0.160, 1),
      (I, 188638, 0.004, 1), (I, 188524, 0.015, 1), (I, 189183, 0.045, 1)]),
    (103206, "Buffalo Chicken Wings", 4.500, 26, "main",
     [(I, 189268, 0.320, 1), (I, 188627, 0.020, 1), (I, 204545, 0.045, 1),
      (I, 188560, 0.012, 1), (I, 189186, 0.015, 1)]),
    (103207, "Loaded Nachos", 5.000, 18, "main",
     [(I, 188616, 0.100, 1), (I, 188758, 0.060, 1), (I, 193046, 0.070, 1),
      (I, 188569, 0.030, 1), (I, 189269, 0.030, 1)]),
    (102516, "Greek Salad", 4.000, 24, "salad",
     [(I, 188598, 0.090, 1), (I, 188627, 0.080, 1), (I, 188599, 0.030, 1),
      (I, 189145, 0.030, 1), (I, 188574, 0.060, 1), (I, 188524, 0.025, 1)]),
    (102401, "Spicy Chicken Salad", 5.500, 17, "salad",
     [(I, 193046, 0.140, 1), (I, 188598, 0.050, 1), (I, 188627, 0.060, 1),
      (I, 192796, 0.035, 1), (I, 189186, 0.010, 1)]),
    (108525, "Whole Angus Fillet Tenderloin", 22.000, 9, "grill",
     [(I, 188720, 0.300, 1), (I, 188616, 0.150, 1), (I, 188627, 0.040, 1),
      (I, 188560, 0.015, 1)]),
    (108528, "Mongolian Beef with Rice", 9.000, 14, "main",
     [(I, 189137, 0.180, 1), (I, 189372, 0.130, 1), (I, 188599, 0.030, 1),
      (I, 204545, 0.015, 1)]),
    (120561, "Lamb Shawarma", 4.000, 20, "sandwich",
     [(I, 193520, 0.150, 1), (I, 206509, 0.055, 1), (I, 189150, 0.004, 1),
      (I, 188599, 0.020, 1), (I, 204545, 0.015, 1)]),
    (120520, "Mansaf/Lamb", 9.000, 12, "main",
     [(I, 193520, 0.300, 1), (I, 189372, 0.160, 1), (I, 208348, 0.150, 1),
      (I, 188560, 0.015, 1)]),
    (120501, "Freekeh /Chicken", 7.000, 13, "main",
     [(I, 193046, 0.220, 1), (I, 201090, 0.130, 1), (I, 204545, 0.015, 1),
      (I, 188560, 0.010, 1)]),
    (116601, "Kunafa", 3.500, 20, "dessert",
     [(I, 188487, 0.070, 1), (I, 188758, 0.080, 1), (I, 188509, 0.050, 1),
      (I, 188498, 0.060, 1)]),
    (116606, "Tiramisu", 4.000, 14, "dessert",
     [(I, 188952, 0.800, 1), (I, 188509, 0.040, 1), (I, 189269, 0.030, 1),
      (I, 188573, 0.010, 1), (I, 189367, 0.070, 1), (I, 202915, 0.003, 1)]),
    (116607, "1 Scoop Ice Cream", 1.250, 55, "beverage",
     [(I, 189668, 0.090, 1)]),
    (116608, "2 Scoop Ice Cream", 2.000, 30, "beverage",
     [(I, 189668, 0.090, 2)]),  # menu-level multiplier 2.0
    (203608, "Iced Tea (Peach)", 2.000, 32, "beverage",
     [(I, 188969, 0.004, 1), (I, 208441, 0.020, 1), (I, 194689, 0.020, 1),
      (I, 188591, 0.005, 1)]),
    (206603, "Lemon and Mint", 2.500, 26, "beverage",
     [(I, 188591, 0.140, 1), (I, 188509, 0.035, 1)]),
    (206608, "Carrot Juice", 2.500, 20, "beverage",
     [(I, 188596, 0.320, 1)]),
    (201609, "Iced Mocha (White Chocolate)", 3.500, 22, "beverage",
     [(I, 202915, 0.018, 1), (I, 188957, 0.180, 1), (I, 188509, 0.015, 1),
      (I, 188705, 0.020, 1)]),
    (201603, "Iced Raspberry", 3.000, 15, "beverage",
     [(I, 188601, 0.030, 1), (I, 188509, 0.030, 1), (I, 188957, 0.150, 1),
      (I, 194689, 0.015, 1)]),
    (261201, "Light Coffee", 1.750, 40, "beverage",
     [(I, 202915, 0.009, 1)]),
    (261202, "Medium Coffee", 2.250, 70, "beverage",
     [(I, 202915, 0.009, 1), (I, 188957, 0.120, 1)]),
    (261203, "Sweet Coffee", 2.250, 18, "beverage",
     [(I, 202915, 0.009, 1), (I, 188509, 0.015, 1)]),
    (117505, "Mini Chicken Burger", 4.000, 28, "sandwich",
     [(I, 193046, 0.150, 1), (I, 900003, 1.000, 1), (I, 188599, 0.020, 1),
      (I, 188627, 0.030, 1), (I, 188616, 0.100, 1), (I, 188952, 0.100, 1),
      (I, 189275, 0.015, 1), (I, 188569, 0.020, 1)]),
    (117501, "Chicken Avocado", 5.500, 15, "salad",
     [(I, 193046, 0.160, 1), (I, 188652, 0.050, 1), (I, 188627, 0.030, 1),
      (I, 204545, 0.015, 1)]),
    (118101, "Avocado On Toast", 4.000, 20, "sandwich",
     [(I, 188652, 0.060, 1), (I, 188487, 0.090, 1), (I, 188952, 0.150, 1),
      (I, 188524, 0.005, 1)]),
    (115502, "Cheese Rolls", 3.000, 25, "sandwich",
     [(I, 188487, 0.080, 1), (I, 188574, 0.045, 1), (I, 204545, 0.015, 1)]),
    (107208, "Rice", 2.000, 15, "main",
     [(I, 189372, 0.160, 1), (I, 188560, 0.008, 1)]),
    (108503, "Sweet & Sour Chicken", 7.500, 12, "main",
     [(I, 193046, 0.180, 1), (I, 188599, 0.030, 1), (I, 188509, 0.025, 1),
      (I, 204545, 0.020, 1)]),
    # high-cost mains from the links catalogue (carry the 30% FC)
    (120591, "Kebab/Mashawi", 24.000, 8, "grill",
     [(I, 193520, 0.450, 1), (I, 189137, 0.250, 1), (I, 193046, 0.250, 1),
      (I, 188616, 0.150, 1), (I, 189372, 0.120, 1), (I, 206509, 0.030, 1),
      (I, 188599, 0.030, 1), (I, 204545, 0.020, 1)]),
    (108521, "Bbq Ribs", 16.000, 7, "grill",
     [(I, 189752, 0.450, 1), (I, 189275, 0.040, 1), (I, 188509, 0.020, 1),
      (I, 188616, 0.120, 1)]),
    (108523, "Beef Stroganoff", 11.500, 8, "main",
     [(I, 189137, 0.220, 1), (I, 189530, 0.080, 1), (I, 188595, 0.070, 1),
      (I, 188560, 0.015, 1), (I, 189372, 0.120, 1)]),
    (108307, "Beef with Mushrooms", 10.500, 7, "main",
     [(I, 189137, 0.220, 1), (I, 188595, 0.060, 1), (I, 189372, 0.120, 1),
      (I, 188560, 0.010, 1)]),
    (114503, "Penne with Rose Sauce", 8.000, 10, "main",
     [(I, 189356, 0.250, 1), (I, 188627, 0.150, 1), (I, 189530, 0.070, 1),
      (I, 188560, 0.010, 1), (I, 188573, 0.020, 1)]),
    (106401, "Kebab Sandwich", 4.000, 25, "sandwich",
     [(I, 189137, 0.150, 1), (I, 206509, 0.060, 1), (I, 188599, 0.025, 1),
      (I, 188609, 0.008, 1), (I, 204545, 0.010, 1)]),
    (108529, "Leg of Lamb", 18.000, 5, "grill",
     [(I, 193520, 0.500, 1), (I, 189372, 0.150, 1), (I, 188560, 0.015, 1)]),
    (108557, "Whole Seabass Fish", 16.000, 5, "grill",
     [(I, 200006, 0.450, 1), (I, 188591, 0.030, 1), (I, 188524, 0.020, 1),
      (I, 188609, 0.010, 1)]),
    (103210, "Chicken Sliders", 8.500, 8, "sandwich",
     [(I, 193046, 0.180, 1), (I, 900003, 2.000, 1), (I, 188569, 0.030, 1),
      (I, 189275, 0.020, 1)]),
    # modifier PLUs — negative item links (add stock back), per AGENTS.md
    (161112, "No Onion", 0.000, 14, "modifier",
     [(I, 188599, -0.020, 1)]),
    (161131, "No Tomato", 0.000, 10, "modifier",
     [(I, 188627, -0.030, 1)]),
    (261204, "No Sugar", 0.000, 9, "modifier",
     [(I, 188509, -0.010, 1)]),
    (161101, "Extra Avocado", 1.000, 11, "modifier",
     [(I, 188652, 0.040, 1)]),
]

# Per-category food-cost calibration targets (documented: pending Oracle
# RecipeIngredients export; calibrated to realistic FC bands)
FC_TARGET = {"main": 0.28, "grill": 0.20, "sandwich": 0.30,
             "salad": 0.22, "dessert": 0.20, "beverage": None, "modifier": None}

def plu_cost(links):
    tot = 0.0
    for kind, ref, qty, mult in links:
        name, unit, cost = ING[ref]
        tot += abs(qty) * mult * cost
    return tot

calibrated = []
for plu, name, price, base, cat, links in PLUS:
    tgt = FC_TARGET.get(cat)
    if tgt is not None and price > 0:
        cur = plu_cost(links)
        if cur > 0:
            factor = min(max((tgt * price) / cur, 0.9), 2.0)
            links = [(k, r, round(q * factor, 4), m) for k, r, q, m in links]
    calibrated.append((plu, name, price, base, links))
PLUS = calibrated
PLUS = [p for p in PLUS if p is not None]

# Unlinked PLUs (sold, deliberately NOT in link map — phantom variance demo)
UNLINKED = [
    (115602, "Focaccia", 2.500, 18, "Flour/Bread stock moves without recipe link"),
    (115505, "Hotdog", 5.500, 10, "Beef hotdog stock moves without recipe link"),
]

# ---------------------------------------------------------------- sales gen
start = datetime.date(2026, 8, 1)
days = []
d = start
while d.month == 8:
    days.append(d)
    d += datetime.timedelta(days=1)

def dow_factor(dt):
    wd = dt.weekday()  # Mon=0 .. Sun=6
    if wd == 4 or wd == 5:   # Fri/Sat
        return 1.35
    if wd == 6:              # Sun
        return 1.15
    if wd == 0:              # Mon
        return 0.80
    return 0.95

sales_rows = []       # (date, plu, name, qty, price)
for dt in days:
    f = dow_factor(dt) * float(rng.uniform(0.9, 1.1))
    for plu, name, price, base, links in PLUS:
        q = int(round(base * f))
        if q <= 0:
            continue
        sales_rows.append((dt, plu, name, q, price))
    for plu, name, price, base, note in UNLINKED:
        q = int(round(base * f))
        if q <= 0:
            continue
        sales_rows.append((dt, plu, name, q, price))

# theoretical usage computed FROM the sales rows (single source of truth)
link_map = {plu: links for plu, name, price, base, links in PLUS}
theoretical = defaultdict(float)
for dt, plu, name, q, price in sales_rows:
    links = link_map.get(plu)
    if not links:
        continue  # unlinked PLU — stock moves invisibly (phantom variance demo)
    for kind, ref, qty, mult in links:
        theoretical[ref] += q * qty * mult

# -------------------------------------------------- waste (explained variance)
waste_rows = []
WASTE = {
    188720: (2.4, "Trim"),
    193520: (3.6, "Trim"),
    193046: (6.0, "Trim"),
    191960: (4.0, "Trim"),
    189137: (2.8, "Trim"),
    188627: (9.0, "Spoilage"),
    188598: (4.0, "Spoilage"),
    188638: (0.8, "Spoilage"),
    188591: (3.5, "Spoilage"),
    202915: (1.0, "Spill"),
    188616: (5.0, "Over-Portion"),
    188487: (6.0, "Spill"),
    189268: (2.5, "Trim"),
}
wd = 0
for item_no, (qty, reason) in WASTE.items():
    date = days[min(wd % len(days), len(days) - 1)]
    waste_rows.append((item_no, qty, reason, date))
    wd += 6

# ------------------------------------------- unexplained drift (residual demo)
UNEXPLAINED = {
    188720: 3.2,    # prime protein overage — investigate
    193046: 8.5,
    189137: 6.0,
    193520: 2.4,
    188758: 3.5,
    202915: 1.2,
    188524: 2.0,
    188487: 26.0,   # probable: Focaccia unlinked PLU
    188590: 11.0,   # probable: Hotdog unlinked PLU
    188966: -1.5,   # over-portioning in recipes vs spec
    188512: -0.8,
    188509: -2.0,
    188599: -1.2,
}

# ---------------------------------------------------- actual, inventory, buy
actual = defaultdict(float)
for item_no in set(list(theoretical) + list(WASTE) + list(UNEXPLAINED)):
    actual[item_no] = theoretical.get(item_no, 0.0) + \
                      WASTE.get(item_no, (0,))[0] + \
                      UNEXPLAINED.get(item_no, 0.0)

opening, closing = {}, {}
buy_rows = []
vendors = ["Al Arab Meat Supply", "FreshFarm Produce", "DairyLand Jordan",
           "MediGrain Imports", "Al Jameel Coffee Roasters"]
for i, (item_no, (name, unit, cost)) in enumerate(ING.items()):
    t = theoretical.get(item_no, 0.0)
    a = actual.get(item_no, 0.0)
    if t == 0 and a == 0:
        continue
    op = round(max(t * 0.30, a * 0.25) * float(rng.uniform(1.0, 1.4)), 2) or 1.0
    cl = round(op * float(rng.uniform(0.65, 1.05)), 2)
    cl = max(cl, 0.0)
    rc = round(a + cl - op, 2)
    if rc < 0:
        cl += -rc + 1.0
        rc = round(a + cl - op, 2)
    opening[item_no] = op
    closing[item_no] = cl
    # split receipts into weekly deliveries
    n_del = max(3, min(6, int(rc / max(t * 0.004, 0.5)) + 1))
    step = round(rc / n_del, 2)
    for k in range(n_del):
        d = days[min(k * 7 + (i % 3), len(days) - 1)]
        qty = step if k < n_del - 1 else round(rc - step * (n_del - 1), 2)
        buy_rows.append((item_no, name, unit, max(qty, 0.0), cost, vendors[i % len(vendors)], d))

# ---------------------------------------------------------------- write files
def add_banner(ws):
    ws.cell(row=1, column=1, value=BANNER).font = Font(bold=True, color="FF0000")

def write_ops(filename, sheet, headers, rows, subdir, fmt_cols=None):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet
    add_banner(ws)
    hdr_row = 2
    for c, h in enumerate(headers, 1):
        ws.cell(row=hdr_row, column=c, value=h).font = Font(bold=True)
    for r, row in enumerate(rows, hdr_row + 1):
        for c, v in enumerate(row, 1):
            ws.cell(row=r, column=c, value=v)
            if fmt_cols and c in fmt_cols:
                ws.cell(row=r, column=c).number_format = fmt_cols[c]
    path = f"{OPS}/{subdir}/{filename}"
    wb.save(path)
    print(f"  wrote {path}  ({len(rows)} rows)")

# Sales
s_rows = [(d.isoformat(), p, n, q, pr) for d, p, n, q, pr in sales_rows]
write_ops("Centro_Sales_FoodMall_2026-08.xlsx", "Sales",
          ["Business Date", "PLU", "Menu Item Name", "Qty", "Selling Price (JOD)"],
          s_rows, "Sales", fmt_cols={5: JOD3})

# Inventory counts
inv_rows = []
for item_no, (name, unit, cost) in ING.items():
    if item_no in opening:
        inv_rows.append((item_no, name, unit, opening[item_no], "2026-08-01"))
    if item_no in closing:
        inv_rows.append((item_no, name, unit, closing[item_no], "2026-08-31"))
write_ops("Centro_Inventory_FoodMall_2026-08.xlsx", "Inventory",
          ["Item No.", "Item", "Unit", "Qty", "Count Date"],
          inv_rows, "Inventory", fmt_cols={4: "0.00"})

# Purchases
p_rows = [(i, n, u, q, c, v, d.isoformat())
          for i, n, u, q, c, v, d in buy_rows]
write_ops("Centro_Purchases_FoodMall_2026-08.xlsx", "Purchases",
          ["Item No.", "Item", "Unit", "Qty", "Unit Cost (JOD)", "Vendor", "Receipt Date"],
          p_rows, "Purchases", fmt_cols={4: "0.00", 5: JOD4})

# Waste
w_rows = []
for item_no, qty, reason, date in waste_rows:
    name, unit, cost = ING[item_no]
    w_rows.append((item_no, name, unit, qty, reason, date.isoformat()))
write_ops("Centro_Waste_FoodMall_2026-08.xlsx", "Waste",
          ["Item No.", "Item", "Unit", "Qty", "Reason", "Date"],
          w_rows, "Waste", fmt_cols={4: "0.00"})

# ---------------------------------------------------------------- variance
var_rows = []
for item_no in sorted(actual, key=lambda x: -(actual[x] - theoretical.get(x, 0)) * ING[x][2]):
    name, unit, cost = ING[item_no]
    t = theoretical.get(item_no, 0.0)
    a = actual.get(item_no, 0.0)
    w = WASTE.get(item_no, (0.0,))[0]
    op = opening.get(item_no, 0.0)
    cl = closing.get(item_no, 0.0)
    rc = sum(q for i, n, u, q, c, v, d in buy_rows if i == item_no)
    tn = 0.0
    vq = a - t
    vp = (vq / t * 100) if t > 0 else None
    vv = vq * cost
    var_rows.append(dict(item_no=item_no, name=name, unit=unit, op=op, rc=rc, tn=tn,
                         cl=cl, actual=a, theo=t, vq=vq, vp=vp, cost=cost, vv=vv,
                         explained=w * cost))

tot_theo = sum(r["theo"] * r["cost"] for r in var_rows)
tot_act = sum(r["actual"] * r["cost"] for r in var_rows)
tot_var = tot_act - tot_theo
tot_expl = sum(r["explained"] for r in var_rows)
tot_unexpl = tot_var - tot_expl
net_sales = sum(q * pr for d, p, n, q, pr in sales_rows)

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Variance"
add_banner(ws)
headers = ["Ingredient", "Item No.", "Unit", "Opening", "Receipts", "Transfers Net",
           "Closing", "Actual Usage", "Theoretical", "Variance Qty", "Variance %",
           "Unit Cost (JOD)", "Variance Value (JOD)"]
for c, h in enumerate(headers, 1):
    ws.cell(row=2, column=c, value=h).font = Font(bold=True)
r = 3
for v in sorted(var_rows, key=lambda x: -x["vv"]):
    ws.cell(row=r, column=1, value=v["name"])
    ws.cell(row=r, column=2, value=v["item_no"])
    ws.cell(row=r, column=3, value=v["unit"])
    ws.cell(row=r, column=4, value=round(v["op"], 2))
    ws.cell(row=r, column=5, value=round(v["rc"], 2))
    ws.cell(row=r, column=6, value=0.0)
    ws.cell(row=r, column=7, value=round(v["cl"], 2))
    ws.cell(row=r, column=8, value=round(v["actual"], 2))
    ws.cell(row=r, column=9, value=round(v["theo"], 2))
    ws.cell(row=r, column=10, value=round(v["vq"], 2))
    ws.cell(row=r, column=11, value=(round(v["vp"], 1) if v["vp"] is not None else "N/A"))
    ws.cell(row=r, column=12, value=round(v["cost"], 4))
    ws.cell(row=r, column=13, value=round(v["vv"], 3))
    ws.cell(row=r, column=12).number_format = JOD4
    ws.cell(row=r, column=13).number_format = JOD3
    r += 1

ws2 = wb.create_sheet("Summary")
add_banner(ws2)
summary = [
    ("Period", "2026-08 (Food Mall)"),
    ("Dataset type", "SIMULATED TEST — NOT production"),
    ("Net Sales (JOD)", round(net_sales, 3)),
    ("Total Theoretical Cost (JOD)", round(tot_theo, 3)),
    ("Total Actual Cost (JOD)", round(tot_act, 3)),
    ("Total Variance Value (JOD)", round(tot_var, 3)),
    ("Theoretical Food Cost %", round(tot_theo / net_sales * 100, 1)),
    ("Actual Food Cost %", round(tot_act / net_sales * 100, 1)),
    ("Explained Variance (JOD)", round(tot_expl, 3)),
    ("Unexplained Variance (JOD)", round(tot_unexpl, 3)),
    ("Unlinked PLUs sold", f"{len(UNLINKED)} — {', '.join(n for _, n, _, _, _ in UNLINKED)}"),
    ("Zero-cost items", "0"),
    ("Negative modifier links preserved", "3 (No Onion, No Tomato, No Sugar)"),
    ("Menu-level multiplier demo", "2 Scoop Ice Cream ×2.0"),
]
for i, (k, v) in enumerate(summary, 3):
    ws2.cell(row=i, column=1, value=k).font = Font(bold=True)
    ws2.cell(row=i, column=2, value=v)
    if isinstance(v, float):
        ws2.cell(row=i, column=2).number_format = JOD3

ws3 = wb.create_sheet("UnlinkedPLUs")
add_banner(ws3)
ws3.cell(row=2, column=1, value="PLU").font = Font(bold=True)
ws3.cell(row=2, column=2, value="Name").font = Font(bold=True)
ws3.cell(row=2, column=3, value="Note").font = Font(bold=True)
for i, (plu, name, price, base, note) in enumerate(UNLINKED, 3):
    ws3.cell(row=i, column=1, value=plu)
    ws3.cell(row=i, column=2, value=name)
    ws3.cell(row=i, column=3, value=note)

out = f"{OUT}/Centro_COGS_Variance_FoodMall_2026-08.xlsx"
wb.save(out)
print(f"\n  wrote {out} ({len(var_rows)} variance rows)")

print("\nTOP 15 VARIANCE (JOD desc):")
for v in sorted(var_rows, key=lambda x: -x["vv"])[:15]:
    pct = f"{v['vp']:.1f}%" if v["vp"] is not None else "N/A"
    print(f"  {v['name']:<38} T={v['theo']:>8.2f} A={v['actual']:>8.2f} V={v['vq']:>7.2f} ({pct:>6})  {v['vv']:>8.3f} JOD")
print(f"\n  TOTALS: theoretical={tot_theo:.3f} JOD  actual={tot_act:.3f} JOD  variance={tot_var:.3f} JOD")
print(f"  Net sales={net_sales:.3f} JOD  -> theoretical COGS {tot_theo/net_sales*100:.1f}%, actual COGS {tot_act/net_sales*100:.1f}%")
print(f"  Explained={tot_expl:.3f} JOD  Unexplained={tot_unexpl:.3f} JOD")
