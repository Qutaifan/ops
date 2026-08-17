"""
Centro Restaurants — Oracle Master Data Import Pre-Flight Validator
Based on Centro_Oracle_Import_Validation_Checklist.md and Oracle IM API Specs.
"""

import sys
import os
import openpyxl
from collections import defaultdict

VALID_BASE_UNITS = {'kg', 'g', 'l', 'ml', 'each', 'piece'}
VALID_COUNT_INTERVALS = {'Daily', 'Weekly', 'Monthly', 'Yearly', 'OnDemand', 'Never'}
VALID_OVERGROUP_TYPES = {'COS', 'Expense'}
VALID_OPERATIONS = {'Multiply', 'Divide'}

class ImportValidator:
    def __init__(self, filepath):
        self.filepath = filepath
        self.issues = []
        self.entities = {}

    def log_issue(self, sheet, row, field, value, rule, severity="BLOCKING"):
        self.issues.append({
            "sheet": sheet,
            "row": row,
            "field": field,
            "value": str(value) if value is not None else "<BLANK>",
            "rule": rule,
            "severity": severity
        })

    def validate(self):
        if not os.path.exists(self.filepath):
            print(f"Error: File not found: {self.filepath}")
            return False

        wb = openpyxl.load_workbook(self.filepath, data_only=True)
        sheets = wb.sheetnames

        # Parse entity sheets
        for sheet_name in sheets:
            ws = wb[sheet_name]
            headers = [cell.value for cell in ws[1] if cell.value is not None]
            rows = []
            for r_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not any(row):  # skip completely empty row
                    continue
                row_dict = {}
                for col_idx, h in enumerate(headers):
                    if col_idx < len(row):
                        row_dict[h] = row[col_idx]
                row_dict['_row'] = r_idx
                rows.append(row_dict)
            self.entities[sheet_name] = rows

        # 1. Validate OverGroups
        if 'OverGroups' in self.entities:
            seen_ids = set()
            for r in self.entities['OverGroups']:
                r_num = r.get('Number')
                r_name = r.get('Name')
                r_type = r.get('Type')
                row_idx = r['_row']

                if not r_num or r_num == 0:
                    self.log_issue('OverGroups', row_idx, 'Number', r_num, 'Number cannot be zero or empty')
                elif r_num in seen_ids:
                    self.log_issue('OverGroups', row_idx, 'Number', r_num, 'Duplicate OverGroup Number')
                else:
                    seen_ids.add(r_num)

                if not r_name or len(str(r_name).strip()) == 0:
                    self.log_issue('OverGroups', row_idx, 'Name', r_name, 'Name cannot be blank')
                elif len(str(r_name)) > 60:
                    self.log_issue('OverGroups', row_idx, 'Name', r_name, 'Name length > 60 characters')

                if r_type not in VALID_OVERGROUP_TYPES:
                    self.log_issue('OverGroups', row_idx, 'Type', r_type, f"Type must be one of {VALID_OVERGROUP_TYPES}")

        # 2. Validate Units
        if 'Units' in self.entities:
            seen_units = set()
            for r in self.entities['Units']:
                u_num = r.get('Number')
                u_name = r.get('Name')
                row_idx = r['_row']

                if not u_num or u_num == 0:
                    self.log_issue('Units', row_idx, 'Number', u_num, 'Unit Number cannot be zero or empty')
                elif u_num in seen_units:
                    self.log_issue('Units', row_idx, 'Number', u_num, 'Duplicate Unit Number')
                else:
                    seen_units.add(u_num)

                if not u_name:
                    self.log_issue('Units', row_idx, 'Name', u_name, 'Unit Name cannot be blank')
                elif len(str(u_name)) > 60:
                    self.log_issue('Units', row_idx, 'Name', u_name, 'Unit Name > 60 characters')

                op = r.get('Conversion.Operation')
                if op and op not in VALID_OPERATIONS:
                    self.log_issue('Units', row_idx, 'Conversion.Operation', op, f"Must be {VALID_OPERATIONS}")

                factor = r.get('Conversion.Factor')
                if factor is not None and factor == 0:
                    self.log_issue('Units', row_idx, 'Conversion.Factor', factor, 'Conversion factor cannot be zero')

        # 3. Validate MajorGroups
        if 'MajorGroups' in self.entities:
            og_ids = {r.get('Number') for r in self.entities.get('OverGroups', [])}
            seen_mg = set()
            for r in self.entities['MajorGroups']:
                mg_num = r.get('Number')
                mg_name = r.get('Name')
                og_num = r.get('OverGroupNumber')
                row_idx = r['_row']

                if not mg_num or mg_num == 0:
                    self.log_issue('MajorGroups', row_idx, 'Number', mg_num, 'MajorGroup Number cannot be 0/empty')
                elif mg_num in seen_mg:
                    self.log_issue('MajorGroups', row_idx, 'Number', mg_num, 'Duplicate MajorGroup Number')
                else:
                    seen_mg.add(mg_num)

                if not mg_name or len(str(mg_name).strip()) == 0:
                    self.log_issue('MajorGroups', row_idx, 'Name', mg_name, 'Name cannot be blank')
                elif len(str(mg_name)) > 60:
                    self.log_issue('MajorGroups', row_idx, 'Name', mg_name, 'Name > 60 chars')

                if og_ids and og_num not in og_ids:
                    self.log_issue('MajorGroups', row_idx, 'OverGroupNumber', og_num, 'Orphan reference: OverGroupNumber does not exist in OverGroups sheet')

        # 4. Validate ItemGroups
        if 'ItemGroups' in self.entities:
            mg_ids = {r.get('Number') for r in self.entities.get('MajorGroups', [])}
            seen_ig = set()
            for r in self.entities['ItemGroups']:
                ig_num = r.get('Number')
                ig_name = r.get('Name')
                mg_num = r.get('MajorGroupNumber')
                row_idx = r['_row']

                if not ig_num or ig_num == 0:
                    self.log_issue('ItemGroups', row_idx, 'Number', ig_num, 'ItemGroup Number cannot be 0/empty')
                elif ig_num in seen_ig:
                    self.log_issue('ItemGroups', row_idx, 'Number', ig_num, 'Duplicate ItemGroup Number')
                else:
                    seen_ig.add(ig_num)

                if not ig_name or len(str(ig_name).strip()) == 0:
                    self.log_issue('ItemGroups', row_idx, 'Name', ig_name, 'Name cannot be blank')
                elif len(str(ig_name)) > 60:
                    self.log_issue('ItemGroups', row_idx, 'Name', ig_name, 'Name > 60 chars')

                if mg_ids and mg_num not in mg_ids:
                    self.log_issue('ItemGroups', row_idx, 'MajorGroupNumber', mg_num, 'Orphan reference: MajorGroupNumber does not exist in MajorGroups sheet')

        # 5. Validate Items
        if 'Items' in self.entities:
            ig_ids = {r.get('Number') for r in self.entities.get('ItemGroups', [])}
            u_ids = {r.get('Number') for r in self.entities.get('Units', [])}
            seen_items = set()
            for r in self.entities['Items']:
                item_num = r.get('Number')
                item_name = r.get('Name')
                item_group_num = r.get('ItemGroupNumber')
                unit_num = r.get('UnitNumber')
                interval = r.get('CountInterval')
                row_idx = r['_row']

                if not item_num or item_num == 0:
                    self.log_issue('Items', row_idx, 'Number', item_num, 'Item Number cannot be 0/empty')
                elif item_num in seen_items:
                    self.log_issue('Items', row_idx, 'Number', item_num, 'Duplicate Item Number')
                else:
                    seen_items.add(item_num)

                if not item_name or len(str(item_name).strip()) == 0:
                    self.log_issue('Items', row_idx, 'Name', item_name, 'Item Name cannot be blank')
                elif len(str(item_name)) > 60:
                    self.log_issue('Items', row_idx, 'Name', item_name, 'Item Name > 60 chars')

                if interval and interval not in VALID_COUNT_INTERVALS:
                    self.log_issue('Items', row_idx, 'CountInterval', interval, f"CountInterval must be one of {VALID_COUNT_INTERVALS}")

                if ig_ids and item_group_num not in ig_ids:
                    self.log_issue('Items', row_idx, 'ItemGroupNumber', item_group_num, 'Orphan reference: ItemGroupNumber not in ItemGroups sheet')

                if u_ids and unit_num not in u_ids:
                    self.log_issue('Items', row_idx, 'UnitNumber', unit_num, 'Orphan reference: UnitNumber not in Units sheet')

        return len([i for i in self.issues if i['severity'] == 'BLOCKING']) == 0

    def print_report(self):
        print("=" * 80)
        print(f"Oracle Import Pre-Flight Validation Report: {os.path.basename(self.filepath)}")
        print("=" * 80)
        blocking_count = sum(1 for i in self.issues if i['severity'] == 'BLOCKING')
        warning_count = sum(1 for i in self.issues if i['severity'] == 'WARNING')

        if not self.issues:
            print("STATUS: PASSED (0 issues found). Ready for Oracle IM Staging!")
            return

        print(f"STATUS: {'FAILED (Blocking errors found)' if blocking_count > 0 else 'PASSED WITH WARNINGS'}")
        print(f"Summary: {blocking_count} Blocking Errors, {warning_count} Warnings\n")

        print(f"{'Severity':<10} | {'Sheet':<15} | {'Row':<5} | {'Field':<18} | {'Value':<20} | {'Rule Broken'}")
        print("-" * 100)
        for issue in self.issues:
            print(f"{issue['severity']:<10} | {issue['sheet']:<15} | {issue['row']:<5} | {issue['field']:<18} | {issue['value']:<20} | {issue['rule']}")
        print("=" * 80)

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else 'C:/Users/Ahmad/OneDrive - Qutaifan/01_Reference/Centro_Item_Master.xlsx'
    validator = ImportValidator(target)
    passed = validator.validate()
    validator.print_report()
    sys.exit(0 if passed else 1)
