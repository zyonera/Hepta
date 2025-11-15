# DCF Analysis Exporters - Quick Start Guide

## Installation

1. **Install dependencies:**
```bash
cd /c/Users/borgg/Desktop/Hepta
pip install -r requirements.txt
```

2. **Optional: Install only what you need:**
```bash
# For Excel export only
pip install openpyxl

# For Google Sheets export only
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib google-auth

# HTML export requires no additional dependencies
```

## Quick Examples

### 1. Generate an Excel Report (Easiest!)

```python
from src.exporters import ExcelExporter

# Create sample data
financials = {
    'company_name': 'Apple Inc.',
    'ticker': 'AAPL',
    'currency': 'USD',
    'current_price': 180.00,
    'shares_outstanding': 15_000_000_000,
    'total_debt': 120_000_000_000,
    'cash': 50_000_000_000,
    'revenue_growth_rate': 0.08,
    'ebitda_margin': 0.30,
    'capex_pct_revenue': 0.04,
    'nwc_pct_revenue': 0.05,
    'historical_revenue': [
        {'year': 2021, 'revenue': 365_000_000_000},
        {'year': 2022, 'revenue': 394_000_000_000},
        {'year': 2023, 'revenue': 383_000_000_000},
    ]
}

valuation = {
    'wacc': 0.09,
    'terminal_growth_rate': 0.025,
    'tax_rate': 0.21,
    'projection_years': 5,
    'cost_of_equity': 0.10,
    'cost_of_debt': 0.04,
    'equity_weight': 0.85,
    'debt_weight': 0.15,
    'enterprise_value': 3_000_000_000_000,
    'equity_value': 2_930_000_000_000,
    'value_per_share': 195.33,
}

# Create Excel file
exporter = ExcelExporter()
output_path = exporter.create_dcf_workbook(
    financials=financials,
    valuation=valuation,
    filename='AAPL_DCF_Analysis.xlsx'
)

print(f"Excel file created: {output_path}")
# Open the file and edit the YELLOW cells to see live recalculation!
```

### 2. Generate an HTML Report

```python
from src.exporters import HTMLReportGenerator

# Using the same data as above
generator = HTMLReportGenerator()
output_path = generator.generate_report(
    financials=financials,
    valuation=valuation,
    output_path='AAPL_DCF_Report.html'
)

print(f"HTML report created: {output_path}")
# Open in your browser to see the beautiful report!
```

### 3. Create a Google Sheet (Requires Setup)

**First, set up Google Cloud credentials (one-time setup):**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable "Google Sheets API"
4. Create a Service Account
5. Download the JSON credentials file

**Then use it:**

```python
from google.oauth2 import service_account
from src.exporters import GoogleSheetsExporter

# Load credentials
credentials = service_account.Credentials.from_service_account_file(
    'path/to/your-service-account-key.json',
    scopes=['https://www.googleapis.com/auth/spreadsheets']
)

# Create exporter
exporter = GoogleSheetsExporter(credentials)

# Create the sheet (using same data as above)
spreadsheet_id = exporter.create_dcf_sheet(
    financials=financials,
    valuation=valuation,
    title="AAPL DCF Analysis"
)

# Get the URL to share
url = exporter.get_sheet_url(spreadsheet_id)
print(f"Google Sheet created: {url}")
```

## Running the Example Script

```bash
cd /c/Users/borgg/Desktop/Hepta/src/exporters
python example_usage.py
```

This will generate sample Excel and HTML reports in the current directory.

## Running Tests

```bash
cd /c/Users/borgg/Desktop/Hepta/src/exporters
python -m pytest test_exporters.py -v

# Or with unittest
python test_exporters.py
```

## Key Features

### Excel & Google Sheets
- **Live formulas** - Edit assumptions (yellow cells) and see valuations update
- All calculations reference cells, not hardcoded values
- Professional formatting
- Easy to share and collaborate

### HTML Reports
- Beautiful responsive design
- Executive summary with key metrics
- Detailed financial tables
- **Sensitivity analysis** showing value at different WACC and growth rates
- Print-ready
- Mobile-friendly

## File Locations

All exporter modules are in:
```
C:\Users\borgg\Desktop\Hepta\src\exporters\
├── __init__.py           # Package initialization
├── google_sheets.py      # Google Sheets exporter
├── excel.py              # Excel exporter
├── html.py               # HTML report generator
├── example_usage.py      # Working examples
├── test_exporters.py     # Unit tests
└── README.md             # Full documentation
```

## Next Steps

1. **Customize the data** - Replace sample data with your company's financials
2. **Adjust assumptions** - Modify WACC, growth rates, margins, etc.
3. **Generate reports** - Create Excel, HTML, or Google Sheets outputs
4. **Share insights** - Send reports to stakeholders
5. **Iterate** - Edit assumptions in Excel/Sheets and see live updates

## Tips

- **Excel/Sheets:** Yellow highlighted cells are editable assumptions
- **HTML:** Use Ctrl+P to print the report
- **All formats:** Include realistic historical data for better projections
- **Sensitivity:** Check the HTML sensitivity table to understand valuation range

## Support

For detailed documentation, see: `C:\Users\borgg\Desktop\Hepta\src\exporters\README.md`

For examples, see: `C:\Users\borgg\Desktop\Hepta\src\exporters\example_usage.py`

## Common Issues

**Q: "ModuleNotFoundError: No module named 'openpyxl'"**
A: Run `pip install openpyxl`

**Q: "Google API error"**
A: Make sure you've enabled Google Sheets API and have valid credentials

**Q: "Formula not working in Excel"**
A: Make sure you're using Excel 2010 or later, or open in Google Sheets

**Q: "HTML report looks broken"**
A: Make sure you're opening it in a modern browser (Chrome, Firefox, Safari, Edge)
