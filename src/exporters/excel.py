"""
Excel exporter for DCF analysis.

This module provides functionality to export DCF analysis results to Excel
with formulas that allow users to edit assumptions and see live recalculations.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import (
        Font, PatternFill, Alignment, Border, Side, numbers
    )
    from openpyxl.utils import get_column_letter
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

logger = logging.getLogger(__name__)


class ExcelExporter:
    """
    Exports DCF analysis to Excel with live formulas.

    This class creates an Excel workbook with formulas that reference cells,
    allowing users to edit assumptions and see calculations update in real-time.
    """

    def __init__(self):
        """
        Initialize the Excel exporter.

        Raises:
            ImportError: If openpyxl is not installed
        """
        if not OPENPYXL_AVAILABLE:
            raise ImportError(
                "openpyxl not available. Install with: pip install openpyxl"
            )
        logger.info("ExcelExporter initialized successfully")

    def create_dcf_workbook(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        filename: str
    ) -> str:
        """
        Create an Excel workbook with DCF analysis and formulas.

        Args:
            financials: Dictionary containing financial data (revenue, expenses, etc.)
            valuation: Dictionary containing valuation results (WACC, terminal value, etc.)
            filename: Path where the Excel file should be saved

        Returns:
            str: The absolute path to the created file

        Raises:
            IOError: If file cannot be written
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "DCF Analysis"

        # Build the workbook content
        self._build_workbook_content(ws, financials, valuation)

        # Apply formatting
        self._apply_workbook_formatting(ws, financials, valuation)

        # Save the workbook
        output_path = Path(filename).resolve()
        try:
            wb.save(output_path)
            logger.info(f"Successfully created Excel file: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"Failed to save Excel file: {e}")
            raise IOError(f"Could not save file to {output_path}: {e}")

    def _build_workbook_content(
        self,
        ws,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> None:
        """
        Build the workbook content with formulas.

        Args:
            ws: The worksheet object
            financials: Financial data dictionary
            valuation: Valuation results dictionary
        """
        current_row = 1

        # ===== COMPANY INFO SECTION =====
        ws['A1'] = 'DCF VALUATION ANALYSIS'
        current_row = 2

        ws[f'A{current_row}'] = ''
        current_row += 1

        ws[f'A{current_row}'] = 'Company:'
        ws[f'B{current_row}'] = financials.get('company_name', 'N/A')
        current_row += 1

        ws[f'A{current_row}'] = 'Ticker:'
        ws[f'B{current_row}'] = financials.get('ticker', 'N/A')
        current_row += 1

        ws[f'A{current_row}'] = 'Analysis Date:'
        ws[f'B{current_row}'] = datetime.now().strftime('%Y-%m-%d')
        current_row += 1

        ws[f'A{current_row}'] = 'Currency:'
        ws[f'B{current_row}'] = financials.get('currency', 'USD')
        current_row += 2

        # ===== KEY ASSUMPTIONS SECTION (EDITABLE) =====
        assumptions_row = current_row
        ws[f'A{current_row}'] = 'KEY ASSUMPTIONS (EDITABLE)'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        ws[f'A{current_row}'] = 'Assumption'
        ws[f'B{current_row}'] = 'Value'
        ws[f'C{current_row}'] = 'Unit'
        current_row += 1

        # Store assumption cell references
        wacc_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'WACC (Weighted Avg Cost of Capital)'
        ws[f'B{current_row}'] = valuation.get('wacc', 0.10)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        terminal_growth_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Terminal Growth Rate'
        ws[f'B{current_row}'] = valuation.get('terminal_growth_rate', 0.025)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        revenue_growth_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Revenue Growth Rate (Avg)'
        ws[f'B{current_row}'] = financials.get('revenue_growth_rate', 0.05)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        ebitda_margin_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'EBITDA Margin'
        ws[f'B{current_row}'] = financials.get('ebitda_margin', 0.25)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        tax_rate_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Tax Rate'
        ws[f'B{current_row}'] = valuation.get('tax_rate', 0.21)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        capex_revenue_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'CapEx as % of Revenue'
        ws[f'B{current_row}'] = financials.get('capex_pct_revenue', 0.03)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        nwc_revenue_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'NWC as % of Revenue'
        ws[f'B{current_row}'] = financials.get('nwc_pct_revenue', 0.05)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        projection_years_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Projection Years'
        ws[f'B{current_row}'] = valuation.get('projection_years', 5)
        ws[f'C{current_row}'] = 'years'
        current_row += 2

        # ===== WACC CALCULATION SECTION =====
        wacc_calc_row = current_row
        ws[f'A{current_row}'] = 'WACC CALCULATION'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        ws[f'A{current_row}'] = 'Component'
        ws[f'B{current_row}'] = 'Value'
        ws[f'C{current_row}'] = '%'
        current_row += 1

        cost_equity_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Cost of Equity'
        ws[f'B{current_row}'] = valuation.get('cost_of_equity', 0.12)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        cost_debt_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Cost of Debt (after-tax)'
        ws[f'B{current_row}'] = valuation.get('cost_of_debt', 0.05)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        equity_weight_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Equity Weight'
        ws[f'B{current_row}'] = valuation.get('equity_weight', 0.70)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        debt_weight_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Debt Weight'
        ws[f'B{current_row}'] = valuation.get('debt_weight', 0.30)
        ws[f'C{current_row}'] = '%'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        # WACC formula
        ws[f'A{current_row}'] = 'Calculated WACC:'
        ws[f'B{current_row}'] = f'={cost_equity_cell}*{equity_weight_cell}+{cost_debt_cell}*{debt_weight_cell}'
        ws[f'C{current_row}'] = '%'
        current_row += 2

        # ===== BALANCE SHEET SECTION =====
        balance_sheet_row = current_row
        ws[f'A{current_row}'] = 'BALANCE SHEET ITEMS'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        ws[f'A{current_row}'] = 'Item'
        ws[f'B{current_row}'] = 'Amount'
        current_row += 1

        total_debt_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Total Debt'
        ws[f'B{current_row}'] = financials.get('total_debt', 0)
        current_row += 1

        cash_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Cash & Equivalents'
        ws[f'B{current_row}'] = financials.get('cash', 0)
        current_row += 1

        shares_outstanding_cell = f'B{current_row}'
        ws[f'A{current_row}'] = 'Shares Outstanding'
        ws[f'B{current_row}'] = financials.get('shares_outstanding', 0)
        current_row += 2

        # ===== HISTORICAL REVENUE SECTION =====
        historical_row = current_row
        ws[f'A{current_row}'] = 'HISTORICAL FINANCIALS'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        historical_revenue = financials.get('historical_revenue', [])
        if historical_revenue:
            ws[f'A{current_row}'] = 'Year'
            col = 2
            years = []
            revenues = []

            for item in historical_revenue[-5:]:  # Last 5 years
                ws.cell(row=current_row, column=col, value=item.get('year', ''))
                years.append(item.get('year', ''))
                revenues.append(item.get('revenue', 0))
                col += 1

            current_row += 1
            ws[f'A{current_row}'] = 'Revenue'
            col = 2
            for revenue in revenues:
                ws.cell(row=current_row, column=col, value=revenue)
                col += 1
        else:
            ws[f'A{current_row}'] = 'No historical data available'

        current_row += 2

        # ===== PROJECTED FREE CASH FLOW SECTION =====
        fcf_row = current_row
        ws[f'A{current_row}'] = 'PROJECTED FREE CASH FLOW'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        # Headers
        projection_years = valuation.get('projection_years', 5)
        current_year = datetime.now().year
        ws[f'A{current_row}'] = 'Metric'

        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'Year {i+1} ({current_year + i + 1})'

        current_row += 1

        # Get base revenue
        base_revenue = 0
        if historical_revenue:
            base_revenue = historical_revenue[-1].get('revenue', 0)

        # Store row numbers for formulas
        revenue_row_num = current_row
        ebitda_row_num = current_row + 1
        ebit_row_num = current_row + 2
        tax_row_num = current_row + 3
        nopat_row_num = current_row + 4
        capex_row_num = current_row + 5
        nwc_change_row_num = current_row + 6
        fcf_row_num = current_row + 7
        pv_factor_row_num = current_row + 8
        pv_fcf_row_num = current_row + 9

        # Revenue projections
        ws[f'A{current_row}'] = 'Revenue'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            if i == 0:
                ws[f'{col_letter}{current_row}'] = f'={base_revenue}*(1+{revenue_growth_cell})'
            else:
                prev_col = get_column_letter(i + 1)
                ws[f'{col_letter}{current_row}'] = f'={prev_col}{revenue_row_num}*(1+{revenue_growth_cell})'
        current_row += 1

        # EBITDA
        ws[f'A{current_row}'] = 'EBITDA'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'={col_letter}{revenue_row_num}*{ebitda_margin_cell}'
        current_row += 1

        # EBIT
        ws[f'A{current_row}'] = 'EBIT'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'={col_letter}{ebitda_row_num}-{col_letter}{revenue_row_num}*0.02'
        current_row += 1

        # Taxes
        ws[f'A{current_row}'] = 'Taxes'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'={col_letter}{ebit_row_num}*{tax_rate_cell}'
        current_row += 1

        # NOPAT
        ws[f'A{current_row}'] = 'NOPAT'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'={col_letter}{ebit_row_num}-{col_letter}{tax_row_num}'
        current_row += 1

        # CapEx
        ws[f'A{current_row}'] = 'CapEx'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'={col_letter}{revenue_row_num}*{capex_revenue_cell}'
        current_row += 1

        # Change in NWC
        ws[f'A{current_row}'] = 'Change in NWC'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            if i == 0:
                ws[f'{col_letter}{current_row}'] = f'={col_letter}{revenue_row_num}*{nwc_revenue_cell}'
            else:
                prev_col = get_column_letter(i + 1)
                ws[f'{col_letter}{current_row}'] = f'=({col_letter}{revenue_row_num}-{prev_col}{revenue_row_num})*{nwc_revenue_cell}'
        current_row += 1

        # Free Cash Flow
        ws[f'A{current_row}'] = 'Free Cash Flow'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = (
                f'={col_letter}{nopat_row_num}+{col_letter}{revenue_row_num}*0.02'
                f'-{col_letter}{capex_row_num}-{col_letter}{nwc_change_row_num}'
            )
        current_row += 1

        # PV Factor
        ws[f'A{current_row}'] = 'PV Factor'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'=1/((1+{wacc_cell})^{i+1})'
        current_row += 1

        # Present Value of FCF
        ws[f'A{current_row}'] = 'PV of FCF'
        for i in range(projection_years):
            col_letter = get_column_letter(i + 2)
            ws[f'{col_letter}{current_row}'] = f'={col_letter}{fcf_row_num}*{col_letter}{pv_factor_row_num}'
        current_row += 2

        # ===== VALUATION SUMMARY SECTION =====
        valuation_row = current_row
        ws[f'A{current_row}'] = 'VALUATION SUMMARY'
        current_row += 1

        ws[f'A{current_row}'] = ''
        current_row += 1

        # Sum of PV FCF
        last_year_col = get_column_letter(projection_years + 1)
        ws[f'A{current_row}'] = 'Sum of PV of FCF'
        ws[f'B{current_row}'] = f'=SUM(B{pv_fcf_row_num}:{last_year_col}{pv_fcf_row_num})'
        pv_fcf_sum_cell = f'B{current_row}'
        current_row += 1

        # Terminal Value
        terminal_fcf_cell = f'{last_year_col}{fcf_row_num}'
        ws[f'A{current_row}'] = 'Terminal Value'
        ws[f'B{current_row}'] = f'={terminal_fcf_cell}*(1+{terminal_growth_cell})/({wacc_cell}-{terminal_growth_cell})'
        terminal_value_cell = f'B{current_row}'
        current_row += 1

        # PV of Terminal Value
        ws[f'A{current_row}'] = 'PV of Terminal Value'
        ws[f'B{current_row}'] = f'={terminal_value_cell}/((1+{wacc_cell})^{projection_years_cell})'
        pv_terminal_cell = f'B{current_row}'
        current_row += 1

        # Enterprise Value
        ws[f'A{current_row}'] = 'Enterprise Value'
        ws[f'B{current_row}'] = f'={pv_fcf_sum_cell}+{pv_terminal_cell}'
        enterprise_value_cell = f'B{current_row}'
        current_row += 1

        # Equity Value
        ws[f'A{current_row}'] = 'Equity Value'
        ws[f'B{current_row}'] = f'={enterprise_value_cell}-{total_debt_cell}+{cash_cell}'
        equity_value_cell = f'B{current_row}'
        current_row += 1

        # Value per Share
        ws[f'A{current_row}'] = 'Value per Share'
        ws[f'B{current_row}'] = f'={equity_value_cell}/{shares_outstanding_cell}'
        value_per_share_cell = f'B{current_row}'
        current_row += 1

        # Current Price
        current_price = financials.get('current_price', 0)
        ws[f'A{current_row}'] = 'Current Price'
        ws[f'B{current_row}'] = current_price
        current_price_cell = f'B{current_row}'
        current_row += 1

        # Upside/Downside
        ws[f'A{current_row}'] = 'Upside/(Downside)'
        if current_price > 0:
            ws[f'B{current_row}'] = f'=({value_per_share_cell}-{current_price_cell})/{current_price_cell}'
        else:
            ws[f'B{current_row}'] = 'N/A'

    def _apply_workbook_formatting(
        self,
        ws,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> None:
        """
        Apply formatting to the workbook.

        Args:
            ws: The worksheet object
            financials: Financial data dictionary
            valuation: Valuation results dictionary
        """
        # Define styles
        header_font = Font(name='Arial', size=16, bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='334D66', end_color='334D66', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')

        section_font = Font(name='Arial', size=12, bold=True)
        section_fill = PatternFill(start_color='E5E5E5', end_color='E5E5E5', fill_type='solid')

        normal_font = Font(name='Arial', size=10)
        bold_font = Font(name='Arial', size=10, bold=True)

        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # Format main header (A1)
        ws['A1'].font = header_font
        ws['A1'].fill = header_fill
        ws['A1'].alignment = header_alignment
        ws.merge_cells('A1:E1')

        # Format section headers
        section_headers = ['A8', 'A20', 'A28', 'A34']
        for cell_ref in section_headers:
            if ws[cell_ref].value:
                ws[cell_ref].font = section_font
                ws[cell_ref].fill = section_fill

        # Set column widths
        ws.column_dimensions['A'].width = 35
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 15

        # Format percentage cells
        percentage_format = '0.00%'
        currency_format = '#,##0.00'

        # Apply number formatting to assumption values (B11:B18)
        for row in range(11, 19):
            cell = ws[f'B{row}']
            if isinstance(cell.value, (int, float)):
                if ws[f'C{row}'].value == '%':
                    cell.number_format = percentage_format
                elif ws[f'C{row}'].value == 'years':
                    cell.number_format = '0'
                else:
                    cell.number_format = currency_format

        # Apply number formatting to WACC calculation values
        for row in range(23, 28):
            cell = ws[f'B{row}']
            if isinstance(cell.value, (int, float)):
                cell.number_format = percentage_format

        # Apply number formatting to balance sheet values
        for row in range(31, 34):
            cell = ws[f'B{row}']
            if isinstance(cell.value, (int, float)):
                cell.number_format = currency_format

        # Make editable cells yellow (assumptions)
        editable_fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
        for row in range(11, 19):
            ws[f'B{row}'].fill = editable_fill

        # Freeze top rows
        ws.freeze_panes = 'A2'

        logger.info("Applied Excel formatting successfully")
