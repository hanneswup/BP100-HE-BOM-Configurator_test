import unittest
from io import BytesIO

import pandas as pd
from openpyxl import load_workbook

from bom_excel import level_workbook
from bom_xml import engineering_tree_table, engineering_tree_xml


class BOMExcelTest(unittest.TestCase):
    def test_workbook_opens_with_visible_level_structure(self):
        source = pd.DataFrame([
            {'Level': '0', 'Item Code': 'M'},
            {'Level': '1', 'Father Code': 'M', 'Item Code': 'A'},
            {'Level': '2', 'Father Code': 'A', 'Item Code': 'X', 'Quantity': 2},
            {'Level': '1', 'Father Code': 'M', 'Item Code': 'B'},
            {'Level': '2', 'Father Code': 'B', 'Item Code': 'X', 'Quantity': 3},
        ])
        workbook = load_workbook(BytesIO(level_workbook(engineering_tree_table(engineering_tree_xml(source, ['M'])))))
        sheet = workbook.active
        self.assertEqual(sheet.title, 'BOM levels')
        self.assertIn('DRAFT', sheet['A1'].value)
        self.assertEqual([sheet.cell(i, 1).value for i in range(3, 8)], [0, 1, 2, 1, 2])
        self.assertEqual((workbook['BOM details']['D4'].value, workbook['BOM details']['D6'].value), ('A', 'B'))
        self.assertEqual(sheet['B5'].alignment.indent, 2)
        self.assertEqual(sheet.row_dimensions[5].outlineLevel, 2)
        self.assertFalse(sheet.row_dimensions[5].hidden)
        self.assertFalse(sheet.sheet_properties.outlinePr.summaryBelow)


if __name__ == '__main__':
    unittest.main()
