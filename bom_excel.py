"""Readable Excel export of the recorded engineering BOM hierarchy."""
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


def add_level_sheet(workbook, table):
    sheet = workbook.create_sheet('BOM levels', 0)
    sheet.append(['DRAFT: source hierarchy only; not an approved order BOM. Review source, options, quantities and applicability.'])
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=7)
    sheet['A1'].font = Font(bold=True, color='9C0006')
    columns = ['Level', 'Item code', 'Description', 'Source quantity', 'Parent check']
    sheet.append(columns)
    for cell in sheet[2]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='284A98')
    for record in table.fillna('').to_dict('records'):
        values = [record.get(column, '') for column in columns]
        values[4] = 'CHECK PARENT' if record.get('Parent check') == 'mismatch_or_missing' else ''
        values = ["'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@')) else v for v in values]
        sheet.append(values)
        row = sheet.max_row
        level = int(record.get('Level', 0))
        sheet.cell(row, 2).alignment = Alignment(indent=min(level, 15))
        sheet.row_dimensions[row].outlineLevel = min(level, 7)
        if level == 0:
            for cell in sheet[row]:
                cell.font = Font(bold=True)
                cell.fill = PatternFill('solid', fgColor='DCE8F2')
    for column, width in {'A': 9, 'B': 42, 'C': 58, 'D': 18, 'E': 25}.items():
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = 'C3'
    sheet.sheet_properties.outlinePr.summaryBelow = False
    sheet.auto_filter.ref = f'A2:E{sheet.max_row}'
    details = workbook.create_sheet('BOM details')
    detail_columns = ['Level', 'Item code', 'Description', 'Parent item', 'Source quantity', 'Source BOM', 'Parent check', 'Path', 'Source parent', 'Sequence', 'Valid from', 'Valid to', 'Production BOM flag']
    details.append(detail_columns)
    for record in table.fillna('').to_dict('records'):
        values = [record.get(column, '') for column in detail_columns]
        details.append(["'" + value if isinstance(value, str) and value.startswith(('=', '+', '-', '@')) else value for value in values])
    details.freeze_panes = 'A2'
    details.auto_filter.ref = f'A1:M{details.max_row}'
    for cell in details[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='284A98')
    for col in details.columns:
        details.column_dimensions[col[0].column_letter].width = min(48, max(16, len(str(col[0].value)) + 4))
    return sheet


def level_workbook(table):
    workbook = Workbook()
    workbook.remove(workbook.active)
    add_level_sheet(workbook, table)
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()
