"""
Example usage of DCF exporters.

This script demonstrates how to use the Google Sheets, Excel, and HTML exporters
to create DCF analysis reports.
"""

import os
from datetime import datetime
from google.oauth2 import service_account
from exporters import GoogleSheetsExporter, ExcelExporter, HTMLReportGenerator


def get_sample_data():
    """Generate sample financial and valuation data for demonstration."""
    financials = {
        'company_name': 'Tech Innovations Inc.',
        'ticker': 'TECH',
        'currency': 'USD',
        'current_price': 150.00,
        'shares_outstanding': 100_000_000,
        'total_debt': 500_000_000,
        'cash': 200_000_000,
        'revenue_growth_rate': 0.15,  # 15%
        'ebitda_margin': 0.30,  # 30%
        'capex_pct_revenue': 0.05,  # 5%
        'nwc_pct_revenue': 0.10,  # 10%
        'historical_revenue': [
            {'year': 2019, 'revenue': 1_000_000_000},
            {'year': 2020, 'revenue': 1_200_000_000},
            {'year': 2021, 'revenue': 1_500_000_000},
            {'year': 2022, 'revenue': 1_800_000_000},
            {'year': 2023, 'revenue': 2_100_000_000},
        ]
    }

    valuation = {
        'wacc': 0.10,  # 10%
        'terminal_growth_rate': 0.03,  # 3%
        'tax_rate': 0.21,  # 21%
        'projection_years': 5,
        'cost_of_equity': 0.12,  # 12%
        'cost_of_debt': 0.04,  # 4%
        'equity_weight': 0.70,  # 70%
        'debt_weight': 0.30,  # 30%
        # Calculated values (in a real scenario, these would be computed)
        'pv_fcf_sum': 1_200_000_000,
        'terminal_value': 8_000_000_000,
        'pv_terminal_value': 4_968_000_000,
        'enterprise_value': 6_168_000_000,
        'equity_value': 5_868_000_000,
        'value_per_share': 58.68,
    }

    return financials, valuation


def example_google_sheets_export():
    """
    Example: Export DCF analysis to Google Sheets.

    Note: Requires Google Cloud credentials with Sheets API enabled.
    """
    print("=" * 60)
    print("GOOGLE SHEETS EXPORT EXAMPLE")
    print("=" * 60)

    # Load credentials from service account file
    # You need to create a service account and download the JSON key file
    credentials_file = 'path/to/your/service-account-key.json'

    if not os.path.exists(credentials_file):
        print(f"Skipping: Credentials file not found at {credentials_file}")
        print("To use Google Sheets export:")
        print("1. Create a Google Cloud project")
        print("2. Enable Google Sheets API")
        print("3. Create a service account")
        print("4. Download the JSON key file")
        print("5. Update the credentials_file path above")
        return

    try:
        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )

        # Create exporter
        exporter = GoogleSheetsExporter(credentials)

        # Get sample data
        financials, valuation = get_sample_data()

        # Create the Google Sheet
        spreadsheet_id = exporter.create_dcf_sheet(
            financials=financials,
            valuation=valuation,
            title="DCF Analysis - Tech Innovations Inc."
        )

        # Get the URL
        url = exporter.get_sheet_url(spreadsheet_id)

        print(f"\nSuccess! Google Sheet created.")
        print(f"Spreadsheet ID: {spreadsheet_id}")
        print(f"URL: {url}")
        print("\nThe sheet contains live formulas - you can edit assumptions and see results update!")

    except Exception as e:
        print(f"Error: {e}")


def example_excel_export():
    """
    Example: Export DCF analysis to Excel.
    """
    print("\n" + "=" * 60)
    print("EXCEL EXPORT EXAMPLE")
    print("=" * 60)

    try:
        # Create exporter
        exporter = ExcelExporter()

        # Get sample data
        financials, valuation = get_sample_data()

        # Create output filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'DCF_Analysis_{timestamp}.xlsx'

        # Create the Excel file
        output_path = exporter.create_dcf_workbook(
            financials=financials,
            valuation=valuation,
            filename=filename
        )

        print(f"\nSuccess! Excel file created.")
        print(f"File path: {output_path}")
        print("\nThe workbook contains live formulas - you can edit assumptions (yellow cells) and see results update!")

        # Get file size
        file_size = os.path.getsize(output_path)
        print(f"File size: {file_size:,} bytes")

    except Exception as e:
        print(f"Error: {e}")


def example_html_export():
    """
    Example: Export DCF analysis to HTML report.
    """
    print("\n" + "=" * 60)
    print("HTML REPORT EXPORT EXAMPLE")
    print("=" * 60)

    try:
        # Create exporter
        exporter = HTMLReportGenerator()

        # Get sample data
        financials, valuation = get_sample_data()

        # Create output filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'DCF_Report_{timestamp}.html'

        # Generate the HTML report
        output_path = exporter.generate_report(
            financials=financials,
            valuation=valuation,
            output_path=filename
        )

        print(f"\nSuccess! HTML report created.")
        print(f"File path: {output_path}")
        print("\nOpen the file in a web browser to view the professional DCF report!")
        print("The report includes:")
        print("  - Executive summary with key metrics")
        print("  - Detailed assumptions")
        print("  - WACC calculation breakdown")
        print("  - Historical performance analysis")
        print("  - Projected free cash flows")
        print("  - Valuation summary")
        print("  - Sensitivity analysis table")

        # Get file size
        file_size = os.path.getsize(output_path)
        print(f"\nFile size: {file_size:,} bytes")

    except Exception as e:
        print(f"Error: {e}")


def example_all_exports():
    """
    Example: Export DCF analysis to all formats.
    """
    print("\n" + "=" * 60)
    print("EXPORTING TO ALL FORMATS")
    print("=" * 60)

    financials, valuation = get_sample_data()

    print("\nCompany:", financials['company_name'])
    print("Ticker:", financials['ticker'])
    print("Current Price:", f"${financials['current_price']:.2f}")
    print("Calculated Value per Share:", f"${valuation['value_per_share']:.2f}")

    upside = ((valuation['value_per_share'] - financials['current_price']) /
              financials['current_price']) * 100
    print(f"Upside/(Downside): {upside:+.2f}%")

    # Export to each format
    example_excel_export()
    example_html_export()
    # example_google_sheets_export()  # Commented out as it requires credentials


if __name__ == '__main__':
    print("DCF ANALYSIS EXPORTERS - EXAMPLE USAGE")
    print("=" * 60)
    print("\nThis script demonstrates how to use the DCF exporters.\n")

    # Run examples
    example_all_exports()

    print("\n" + "=" * 60)
    print("EXAMPLES COMPLETED")
    print("=" * 60)
    print("\nCheck the generated files in the current directory.")
