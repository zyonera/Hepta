# DCF Analysis Exporters

Professional export modules for Discounted Cash Flow (DCF) analysis, supporting multiple output formats with live formulas and beautiful formatting.

## Features

### Google Sheets Exporter
- Creates Google Sheets with **live Excel formulas**
- Editable assumptions that automatically recalculate valuations
- Professional formatting with color-coded sections
- Sections include:
  - Company information
  - Key assumptions (editable)
  - WACC calculation
  - Balance sheet items
  - Historical financials
  - Projected free cash flows
  - Valuation summary

### Excel Exporter
- Creates Excel workbooks with **live formulas**
- Yellow-highlighted editable cells for assumptions
- Professional formatting and styling
- Same comprehensive structure as Google Sheets
- Compatible with Excel, LibreOffice, and Google Sheets

### HTML Report Generator
- Beautiful, responsive HTML reports
- Professional gradient styling
- Interactive tables and charts
- Sections include:
  - Executive summary with key metrics
  - Detailed assumptions
  - WACC calculation breakdown
  - Historical performance analysis
  - Projected free cash flows
  - Valuation summary
  - **Sensitivity analysis table** (WACC vs Terminal Growth)
- Print-ready design
- Mobile-responsive layout

## Installation

```bash
# Install all dependencies
pip install -r requirements.txt

# Or install individually:

# For Excel export
pip install openpyxl

# For Google Sheets export
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib google-auth

# HTML export requires no additional dependencies
```

## Usage

### Google Sheets Export

```python
from google.oauth2 import service_account
from exporters import GoogleSheetsExporter

# Load credentials
credentials = service_account.Credentials.from_service_account_file(
    'path/to/service-account-key.json',
    scopes=['https://www.googleapis.com/auth/spreadsheets']
)

# Create exporter
exporter = GoogleSheetsExporter(credentials)

# Prepare data
financials = {
    'company_name': 'Tech Innovations Inc.',
    'ticker': 'TECH',
    'currency': 'USD',
    'current_price': 150.00,
    'shares_outstanding': 100_000_000,
    'total_debt': 500_000_000,
    'cash': 200_000_000,
    'revenue_growth_rate': 0.15,
    'ebitda_margin': 0.30,
    'capex_pct_revenue': 0.05,
    'nwc_pct_revenue': 0.10,
    'historical_revenue': [
        {'year': 2023, 'revenue': 2_100_000_000},
        # ... more years
    ]
}

valuation = {
    'wacc': 0.10,
    'terminal_growth_rate': 0.03,
    'tax_rate': 0.21,
    'projection_years': 5,
    'cost_of_equity': 0.12,
    'cost_of_debt': 0.04,
    'equity_weight': 0.70,
    'debt_weight': 0.30,
    'enterprise_value': 6_168_000_000,
    'equity_value': 5_868_000_000,
    'value_per_share': 58.68,
}

# Create the sheet
spreadsheet_id = exporter.create_dcf_sheet(financials, valuation)
url = exporter.get_sheet_url(spreadsheet_id)
print(f"Sheet created: {url}")
```

### Excel Export

```python
from exporters import ExcelExporter

# Create exporter
exporter = ExcelExporter()

# Create workbook (using same financials and valuation data)
output_path = exporter.create_dcf_workbook(
    financials=financials,
    valuation=valuation,
    filename='DCF_Analysis.xlsx'
)

print(f"Excel file created: {output_path}")
```

### HTML Report Export

```python
from exporters import HTMLReportGenerator

# Create generator
generator = HTMLReportGenerator()

# Generate report
output_path = generator.generate_report(
    financials=financials,
    valuation=valuation,
    output_path='DCF_Report.html'
)

print(f"HTML report created: {output_path}")
# Open in browser to view
```

## Data Structure

### Financials Dictionary

```python
financials = {
    # Company Information
    'company_name': str,          # Company name
    'ticker': str,                # Stock ticker symbol
    'currency': str,              # Currency code (e.g., 'USD')

    # Current Metrics
    'current_price': float,       # Current stock price
    'shares_outstanding': int,    # Number of shares

    # Balance Sheet
    'total_debt': float,          # Total debt
    'cash': float,                # Cash and equivalents

    # Assumptions
    'revenue_growth_rate': float, # Average revenue growth (decimal, e.g., 0.15 = 15%)
    'ebitda_margin': float,       # EBITDA margin (decimal, e.g., 0.30 = 30%)
    'capex_pct_revenue': float,   # CapEx as % of revenue (decimal)
    'nwc_pct_revenue': float,     # Net working capital as % of revenue (decimal)

    # Historical Data
    'historical_revenue': [       # List of historical revenue data
        {
            'year': int,          # Year
            'revenue': float      # Revenue amount
        },
        # ... more years
    ]
}
```

### Valuation Dictionary

```python
valuation = {
    # Core Assumptions
    'wacc': float,                    # Weighted average cost of capital (decimal)
    'terminal_growth_rate': float,    # Terminal growth rate (decimal)
    'tax_rate': float,                # Corporate tax rate (decimal)
    'projection_years': int,          # Number of projection years

    # WACC Components
    'cost_of_equity': float,          # Cost of equity (decimal)
    'cost_of_debt': float,            # After-tax cost of debt (decimal)
    'equity_weight': float,           # Equity weight in capital structure (decimal)
    'debt_weight': float,             # Debt weight in capital structure (decimal)

    # Calculated Values (optional, will be computed if not provided)
    'pv_fcf_sum': float,              # Sum of present value of FCFs
    'terminal_value': float,          # Terminal value
    'pv_terminal_value': float,       # Present value of terminal value
    'enterprise_value': float,        # Enterprise value
    'equity_value': float,            # Equity value
    'value_per_share': float,         # Intrinsic value per share
}
```

## Google Sheets Setup

To use the Google Sheets exporter, you need to set up Google Cloud credentials:

1. **Create a Google Cloud Project**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one

2. **Enable Google Sheets API**
   - In the Cloud Console, go to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

3. **Create Service Account**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "Service Account"
   - Fill in the details and create
   - Click on the created service account
   - Go to "Keys" tab
   - Click "Add Key" > "Create New Key"
   - Choose "JSON" and download the key file

4. **Use the Credentials**
   - Save the JSON key file securely
   - Use it in your code as shown in the examples

## Key Formula Features

### Editable Assumptions
All key assumptions are in dedicated cells that can be modified:
- WACC
- Terminal Growth Rate
- Revenue Growth Rate
- EBITDA Margin
- Tax Rate
- CapEx as % of Revenue
- NWC as % of Revenue

### Live Recalculation
When you change any assumption, all dependent calculations update automatically:
- Revenue projections
- EBITDA calculations
- NOPAT calculations
- Free cash flows
- Present values
- Terminal value
- Enterprise value
- Equity value
- Value per share
- Upside/Downside percentage

### Formula Examples
```excel
# Revenue projection (Year 1)
=base_revenue*(1+revenue_growth_rate)

# Revenue projection (Year 2+)
=previous_year_revenue*(1+revenue_growth_rate)

# EBITDA
=revenue*ebitda_margin

# Free Cash Flow
=NOPAT+D&A-CapEx-Change_in_NWC

# Terminal Value
=terminal_fcf*(1+terminal_growth)/(wacc-terminal_growth)

# Equity Value
=enterprise_value-total_debt+cash
```

## Sensitivity Analysis

The HTML report includes a sensitivity analysis table showing how the value per share changes with different:
- WACC assumptions (±2%)
- Terminal growth rate assumptions (±1%)

Color coding:
- 🟢 Green: >10% above base case
- 🟡 Yellow: ±10% of base case
- 🔴 Red: >10% below base case

## Error Handling

All exporters include comprehensive error handling:

```python
try:
    exporter = GoogleSheetsExporter(credentials)
    spreadsheet_id = exporter.create_dcf_sheet(financials, valuation)
except ImportError as e:
    print(f"Missing dependency: {e}")
except ValueError as e:
    print(f"Invalid data: {e}")
except IOError as e:
    print(f"File operation failed: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Logging

All exporters use Python's built-in logging module:

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Now exporter operations will be logged
exporter = ExcelExporter()
# INFO - ExcelExporter initialized successfully
```

## Examples

See `example_usage.py` for complete working examples of all exporters.

## Type Hints

All modules use comprehensive type hints for better IDE support:

```python
def create_dcf_sheet(
    self,
    financials: Dict[str, Any],
    valuation: Dict[str, Any],
    title: Optional[str] = None
) -> str:
    """Create a DCF analysis sheet."""
    pass
```

## Production-Ready Features

- ✅ Comprehensive docstrings
- ✅ Type hints throughout
- ✅ Error handling and validation
- ✅ Logging support
- ✅ Professional formatting
- ✅ Mobile-responsive (HTML)
- ✅ Print-ready (HTML)
- ✅ Formula-based calculations
- ✅ Modular and extensible
- ✅ Well-documented code

## License

This code is provided as-is for educational and commercial use.

## Support

For issues or questions, please refer to the inline documentation and examples.
