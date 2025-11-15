"""
Excel Exporter Module - Exports DCF analysis to Excel files
"""
from typing import Dict, Any, Optional
from datetime import datetime
import logging

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Exports DCF analysis to Excel with formatting and formulas."""
    
    def __init__(self):
        if not OPENPYXL_AVAILABLE:
            raise ImportError("openpyxl not available. Install with: pip install openpyxl")
    
    def export(self, financials: Dict[str, Any], valuation: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Export DCF analysis to Excel file.
        
        Args:
            financials: Financial data dictionary
            valuation: Valuation results dictionary
            filename: Optional filename (defaults to ticker_date.xlsx)
        
        Returns:
            Path to created Excel file
        """
        if filename is None:
            ticker = financials.get('ticker', 'COMPANY')
            date_str = datetime.now().strftime('%Y%m%d')
            filename = f"DCF_{ticker}_{date_str}.xlsx"
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "DCF Analysis"
        
        # Build the sheet
        row = 1
        row = self._add_header(ws, financials, row)
        row = self._add_assumptions(ws, valuation, row)
        row = self._add_financials(ws, financials, row)
        row = self._add_projections(ws, valuation, row)
        row = self._add_valuation_summary(ws, financials, valuation, row)
        
        # Apply formatting
        self._apply_formatting(ws)
        
        wb.save(filename)
        logger.info(f"Excel file saved: {filename}")
        return filename
    
    def _add_header(self, ws, financials: Dict[str, Any], start_row: int) -> int:
        ws.merge_cells(f'A{start_row}:F{start_row}')
        cell = ws[f'A{start_row}']
        cell.value = "DCF VALUATION ANALYSIS"
        cell.font = Font(size=16, bold=True)
        cell.alignment = Alignment(horizontal='center')
        start_row += 2
        ws[f'A{start_row}'] = "Company:"
        ws[f'B{start_row}'] = financials.get('company_name', 'N/A')
        start_row += 1
        ws[f'A{start_row}'] = "Ticker:"
        ws[f'B{start_row}'] = financials.get('ticker', 'N/A')
        start_row += 1
        ws[f'A{start_row}'] = "Date:"
        ws[f'B{start_row}'] = datetime.now().strftime('%Y-%m-%d')
        return start_row + 2
    
    def _add_assumptions(self, ws, valuation: Dict[str, Any], start_row: int) -> int:
        ws[f'A{start_row}'] = "KEY ASSUMPTIONS"
        ws[f'A{start_row}'].font = Font(bold=True, size=12)
        start_row += 1
        assumptions = [
            ('WACC', valuation.get('wacc', 0) * 100, '%'),
            ('Terminal Growth Rate', valuation.get('terminal_growth_rate', 0) * 100, '%'),
            ('Tax Rate', valuation.get('tax_rate', 0) * 100, '%'),
            ('Projection Years', valuation.get('projection_years', 5), 'years'),
        ]
        for label, value, unit in assumptions:
            ws[f'A{start_row}'] = label
            ws[f'B{start_row}'] = value
            ws[f'C{start_row}'] = unit
            start_row += 1
        return start_row + 1
    
    def _add_financials(self, ws, financials: Dict[str, Any], start_row: int) -> int:
        ws[f'A{start_row}'] = "FINANCIAL SNAPSHOT"
        ws[f'A{start_row}'].font = Font(bold=True, size=12)
        start_row += 1
        items = [
            ('Current Price', financials.get('current_price', 0)),
            ('Market Cap', financials.get('market_cap', 0)),
            ('Total Debt', financials.get('total_debt', 0)),
            ('Cash', financials.get('cash', 0)),
            ('Shares Outstanding', financials.get('shares_outstanding', 0)),
        ]
        for label, value in items:
            ws[f'A{start_row}'] = label
            ws[f'B{start_row}'] = value
            start_row += 1
        return start_row + 1
    
    def _add_projections(self, ws, valuation: Dict[str, Any], start_row: int) -> int:
        ws[f'A{start_row}'] = "CASH FLOW PROJECTIONS"
        ws[f'A{start_row}'].font = Font(bold=True, size=12)
        start_row += 1
        projections = valuation.get('projections', [])
        if projections:
            headers = ['Year', 'Revenue', 'EBITDA', 'EBIT', 'FCF', 'PV of FCF']
            for col, header in enumerate(headers, 1):
                ws.cell(start_row, col, header).font = Font(bold=True)
            start_row += 1
            for proj in projections:
                ws[f'A{start_row}'] = proj.get('year', 0)
                ws[f'B{start_row}'] = proj.get('revenue', 0)
                ws[f'C{start_row}'] = proj.get('ebitda', 0)
                ws[f'D{start_row}'] = proj.get('ebit', 0)
                ws[f'E{start_row}'] = proj.get('fcf', 0)
                ws[f'F{start_row}'] = proj.get('pv_fcf', 0)
                start_row += 1
        return start_row + 1
    
    def _add_valuation_summary(self, ws, financials: Dict[str, Any], valuation: Dict[str, Any], start_row: int) -> int:
        ws[f'A{start_row}'] = "VALUATION SUMMARY"
        ws[f'A{start_row}'].font = Font(bold=True, size=14)
        start_row += 1
        summary = [
            ('Enterprise Value', valuation.get('enterprise_value', 0)),
            ('Equity Value', valuation.get('equity_value', 0)),
            ('Intrinsic Value per Share', valuation.get('intrinsic_value_per_share', 0)),
            ('Target Price (w/ Margin of Safety)', valuation.get('target_price', 0)),
            ('Current Price', valuation.get('current_price', 0)),
            ('Upside/Downside', f"{valuation.get('upside_pct', 0):.2f}%"),
        ]
        for label, value in summary:
            ws[f'A{start_row}'] = label
            ws[f'B{start_row}'] = value
            ws[f'A{start_row}'].font = Font(bold=True)
            start_row += 1
        return start_row
    
    def _apply_formatting(self, ws):
        """Apply basic formatting to the worksheet."""
        for column in ws.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            ws.column_dimensions[column[0].column_letter].width = min(max_length + 2, 50)
