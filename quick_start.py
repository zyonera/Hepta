"""
Quick Start DCF Analysis Script
================================
Run DCF valuation on any stock with a single command!

Usage:
    python quick_start.py              # Analyze NVIDIA (default)
    python quick_start.py AAPL         # Analyze Apple
    python quick_start.py MSFT         # Analyze Microsoft
"""

import asyncio
import sys
from datetime import datetime

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

# Simple API key - update this with your Alpha Vantage API key
ALPHA_VANTAGE_KEY = "ctx7sk-1f25758e-907e-4efb-8a22-0bdfa08ce35e"

# DCF Analysis Configuration
class SimpleConfig:
    """Simple configuration for DCF analysis"""
    def __init__(self):
        self.alpha_vantage_key = ALPHA_VANTAGE_KEY
        self.risk_free_rate = 0.045          # 4.5% (10-year Treasury)
        self.market_return = 0.10            # 10% market return
        self.tax_rate = 0.21                 # 21% corporate tax
        self.terminal_growth = 0.025         # 2.5% perpetual growth
        self.forecast_years = 5              # 5-year projection
        self.wacc_override = None            # Set to override WACC (e.g., 0.10 for 10%)


async def analyze_stock(ticker: str):
    """Run complete DCF analysis on a stock"""

    print("=" * 80)
    print(f"  DCF VALUATION ANALYSIS - {ticker}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print()

    # Step 1: Collect data
    print(f"📊 Step 1: Fetching financial data for {ticker}...")
    print("   (Making 5 parallel API calls to Alpha Vantage...)")

    import aiohttp

    config = SimpleConfig()
    base_url = "https://www.alphavantage.co/query"

    async with aiohttp.ClientSession() as session:
        # Make 5 parallel API calls
        tasks = []

        # 1. Company Overview
        tasks.append(session.get(base_url, params={
            'function': 'OVERVIEW',
            'symbol': ticker,
            'apikey': config.alpha_vantage_key
        }))

        # 2. Income Statement
        tasks.append(session.get(base_url, params={
            'function': 'INCOME_STATEMENT',
            'symbol': ticker,
            'apikey': config.alpha_vantage_key
        }))

        # 3. Balance Sheet
        tasks.append(session.get(base_url, params={
            'function': 'BALANCE_SHEET',
            'symbol': ticker,
            'apikey': config.alpha_vantage_key
        }))

        # 4. Cash Flow
        tasks.append(session.get(base_url, params={
            'function': 'CASH_FLOW',
            'symbol': ticker,
            'apikey': config.alpha_vantage_key
        }))

        # 5. Current Quote
        tasks.append(session.get(base_url, params={
            'function': 'GLOBAL_QUOTE',
            'symbol': ticker,
            'apikey': config.alpha_vantage_key
        }))

        responses = await asyncio.gather(*tasks)

        # Parse responses
        overview = await responses[0].json()
        income = await responses[1].json()
        balance = await responses[2].json()
        cashflow = await responses[3].json()
        quote = await responses[4].json()

    # Check for errors
    if 'Error Message' in overview or 'Note' in overview:
        print(f"\n❌ ERROR: Could not fetch data for {ticker}")
        if 'Note' in overview:
            print(f"   API limit reached. Please wait or use a different API key.")
        else:
            print(f"   {overview.get('Error Message', 'Unknown error')}")
        return

    print("   ✓ Data fetched successfully!\n")

    # Step 2: Extract key data
    print("📈 Step 2: Extracting financial metrics...")

    company_name = overview.get('Name', ticker)
    sector = overview.get('Sector', 'Unknown')
    current_price = float(quote.get('Global Quote', {}).get('05. price', 0))
    shares_outstanding = float(overview.get('SharesOutstanding', 0))
    beta = float(overview.get('Beta', 1.2))

    # Get latest balance sheet data
    latest_balance = balance.get('annualReports', [{}])[0]
    total_debt = float(latest_balance.get('shortTermDebt', 0)) + float(latest_balance.get('longTermDebt', 0))
    cash = float(latest_balance.get('cashAndCashEquivalentsAtCarryingValue', 0))

    # Get revenue history (last 5 years)
    annual_income = income.get('annualReports', [])[:5]
    revenues = [float(r.get('totalRevenue', 0)) for r in annual_income]
    revenues.reverse()  # Oldest to newest

    # Get operating cash flow history
    annual_cf = cashflow.get('annualReports', [])[:5]
    ocf_history = [float(cf.get('operatingCashflow', 0)) for cf in annual_cf]
    ocf_history.reverse()

    # Get CapEx history
    capex_history = [abs(float(cf.get('capitalExpenditures', 0))) for cf in annual_cf]
    capex_history.reverse()

    # Calculate FCF history
    fcf_history = [ocf - capex for ocf, capex in zip(ocf_history, capex_history)]

    print(f"   Company: {company_name}")
    print(f"   Sector: {sector}")
    print(f"   Current Price: ${current_price:,.2f}")
    print(f"   Shares Outstanding: {shares_outstanding/1e6:,.1f}M")
    print(f"   Market Cap: ${(current_price * shares_outstanding)/1e9:,.2f}B")
    print(f"   ✓ Metrics extracted!\n")

    # Step 3: Calculate DCF
    print("💰 Step 3: Running DCF valuation...")

    # Calculate WACC
    cost_of_equity = config.risk_free_rate + beta * (config.market_return - config.risk_free_rate)
    market_cap = current_price * shares_outstanding
    total_value = market_cap + total_debt

    if total_value > 0:
        weight_equity = market_cap / total_value
        weight_debt = total_debt / total_value
        cost_of_debt = 0.05  # Assume 5%
        wacc = weight_equity * cost_of_equity + weight_debt * cost_of_debt * (1 - config.tax_rate)
    else:
        wacc = cost_of_equity

    if config.wacc_override:
        wacc = config.wacc_override

    print(f"   WACC: {wacc*100:.2f}%")
    print(f"   Cost of Equity: {cost_of_equity*100:.2f}%")
    print(f"   Terminal Growth: {config.terminal_growth*100:.2f}%")

    # Calculate historical growth
    if len(revenues) >= 2 and revenues[-1] > 0 and revenues[-2] > 0:
        recent_growth = (revenues[-1] - revenues[-2]) / revenues[-2]
    else:
        recent_growth = 0.10

    # Project FCF for next 5 years
    projected_fcf = []
    current_fcf = fcf_history[-1] if fcf_history else revenues[-1] * 0.15

    print(f"\n   Projected Free Cash Flows:")
    for year in range(1, config.forecast_years + 1):
        # Declining growth rate
        weight = (year - 1) / (config.forecast_years - 1)
        growth_rate = recent_growth * (1 - weight) + config.terminal_growth * weight
        growth_rate = max(growth_rate, config.terminal_growth)

        current_fcf = current_fcf * (1 + growth_rate)
        discount_factor = 1 / ((1 + wacc) ** year)
        pv = current_fcf * discount_factor

        projected_fcf.append({'year': year, 'fcf': current_fcf, 'pv': pv})
        print(f"   Year {year}: ${current_fcf/1e9:,.2f}B → PV: ${pv/1e9:,.2f}B (growth: {growth_rate*100:.1f}%)")

    # Calculate terminal value
    terminal_fcf = current_fcf * (1 + config.terminal_growth)
    terminal_value = terminal_fcf / (wacc - config.terminal_growth)
    pv_terminal_value = terminal_value / ((1 + wacc) ** config.forecast_years)

    print(f"\n   Terminal Value: ${terminal_value/1e9:,.2f}B")
    print(f"   PV of Terminal Value: ${pv_terminal_value/1e9:,.2f}B")

    # Calculate enterprise and equity value
    pv_of_fcfs = sum(p['pv'] for p in projected_fcf)
    enterprise_value = pv_of_fcfs + pv_terminal_value
    equity_value = enterprise_value + cash - total_debt
    intrinsic_value_per_share = equity_value / shares_outstanding

    # Calculate upside/downside
    upside = ((intrinsic_value_per_share - current_price) / current_price) * 100

    print(f"\n   PV of Projected FCFs: ${pv_of_fcfs/1e9:,.2f}B")
    print(f"   Enterprise Value: ${enterprise_value/1e9:,.2f}B")
    print(f"   (+) Cash: ${cash/1e9:,.2f}B")
    print(f"   (-) Debt: ${total_debt/1e9:,.2f}B")
    print(f"   Equity Value: ${equity_value/1e9:,.2f}B")

    # Step 4: Display results
    print("\n" + "=" * 80)
    print("  VALUATION RESULTS")
    print("=" * 80)
    print()
    print(f"  Current Market Price:     ${current_price:,.2f}")
    print(f"  Intrinsic Value:          ${intrinsic_value_per_share:,.2f}")
    print(f"  Upside/Downside:          {upside:+.2f}%")
    print()

    # Recommendation
    if upside > 20:
        recommendation = "STRONG BUY 🚀"
        color = "green"
    elif upside > 10:
        recommendation = "BUY ✓"
        color = "green"
    elif upside > -10:
        recommendation = "HOLD ≈"
        color = "yellow"
    elif upside > -20:
        recommendation = "SELL ✗"
        color = "red"
    else:
        recommendation = "STRONG SELL ⚠"
        color = "red"

    print(f"  RECOMMENDATION:           {recommendation}")
    print()
    print("=" * 80)
    print()

    # Summary stats
    print("📊 Financial Summary:")
    print(f"   Revenue (latest):    ${revenues[-1]/1e9:,.2f}B")
    print(f"   FCF (latest):        ${fcf_history[-1]/1e9:,.2f}B")
    print(f"   Total Debt:          ${total_debt/1e9:,.2f}B")
    print(f"   Cash:                ${cash/1e9:,.2f}B")
    print(f"   Net Debt:            ${(total_debt-cash)/1e9:,.2f}B")
    print()

    print("✅ Analysis complete!")
    print()

    # Step 5: Export to Excel with formulas
    if EXCEL_AVAILABLE:
        print("📄 Step 4: Exporting to Excel with live formulas...")
        filename = f"{ticker}_DCF_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        try:
            export_to_excel(
                ticker=ticker,
                company_name=company_name,
                sector=sector,
                current_price=current_price,
                shares_outstanding=shares_outstanding,
                total_debt=total_debt,
                cash=cash,
                revenues=revenues,
                fcf_history=fcf_history,
                wacc=wacc,
                cost_of_equity=cost_of_equity,
                terminal_growth=config.terminal_growth,
                tax_rate=config.tax_rate,
                recent_growth=recent_growth,
                projected_fcf=projected_fcf,
                terminal_value=terminal_value,
                pv_terminal_value=pv_terminal_value,
                pv_of_fcfs=pv_of_fcfs,
                enterprise_value=enterprise_value,
                equity_value=equity_value,
                intrinsic_value=intrinsic_value_per_share,
                filename=filename
            )
            print(f"   ✓ Excel file created: {filename}")
            print(f"   → All formulas are live! Edit assumptions to see values update.")
        except Exception as e:
            print(f"   ⚠ Could not create Excel file: {e}")
    else:
        print("\n💡 Install openpyxl to enable Excel export: pip install openpyxl")

    print()


def export_to_excel(ticker, company_name, sector, current_price, shares_outstanding,
                    total_debt, cash, revenues, fcf_history, wacc, cost_of_equity,
                    terminal_growth, tax_rate, recent_growth, projected_fcf,
                    terminal_value, pv_terminal_value, pv_of_fcfs, enterprise_value,
                    equity_value, intrinsic_value, filename):
    """Export DCF analysis to Excel with complete formulas"""

    wb = Workbook()
    ws = wb.active
    ws.title = "DCF Analysis"

    row = 1

    # Header
    ws['A1'] = 'DCF VALUATION MODEL'
    ws['A1'].font = Font(size=16, bold=True, color='FFFFFF')
    ws['A1'].fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A1:F1')
    row = 3

    # Company Info
    ws[f'A{row}'] = 'Company:'
    ws[f'B{row}'] = company_name
    row += 1
    ws[f'A{row}'] = 'Ticker:'
    ws[f'B{row}'] = ticker
    row += 1
    ws[f'A{row}'] = 'Sector:'
    ws[f'B{row}'] = sector
    row += 1
    ws[f'A{row}'] = 'Analysis Date:'
    ws[f'B{row}'] = datetime.now().strftime('%Y-%m-%d')
    row += 2

    # KEY ASSUMPTIONS (EDITABLE)
    ws[f'A{row}'] = 'KEY ASSUMPTIONS (EDITABLE - Change these!)'
    ws[f'A{row}'].font = Font(bold=True, size=12)
    ws[f'A{row}'].fill = PatternFill(start_color='FFC000', end_color='FFC000', fill_type='solid')
    row += 1

    ws[f'A{row}'] = 'Assumption'
    ws[f'B{row}'] = 'Value'
    ws[f'C{row}'] = 'Note'
    row += 1

    # Store cell references for formulas
    wacc_cell = f'B{row}'
    ws[f'A{row}'] = 'WACC'
    ws[f'B{row}'] = wacc
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Discount rate'
    row += 1

    terminal_growth_cell = f'B{row}'
    ws[f'A{row}'] = 'Terminal Growth'
    ws[f'B{row}'] = terminal_growth
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Perpetual growth rate'
    row += 1

    revenue_growth_cell = f'B{row}'
    ws[f'A{row}'] = 'Revenue Growth'
    ws[f'B{row}'] = recent_growth
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Annual revenue growth'
    row += 1

    ebitda_margin_cell = f'B{row}'
    ws[f'A{row}'] = 'EBITDA Margin'
    ws[f'B{row}'] = 0.30  # 30% default
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Operating margin'
    row += 1

    tax_rate_cell = f'B{row}'
    ws[f'A{row}'] = 'Tax Rate'
    ws[f'B{row}'] = tax_rate
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Corporate tax rate'
    row += 1

    capex_pct_cell = f'B{row}'
    ws[f'A{row}'] = 'CapEx % of Revenue'
    ws[f'B{row}'] = 0.03  # 3% default
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Capital expenditure'
    row += 1

    nwc_pct_cell = f'B{row}'
    ws[f'A{row}'] = 'NWC % of Revenue'
    ws[f'B{row}'] = 0.05  # 5% default
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].fill = PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')
    ws[f'C{row}'] = 'Working capital change'
    row += 2

    # BALANCE SHEET DATA
    ws[f'A{row}'] = 'BALANCE SHEET DATA'
    ws[f'A{row}'].font = Font(bold=True, size=12)
    row += 1

    total_debt_cell = f'B{row}'
    ws[f'A{row}'] = 'Total Debt'
    ws[f'B{row}'] = total_debt
    ws[f'B{row}'].number_format = '#,##0'
    row += 1

    cash_cell = f'B{row}'
    ws[f'A{row}'] = 'Cash & Equivalents'
    ws[f'B{row}'] = cash
    ws[f'B{row}'].number_format = '#,##0'
    row += 1

    shares_cell = f'B{row}'
    ws[f'A{row}'] = 'Shares Outstanding'
    ws[f'B{row}'] = shares_outstanding
    ws[f'B{row}'].number_format = '#,##0'
    row += 1

    current_price_cell = f'B{row}'
    ws[f'A{row}'] = 'Current Stock Price'
    ws[f'B{row}'] = current_price
    ws[f'B{row}'].number_format = '$#,##0.00'
    row += 2

    # PROJECTED FREE CASH FLOW
    ws[f'A{row}'] = 'PROJECTED FREE CASH FLOW'
    ws[f'A{row}'].font = Font(bold=True, size=12)
    ws[f'A{row}'].fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
    row += 1

    # Headers
    ws[f'A{row}'] = 'Metric'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{row}'] = f'Year {i+1}'
        ws[f'{col}{row}'].font = Font(bold=True)
    row += 1

    # Get base revenue (latest historical)
    base_revenue = revenues[-1] if revenues else 0

    # Row numbers for formulas
    revenue_row = row
    ebitda_row = row + 1
    ebit_row = row + 2
    tax_row = row + 3
    nopat_row = row + 4
    da_row = row + 5
    capex_row = row + 6
    nwc_row = row + 7
    fcf_row = row + 8
    discount_row = row + 9
    pv_row = row + 10

    # Revenue with formulas
    ws[f'A{revenue_row}'] = 'Revenue'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        if i == 0:
            ws[f'{col}{revenue_row}'] = f'={base_revenue}*(1+{revenue_growth_cell})'
        else:
            prev_col = get_column_letter(i + 1)
            ws[f'{col}{revenue_row}'] = f'={prev_col}{revenue_row}*(1+{revenue_growth_cell})'
        ws[f'{col}{revenue_row}'].number_format = '#,##0'

    # EBITDA
    ws[f'A{ebitda_row}'] = 'EBITDA'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{ebitda_row}'] = f'={col}{revenue_row}*{ebitda_margin_cell}'
        ws[f'{col}{ebitda_row}'].number_format = '#,##0'

    # EBIT (EBITDA - D&A, assume D&A = 2% of revenue)
    ws[f'A{ebit_row}'] = 'EBIT'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{ebit_row}'] = f'={col}{ebitda_row}-{col}{revenue_row}*0.02'
        ws[f'{col}{ebit_row}'].number_format = '#,##0'

    # Taxes
    ws[f'A{tax_row}'] = 'Taxes'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{tax_row}'] = f'={col}{ebit_row}*{tax_rate_cell}'
        ws[f'{col}{tax_row}'].number_format = '#,##0'

    # NOPAT
    ws[f'A{nopat_row}'] = 'NOPAT'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{nopat_row}'] = f'={col}{ebit_row}-{col}{tax_row}'
        ws[f'{col}{nopat_row}'].number_format = '#,##0'

    # Add back D&A
    ws[f'A{da_row}'] = '(+) D&A'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{da_row}'] = f'={col}{revenue_row}*0.02'
        ws[f'{col}{da_row}'].number_format = '#,##0'

    # CapEx
    ws[f'A{capex_row}'] = '(-) CapEx'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{capex_row}'] = f'=-{col}{revenue_row}*{capex_pct_cell}'
        ws[f'{col}{capex_row}'].number_format = '#,##0'

    # Change in NWC
    ws[f'A{nwc_row}'] = '(-) Change in NWC'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        if i == 0:
            ws[f'{col}{nwc_row}'] = f'=-{col}{revenue_row}*{nwc_pct_cell}'
        else:
            prev_col = get_column_letter(i + 1)
            ws[f'{col}{nwc_row}'] = f'=-({col}{revenue_row}-{prev_col}{revenue_row})*{nwc_pct_cell}'
        ws[f'{col}{nwc_row}'].number_format = '#,##0'

    # Free Cash Flow
    ws[f'A{fcf_row}'] = 'FREE CASH FLOW'
    ws[f'A{fcf_row}'].font = Font(bold=True)
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{fcf_row}'] = f'={col}{nopat_row}+{col}{da_row}+{col}{capex_row}+{col}{nwc_row}'
        ws[f'{col}{fcf_row}'].number_format = '#,##0'
        ws[f'{col}{fcf_row}'].font = Font(bold=True)
        ws[f'{col}{fcf_row}'].fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')

    # Discount Factor
    ws[f'A{discount_row}'] = 'Discount Factor'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{discount_row}'] = f'=1/((1+{wacc_cell})^{i+1})'
        ws[f'{col}{discount_row}'].number_format = '0.0000'

    # Present Value
    ws[f'A{pv_row}'] = 'Present Value'
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws[f'{col}{pv_row}'] = f'={col}{fcf_row}*{col}{discount_row}'
        ws[f'{col}{pv_row}'].number_format = '#,##0'

    row = pv_row + 2

    # VALUATION SUMMARY
    ws[f'A{row}'] = 'VALUATION SUMMARY'
    ws[f'A{row}'].font = Font(bold=True, size=14, color='FFFFFF')
    ws[f'A{row}'].fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    ws[f'A{row}'].alignment = Alignment(horizontal='center')
    ws.merge_cells(f'A{row}:C{row}')
    row += 1

    # Sum of PV FCFs
    last_col = get_column_letter(len(projected_fcf) + 1)
    ws[f'A{row}'] = 'PV of Projected FCFs'
    ws[f'B{row}'] = f'=SUM(B{pv_row}:{last_col}{pv_row})'
    ws[f'B{row}'].number_format = '$#,##0'
    pv_fcf_sum_cell = f'B{row}'
    row += 1

    # Terminal Value
    terminal_fcf_col = last_col
    ws[f'A{row}'] = 'Terminal Value'
    ws[f'B{row}'] = f'={terminal_fcf_col}{fcf_row}*(1+{terminal_growth_cell})/({wacc_cell}-{terminal_growth_cell})'
    ws[f'B{row}'].number_format = '$#,##0'
    tv_cell = f'B{row}'
    row += 1

    # PV Terminal Value
    ws[f'A{row}'] = 'PV of Terminal Value'
    ws[f'B{row}'] = f'={tv_cell}/((1+{wacc_cell})^{len(projected_fcf)})'
    ws[f'B{row}'].number_format = '$#,##0'
    pv_tv_cell = f'B{row}'
    row += 1

    # Enterprise Value
    ws[f'A{row}'] = 'ENTERPRISE VALUE'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'={pv_fcf_sum_cell}+{pv_tv_cell}'
    ws[f'B{row}'].number_format = '$#,##0'
    ws[f'B{row}'].font = Font(bold=True)
    ev_cell = f'B{row}'
    row += 1

    # Add Cash
    ws[f'A{row}'] = '(+) Cash'
    ws[f'B{row}'] = f'={cash_cell}'
    ws[f'B{row}'].number_format = '$#,##0'
    row += 1

    # Subtract Debt
    ws[f'A{row}'] = '(-) Debt'
    ws[f'B{row}'] = f'=-{total_debt_cell}'
    ws[f'B{row}'].number_format = '$#,##0'
    row += 1

    # Equity Value
    ws[f'A{row}'] = 'EQUITY VALUE'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'={ev_cell}+{cash_cell}-{total_debt_cell}'
    ws[f'B{row}'].number_format = '$#,##0'
    ws[f'B{row}'].font = Font(bold=True)
    equity_cell = f'B{row}'
    row += 1

    # Shares Outstanding
    ws[f'A{row}'] = 'Shares Outstanding'
    ws[f'B{row}'] = f'={shares_cell}'
    ws[f'B{row}'].number_format = '#,##0'
    row += 1

    # INTRINSIC VALUE PER SHARE
    ws[f'A{row}'] = 'INTRINSIC VALUE PER SHARE'
    ws[f'A{row}'].font = Font(bold=True, size=12, color='FFFFFF')
    ws[f'A{row}'].fill = PatternFill(start_color='00B050', end_color='00B050', fill_type='solid')
    ws[f'B{row}'] = f'={equity_cell}/{shares_cell}'
    ws[f'B{row}'].number_format = '$#,##0.00'
    ws[f'B{row}'].font = Font(bold=True, size=12, color='FFFFFF')
    ws[f'B{row}'].fill = PatternFill(start_color='00B050', end_color='00B050', fill_type='solid')
    intrinsic_cell = f'B{row}'
    row += 1

    # Current Price
    ws[f'A{row}'] = 'Current Market Price'
    ws[f'B{row}'] = f'={current_price_cell}'
    ws[f'B{row}'].number_format = '$#,##0.00'
    row += 1

    # Upside/Downside
    ws[f'A{row}'] = 'Upside/(Downside)'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'=({intrinsic_cell}-{current_price_cell})/{current_price_cell}'
    ws[f'B{row}'].number_format = '0.00%'
    ws[f'B{row}'].font = Font(bold=True)

    # Set column widths
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 25
    for i in range(len(projected_fcf)):
        col = get_column_letter(i + 2)
        ws.column_dimensions[col].width = 15

    # Save workbook
    wb.save(filename)


def main():
    """Main entry point"""
    # Get ticker from command line or use default
    if len(sys.argv) > 1:
        ticker = sys.argv[1].upper()
    else:
        ticker = "NVDA"  # Default to NVIDIA

    # Run analysis
    try:
        asyncio.run(analyze_stock(ticker))
    except KeyboardInterrupt:
        print("\n\n⚠ Analysis cancelled by user.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check your API key in the script")
        print("2. Make sure you have internet connection")
        print("3. Verify the ticker symbol is correct")
        print("4. Install required package: pip install aiohttp")


if __name__ == "__main__":
    main()
