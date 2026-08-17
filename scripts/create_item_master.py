import openpyxl
from openpyxl import Workbook

# Read the current data
wb = openpyxl.load_workbook('C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Item_Master.xlsx')
sheet = wb['Items']

# Unit mapping: Oracle unit number -> canonical base unit (from Units sheet)
unit_map = {}
try:
    ws_units = wb['Units']
    for r in range(2, ws_units.max_row + 1):
        num = ws_units.cell(row=r, column=1).value
        name = ws_units.cell(row=r, column=2).value
        if num is not None and name:
            unit_map[num] = str(name).strip()
except KeyError:
    pass
# Legacy name-keyed fallbacks (older export format)
for legacy_name, base in {'Kilogram': 'kg', 'Liter': 'L', 'Each': 'each', 'Portion': 'each'}.items():
    unit_map.setdefault(legacy_name, base)

# Standard base units allowed by Oracle
valid_base_units = ['kg', 'g', 'L', 'ml', 'each', 'piece']

# Collect unique item groups
item_groups = {}
group_counter = 1
for row in range(2, sheet.max_row + 1):
    ig = sheet.cell(row=row, column=3).value
    if ig and ig not in item_groups:
        item_groups[ig] = group_counter
        group_counter += 1

# Create new workbook with multiple sheets for Oracle import
wb_new = Workbook()

# ===== SHEET 1: OverGroups =====
ws_og = wb_new.active
ws_og.title = 'OverGroups'
og_headers = ['Number', 'Name', 'Type', 'Active']
for col, h in enumerate(og_headers, 1):
    ws_og.cell(row=1, column=col, value=h)

ws_og.cell(row=2, column=1, value=1)
ws_og.cell(row=2, column=2, value='Cost of Sales')
ws_og.cell(row=2, column=3, value='COS')
ws_og.cell(row=2, column=4, value=1)

ws_og.cell(row=3, column=1, value=2)
ws_og.cell(row=3, column=2, value='Expense')
ws_og.cell(row=3, column=3, value='Expense')
ws_og.cell(row=3, column=4, value=1)

# ===== SHEET 2: MajorGroups =====
ws_mg = wb_new.create_sheet('MajorGroups')
mg_headers = ['Number', 'Name', 'OverGroupNumber', 'TaxNumber', 'Active']
for col, h in enumerate(mg_headers, 1):
    ws_mg.cell(row=1, column=col, value=h)

for idx, (ig_name, ig_num) in enumerate(item_groups.items(), 1):
    ws_mg.cell(row=idx+1, column=1, value=idx)
    ws_mg.cell(row=idx+1, column=2, value=ig_name)
    ws_mg.cell(row=idx+1, column=3, value=1)  # COS OverGroup
    ws_mg.cell(row=idx+1, column=4, value=1)  # Default tax
    ws_mg.cell(row=idx+1, column=5, value=1)

major_group_map = {name: idx for idx, name in enumerate(item_groups.keys(), 1)}

# ===== SHEET 3: ItemGroups =====
ws_ig = wb_new.create_sheet('ItemGroups')
ig_headers = ['Number', 'Name', 'MajorGroupNumber', 'Active']
for col, h in enumerate(ig_headers, 1):
    ws_ig.cell(row=1, column=col, value=h)

for idx, (ig_name, ig_num) in enumerate(item_groups.items(), 1):
    ws_ig.cell(row=idx+1, column=1, value=idx)
    ws_ig.cell(row=idx+1, column=2, value=ig_name)
    ws_ig.cell(row=idx+1, column=3, value=major_group_map[ig_name])
    ws_ig.cell(row=idx+1, column=4, value=1)

item_group_number_map = {name: idx for idx, name in enumerate(item_groups.keys(), 1)}

# ===== SHEET 4: Units =====
ws_u = wb_new.create_sheet('Units')
u_headers = ['Number', 'Name', 'OrderName', 'Active', 'Conversion.Factor', 'Conversion.ToUnitNumber', 'Conversion.Operation']
for col, h in enumerate(u_headers, 1):
    ws_u.cell(row=1, column=col, value=h)

# Add base units first
base_unit_defs = [
    ('kg', 'kg', 'kg'),
    ('g', 'g', 'g'),
    ('L', 'L', 'L'),
    ('ml', 'ml', 'ml'),
    ('each', 'each', 'each'),
    ('piece', 'piece', 'piece'),
]

unit_number_map = {}
for idx, (name, order_name, base) in enumerate(base_unit_defs, 1):
    unit_number_map[name] = idx
    ws_u.cell(row=idx+1, column=1, value=idx)
    ws_u.cell(row=idx+1, column=2, value=name)
    ws_u.cell(row=idx+1, column=3, value=order_name)
    ws_u.cell(row=idx+1, column=4, value=1)
    ws_u.cell(row=idx+1, column=5, value=1)
    ws_u.cell(row=idx+1, column=6, value=idx)
    ws_u.cell(row=idx+1, column=7, value='Multiply')

# Add non-base units from data (Portion)
non_base_units = ['Portion']
for idx, name in enumerate(non_base_units, len(base_unit_defs)+1):
    unit_number_map[name] = idx
    ws_u.cell(row=idx+1, column=1, value=idx)
    ws_u.cell(row=idx+1, column=2, value=name)
    ws_u.cell(row=idx+1, column=3, value=name)
    ws_u.cell(row=idx+1, column=4, value=1)
    ws_u.cell(row=idx+1, column=5, value=1)
    ws_u.cell(row=idx+1, column=6, value=unit_number_map['each'])
    ws_u.cell(row=idx+1, column=7, value='Multiply')

# ===== SHEET 5: Items =====
ws_items = wb_new.create_sheet('Items')
item_headers = ['Number', 'Name', 'ItemGroupNumber', 'UnitNumber', 'CountInterval', 'Active']
for col, h in enumerate(item_headers, 1):
    ws_items.cell(row=1, column=col, value=h)

# CountInterval options
perishable_groups = ['Fruit', 'Vegetables', 'Frozen_Vegetables', 'Frozen Fruit', 'Herbs', 
                     'Fish', 'Shellfish', 'Chicken', 'Beef', 'Lamb', 'Turkey', 'Veal',
                     'Processed Meat', 'Cheese', 'Cream', 'Milk', 'Milk Alt', 'Eggs',
                     'Yoghurt', 'Ice Cream', 'Prepared', 'Prepared (216)', 'Juice',
                     'Baking', 'Baking-Needs', 'Canned']

# Process each item
item_rows = []
for row in range(2, sheet.max_row + 1):
    item_name = sheet.cell(row=row, column=2).value
    item_group = sheet.cell(row=row, column=3).value
    base_unit = sheet.cell(row=row, column=4).value
    store_unit = None  # current layout has no StoreUnit column (UnitConversions sheet carries store-unit links)
    item_no = sheet.cell(row=row, column=1).value
    item_type = sheet.cell(row=row, column=7).value
    
    if not item_name:
        continue
    
    if item_no is None or item_no == '' or item_no == 0:
        oracle_number = None
    else:
        oracle_number = int(item_no)
    
    std_base_unit = unit_map.get(base_unit) or (base_unit.lower() if isinstance(base_unit, str) else 'each')
    
    count_interval = 'Daily' if item_group in perishable_groups else 'Weekly'
    
    item_rows.append({
        'oracle_number': oracle_number,
        'name': item_name,
        'item_group': item_group,
        'base_unit': std_base_unit,
        'store_unit': store_unit,
        'count_interval': count_interval,
        'active': 1,
        'original_row': row
    })

# Sort by oracle number (None values last)
item_rows.sort(key=lambda x: (x['oracle_number'] is None, x['oracle_number'] or 999999))

# Assign item numbers sequentially for those missing
next_item_number = 900000
for item in item_rows:
    if item['oracle_number'] is None:
        item['oracle_number'] = next_item_number
        next_item_number += 1

# Write items
for idx, item in enumerate(item_rows, 2):
    ws_items.cell(row=idx, column=1, value=item['oracle_number'])
    ws_items.cell(row=idx, column=2, value=item['name'])
    ws_items.cell(row=idx, column=3, value=item_group_number_map.get(item['item_group'], 1))
    ws_items.cell(row=idx, column=4, value=unit_number_map.get(item['base_unit'], 5))
    ws_items.cell(row=idx, column=5, value=item['count_interval'])
    ws_items.cell(row=idx, column=6, value=item['active'])

# ===== SHEET 6: UnitConversions =====
ws_conv = wb_new.create_sheet('UnitConversions')
conv_headers = ['ItemNumber', 'BaseUnitNumber', 'StoreUnitNumber', 'ConversionFactor', 'ConversionOperation']
for col, h in enumerate(conv_headers, 1):
    ws_conv.cell(row=1, column=col, value=h)

conv_row = 2
# Preserve existing UnitConversions rows from the source master (verbatim copy;
# rebuild_and_clean_masters.py owns re-sequencing/remapping of conversions).
try:
    src_conv = wb['UnitConversions']
    for r in range(2, src_conv.max_row + 1):
        vals = [src_conv.cell(row=r, column=c).value for c in range(1, 6)]
        if all(v is None for v in vals):
            continue
        for c, v in enumerate(vals, 1):
            ws_conv.cell(row=conv_row, column=c, value=v)
        conv_row += 1
except KeyError:
    pass

# ===== SHEET 7: ValidationIssues =====
ws_issues = wb_new.create_sheet('ValidationIssues')
issue_headers = ['Row', 'Item', 'Issue', 'Severity', 'Details']
for col, h in enumerate(issue_headers, 1):
    ws_issues.cell(row=1, column=col, value=h)

issues = []
valid_count_intervals = {'Daily', 'Weekly', 'Monthly', 'Yearly', 'OnDemand', 'Never'}
for row in range(2, sheet.max_row + 1):
    item_name = sheet.cell(row=row, column=2).value
    item_group = sheet.cell(row=row, column=3).value
    base_unit = sheet.cell(row=row, column=4).value
    count_interval = sheet.cell(row=row, column=5).value
    item_no = sheet.cell(row=row, column=1).value
    
    if not item_name:
        issues.append((row, item_name, 'Empty item name', 'BLOCKING', 'Item name is required'))
        continue
    
    if len(str(item_name)) > 60:
        issues.append((row, item_name, 'Item name > 60 chars', 'BLOCKING', f'Length: {len(str(item_name))}'))
    
    if not item_group:
        issues.append((row, item_name, 'Empty item group', 'BLOCKING', 'Item group is required'))
    
    std_base_unit = unit_map.get(base_unit) or (base_unit.lower() if isinstance(base_unit, str) else 'each')
    if std_base_unit not in valid_base_units:
        issues.append((row, item_name, f'Invalid base unit: {base_unit}', 'BLOCKING', f'Must be one of: {valid_base_units}'))
    
    if count_interval not in valid_count_intervals:
        issues.append((row, item_name, f'Invalid CountInterval: {count_interval}', 'WARNING', f'Must be one of: {valid_count_intervals}'))
    
    if item_no is None or item_no == '' or item_no == 0:
        issues.append((row, item_name, 'Missing/zero item number', 'WARNING', 'Will be auto-assigned; verify with Oracle'))

for idx, (r, name, issue, severity, details) in enumerate(issues, 2):
    ws_issues.cell(row=idx, column=1, value=r)
    ws_issues.cell(row=idx, column=2, value=name)
    ws_issues.cell(row=idx, column=3, value=issue)
    ws_issues.cell(row=idx, column=4, value=severity)
    ws_issues.cell(row=idx, column=5, value=details)

# Save
output_path = 'C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Item_Master.xlsx'
wb_new.save(output_path)
print(f'Saved Oracle import-ready file to {output_path}')
print(f'Sheets: {wb_new.sheetnames}')
print(f'Total items: {len(item_rows)}')
print(f'Total issues: {len(issues)}')
blocking = sum(1 for i in issues if i[3] == 'BLOCKING')
warning = sum(1 for i in issues if i[3] == 'WARNING')
print(f'  Blocking: {blocking}, Warnings: {warning}')