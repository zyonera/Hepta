"""
Google Sheets exporter for DCF analysis.

This module provides functionality to export DCF analysis results to Google Sheets
with formulas that allow users to edit assumptions and see live recalculations.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_SHEETS_AVAILABLE = True
except ImportError:
    GOOGLE_SHEETS_AVAILABLE = False

logger = logging.getLogger(__name__)


class GoogleSheetsExporter:
    """
    Exports DCF analysis to Google Sheets with live formulas.

    This class creates a Google Sheet with formulas that reference cells,
    allowing users to edit assumptions and see calculations update in real-time.
    """

    def __init__(self, credentials: Any):
        """
        Initialize the Google Sheets exporter.

        Args:
            credentials: Google API credentials (service account or OAuth2)

        Raises:
            ImportError: If google-api-python-client is not installed
            ValueError: If credentials are invalid
        """
        if not GOOGLE_SHEETS_AVAILABLE:
            raise ImportError(
                "Google Sheets API not available. Install with: "
                "pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
            )

        if credentials is None:
            raise ValueError("Credentials cannot be None")

        self.credentials = credentials
        self.service = build('sheets', 'v4', credentials=credentials)
        logger.info("GoogleSheetsExporter initialized successfully")

    def create_dcf_sheet(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        title: Optional[str] = None
    ) -> str:
        """
        Create a Google Sheet with DCF analysis and formulas.

        Args:
            financials: Dictionary containing financial data (revenue, expenses, etc.)
            valuation: Dictionary containing valuation results (WACC, terminal value, etc.)
            title: Optional title for the spreadsheet

        Returns:
            str: The ID of the created spreadsheet

        Raises:
            HttpError: If Google Sheets API request fails
        """
        if title is None:
            company_name = financials.get('company_name', 'Company')
            title = f"DCF Analysis - {company_name} - {datetime.now().strftime('%Y-%m-%d')}"

        try:
            # Create new spreadsheet
            spreadsheet = {
                'properties': {
                    'title': title
                },
                'sheets': [
                    {
                        'properties': {
                            'title': 'DCF Analysis',
                            'gridProperties': {
                                'rowCount': 100,
                                'columnCount': 15
                            }
                        }
                    }
                ]
            }

            spreadsheet = self.service.spreadsheets().create(
                body=spreadsheet,
                fields='spreadsheetId'
            ).execute()

            spreadsheet_id = spreadsheet.get('spreadsheetId')
            logger.info(f"Created spreadsheet with ID: {spreadsheet_id}")

            # Build and populate sheet data
            sheet_data = self._build_sheet_data(financials, valuation)
            self._populate_sheet(spreadsheet_id, sheet_data)

            # Apply formatting
            self._apply_formatting(spreadsheet_id, financials, valuation)

            logger.info(f"Successfully created DCF sheet: {spreadsheet_id}")
            return spreadsheet_id

        except HttpError as e:
            logger.error(f"Failed to create Google Sheet: {e}")
            raise

    def _build_sheet_data(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> List[List[Any]]:
        """
        Build the sheet data array with formulas.

        Args:
            financials: Financial data dictionary
            valuation: Valuation results dictionary

        Returns:
            List of rows, where each row is a list of cell values
        """
        data = []
        current_row = 1

        # ===== COMPANY INFO SECTION =====
        data.append(['DCF VALUATION ANALYSIS'])
        data.append([])
        data.append(['Company:', financials.get('company_name', 'N/A')])
        data.append(['Ticker:', financials.get('ticker', 'N/A')])
        data.append(['Analysis Date:', datetime.now().strftime('%Y-%m-%d')])
        data.append(['Currency:', financials.get('currency', 'USD')])
        data.append([])
        current_row = 8

        # ===== KEY ASSUMPTIONS SECTION (EDITABLE) =====
        assumptions_row = current_row
        data.append(['KEY ASSUMPTIONS (EDITABLE)'])
        data.append([])
        data.append(['Assumption', 'Value', 'Unit'])

        # Store assumption cell references for use in formulas
        wacc_cell = f'B{current_row + 3}'
        terminal_growth_cell = f'B{current_row + 4}'
        revenue_growth_cell = f'B{current_row + 5}'
        ebitda_margin_cell = f'B{current_row + 6}'
        tax_rate_cell = f'B{current_row + 7}'
        capex_revenue_cell = f'B{current_row + 8}'
        nwc_revenue_cell = f'B{current_row + 9}'
        projection_years_cell = f'B{current_row + 10}'

        data.append(['WACC (Weighted Avg Cost of Capital)', valuation.get('wacc', 0.10), '%'])
        data.append(['Terminal Growth Rate', valuation.get('terminal_growth_rate', 0.025), '%'])
        data.append(['Revenue Growth Rate (Avg)', financials.get('revenue_growth_rate', 0.05), '%'])
        data.append(['EBITDA Margin', financials.get('ebitda_margin', 0.25), '%'])
        data.append(['Tax Rate', valuation.get('tax_rate', 0.21), '%'])
        data.append(['CapEx as % of Revenue', financials.get('capex_pct_revenue', 0.03), '%'])
        data.append(['NWC as % of Revenue', financials.get('nwc_pct_revenue', 0.05), '%'])
        data.append(['Projection Years', valuation.get('projection_years', 5), 'years'])
        data.append([])
        current_row += 12

        # ===== WACC CALCULATION SECTION =====
        wacc_calc_row = current_row
        data.append(['WACC CALCULATION'])
        data.append([])
        data.append(['Component', 'Value', '%'])

        cost_equity_cell = f'B{current_row + 3}'
        cost_debt_cell = f'B{current_row + 4}'
        equity_weight_cell = f'B{current_row + 5}'
        debt_weight_cell = f'B{current_row + 6}'

        data.append(['Cost of Equity', valuation.get('cost_of_equity', 0.12), '%'])
        data.append(['Cost of Debt (after-tax)', valuation.get('cost_of_debt', 0.05), '%'])
        data.append(['Equity Weight', valuation.get('equity_weight', 0.70), '%'])
        data.append(['Debt Weight', valuation.get('debt_weight', 0.30), '%'])
        data.append([])

        # WACC formula
        wacc_formula_row = current_row + 7
        data.append(['Calculated WACC:', f'={cost_equity_cell}*{equity_weight_cell}+{cost_debt_cell}*{debt_weight_cell}', '%'])
        data.append([])
        current_row += 10

        # ===== BALANCE SHEET SECTION =====
        balance_sheet_row = current_row
        data.append(['BALANCE SHEET ITEMS'])
        data.append([])
        data.append(['Item', 'Amount'])

        total_debt_cell = f'B{current_row + 3}'
        cash_cell = f'B{current_row + 4}'
        shares_outstanding_cell = f'B{current_row + 5}'

        data.append(['Total Debt', financials.get('total_debt', 0)])
        data.append(['Cash & Equivalents', financials.get('cash', 0)])
        data.append(['Shares Outstanding', financials.get('shares_outstanding', 0)])
        data.append([])
        current_row += 8

        # ===== HISTORICAL REVENUE SECTION =====
        historical_row = current_row
        data.append(['HISTORICAL FINANCIALS'])
        data.append([])

        historical_revenue = financials.get('historical_revenue', [])
        if historical_revenue:
            # Create header row
            header = ['Year']
            years = []
            revenues = []

            for item in historical_revenue[-5:]:  # Last 5 years
                years.append(item.get('year', ''))
                revenues.append(item.get('revenue', 0))

            header.extend(years)
            data.append(header)

            # Revenue row
            revenue_row_data = ['Revenue']
            revenue_row_data.extend(revenues)
            data.append(revenue_row_data)
        else:
            data.append(['No historical data available'])

        data.append([])
        current_row += 6

        # ===== PROJECTED FREE CASH FLOW SECTION =====
        fcf_row = current_row
        data.append(['PROJECTED FREE CASH FLOW'])
        data.append([])

        # Headers
        projection_years = valuation.get('projection_years', 5)
        current_year = datetime.now().year
        year_headers = ['Metric'] + [f'Year {i+1} ({current_year + i + 1})' for i in range(projection_years)]
        data.append(year_headers)

        # Get base revenue from most recent historical data
        base_revenue = 0
        if historical_revenue:
            base_revenue = historical_revenue[-1].get('revenue', 0)

        # Row references for FCF calculation
        revenue_row_num = current_row + 3
        ebitda_row_num = current_row + 4
        ebit_row_num = current_row + 5
        tax_row_num = current_row + 6
        nopat_row_num = current_row + 7
        capex_row_num = current_row + 8
        nwc_change_row_num = current_row + 9
        fcf_row_num = current_row + 10
        pv_factor_row_num = current_row + 11
        pv_fcf_row_num = current_row + 12

        # Revenue projections (with formulas)
        revenue_row_data = ['Revenue']
        for i in range(projection_years):
            if i == 0:
                # First year: base revenue * (1 + growth rate)
                revenue_row_data.append(f'={base_revenue}*(1+{revenue_growth_cell})')
            else:
                # Subsequent years: previous year * (1 + growth rate)
                prev_col = chr(66 + i)  # B, C, D, etc.
                revenue_row_data.append(f'={prev_col}{revenue_row_num}*(1+{revenue_growth_cell})')
        data.append(revenue_row_data)

        # EBITDA (Revenue * EBITDA Margin)
        ebitda_row_data = ['EBITDA']
        for i in range(projection_years):
            col = chr(66 + i)  # B, C, D, etc.
            ebitda_row_data.append(f'={col}{revenue_row_num}*{ebitda_margin_cell}')
        data.append(ebitda_row_data)

        # EBIT (assuming D&A is 2% of revenue for simplicity)
        ebit_row_data = ['EBIT']
        for i in range(projection_years):
            col = chr(66 + i)
            ebit_row_data.append(f'={col}{ebitda_row_num}-{col}{revenue_row_num}*0.02')
        data.append(ebit_row_data)

        # Taxes
        tax_row_data = ['Taxes']
        for i in range(projection_years):
            col = chr(66 + i)
            tax_row_data.append(f'={col}{ebit_row_num}*{tax_rate_cell}')
        data.append(tax_row_data)

        # NOPAT (Net Operating Profit After Tax)
        nopat_row_data = ['NOPAT']
        for i in range(projection_years):
            col = chr(66 + i)
            nopat_row_data.append(f'={col}{ebit_row_num}-{col}{tax_row_num}')
        data.append(nopat_row_data)

        # CapEx
        capex_row_data = ['CapEx']
        for i in range(projection_years):
            col = chr(66 + i)
            capex_row_data.append(f'={col}{revenue_row_num}*{capex_revenue_cell}')
        data.append(capex_row_data)

        # Change in NWC
        nwc_row_data = ['Change in NWC']
        for i in range(projection_years):
            col = chr(66 + i)
            if i == 0:
                nwc_row_data.append(f'={col}{revenue_row_num}*{nwc_revenue_cell}')
            else:
                prev_col = chr(66 + i - 1)
                nwc_row_data.append(f'=({col}{revenue_row_num}-{prev_col}{revenue_row_num})*{nwc_revenue_cell}')
        data.append(nwc_row_data)

        # Free Cash Flow
        fcf_row_data = ['Free Cash Flow']
        for i in range(projection_years):
            col = chr(66 + i)
            # FCF = NOPAT + D&A - CapEx - Change in NWC
            # D&A is already in EBITDA to EBIT conversion, so we add it back
            fcf_row_data.append(
                f'={col}{nopat_row_num}+{col}{revenue_row_num}*0.02-{col}{capex_row_num}-{col}{nwc_change_row_num}'
            )
        data.append(fcf_row_data)

        # PV Factor
        pv_factor_row_data = ['PV Factor']
        for i in range(projection_years):
            col = chr(66 + i)
            pv_factor_row_data.append(f'=1/((1+{wacc_cell})^{i+1})')
        data.append(pv_factor_row_data)

        # Present Value of FCF
        pv_fcf_row_data = ['PV of FCF']
        for i in range(projection_years):
            col = chr(66 + i)
            pv_fcf_row_data.append(f'={col}{fcf_row_num}*{col}{pv_factor_row_num}')
        data.append(pv_fcf_row_data)

        data.append([])
        current_row += 14

        # ===== VALUATION SUMMARY SECTION =====
        valuation_row = current_row
        data.append(['VALUATION SUMMARY'])
        data.append([])

        # Calculate sum of PV FCF
        last_year_col = chr(66 + projection_years - 1)
        pv_fcf_sum_cell = f'B{current_row + 3}'

        data.append(['Sum of PV of FCF', f'=SUM(B{pv_fcf_row_num}:{last_year_col}{pv_fcf_row_num})'])

        # Terminal Value calculation
        terminal_fcf_cell = f'{last_year_col}{fcf_row_num}'
        terminal_value_cell = f'B{current_row + 4}'
        data.append(['Terminal Value',
                    f'={terminal_fcf_cell}*(1+{terminal_growth_cell})/({wacc_cell}-{terminal_growth_cell})'])

        # PV of Terminal Value
        pv_terminal_cell = f'B{current_row + 5}'
        data.append(['PV of Terminal Value',
                    f'={terminal_value_cell}/((1+{wacc_cell})^{projection_years_cell})'])

        # Enterprise Value
        enterprise_value_cell = f'B{current_row + 6}'
        data.append(['Enterprise Value', f'={pv_fcf_sum_cell}+{pv_terminal_cell}'])

        # Equity Value
        equity_value_cell = f'B{current_row + 7}'
        data.append(['Equity Value', f'={enterprise_value_cell}-{total_debt_cell}+{cash_cell}'])

        # Value per Share
        data.append(['Value per Share', f'={equity_value_cell}/{shares_outstanding_cell}'])

        # Current Price (if available)
        current_price = financials.get('current_price', 0)
        current_price_cell = f'B{current_row + 9}'
        data.append(['Current Price', current_price])

        # Upside/Downside
        value_per_share_cell = f'B{current_row + 8}'
        if current_price > 0:
            data.append(['Upside/(Downside)',
                        f'=({value_per_share_cell}-{current_price_cell})/{current_price_cell}'])
        else:
            data.append(['Upside/(Downside)', 'N/A'])

        return data

    def _populate_sheet(self, spreadsheet_id: str, data: List[List[Any]]) -> None:
        """
        Populate the sheet with data and formulas.

        Args:
            spreadsheet_id: The ID of the spreadsheet
            data: List of rows to populate
        """
        body = {
            'values': data
        }

        try:
            self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range='DCF Analysis!A1',
                valueInputOption='USER_ENTERED',  # This parses formulas
                body=body
            ).execute()
            logger.info(f"Populated sheet with {len(data)} rows")
        except HttpError as e:
            logger.error(f"Failed to populate sheet: {e}")
            raise

    def _apply_formatting(
        self,
        spreadsheet_id: str,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> None:
        """
        Apply formatting to the spreadsheet.

        Args:
            spreadsheet_id: The ID of the spreadsheet
            financials: Financial data dictionary
            valuation: Valuation results dictionary
        """
        requests = []

        # Format header row (row 1)
        requests.append({
            'repeatCell': {
                'range': {
                    'sheetId': 0,
                    'startRowIndex': 0,
                    'endRowIndex': 1,
                    'startColumnIndex': 0,
                    'endColumnIndex': 10
                },
                'cell': {
                    'userEnteredFormat': {
                        'backgroundColor': {'red': 0.2, 'green': 0.3, 'blue': 0.5},
                        'textFormat': {
                            'foregroundColor': {'red': 1.0, 'green': 1.0, 'blue': 1.0},
                            'fontSize': 16,
                            'bold': True
                        },
                        'horizontalAlignment': 'CENTER'
                    }
                },
                'fields': 'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'
            }
        })

        # Format section headers
        section_rows = [7, 19, 27, 33]  # Approximate row indices for section headers
        for row in section_rows:
            requests.append({
                'repeatCell': {
                    'range': {
                        'sheetId': 0,
                        'startRowIndex': row,
                        'endRowIndex': row + 1,
                        'startColumnIndex': 0,
                        'endColumnIndex': 10
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'backgroundColor': {'red': 0.9, 'green': 0.9, 'blue': 0.9},
                            'textFormat': {
                                'bold': True,
                                'fontSize': 12
                            }
                        }
                    },
                    'fields': 'userEnteredFormat(backgroundColor,textFormat)'
                }
            })

        # Set column widths
        requests.append({
            'updateDimensionProperties': {
                'range': {
                    'sheetId': 0,
                    'dimension': 'COLUMNS',
                    'startIndex': 0,
                    'endIndex': 1
                },
                'properties': {
                    'pixelSize': 250
                },
                'fields': 'pixelSize'
            }
        })

        # Freeze first row
        requests.append({
            'updateSheetProperties': {
                'properties': {
                    'sheetId': 0,
                    'gridProperties': {
                        'frozenRowCount': 1
                    }
                },
                'fields': 'gridProperties.frozenRowCount'
            }
        })

        # Apply all formatting requests
        try:
            body = {
                'requests': requests
            }
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body=body
            ).execute()
            logger.info("Applied formatting successfully")
        except HttpError as e:
            logger.error(f"Failed to apply formatting: {e}")
            # Don't raise - formatting is not critical

    def get_sheet_url(self, spreadsheet_id: str) -> str:
        """
        Get the URL for a spreadsheet.

        Args:
            spreadsheet_id: The ID of the spreadsheet

        Returns:
            str: The URL to access the spreadsheet
        """
        return f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"
