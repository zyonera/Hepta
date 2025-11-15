"""
Example usage of the FinancialDataCollector module.

This script demonstrates how to use the collector to fetch financial data
from Alpha Vantage API for DCF analysis.
"""

import asyncio
import os
from dotenv import load_dotenv
from src.collector import FinancialDataCollector


async def analyze_stock(ticker: str):
    """
    Fetch and display financial data for a given stock ticker.

    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL', 'MSFT', 'GOOGL')
    """
    # Load environment variables
    load_dotenv()

    # Initialize collector (API key loaded from environment variable)
    # The collector will automatically use ALPHA_VANTAGE_API_KEY from .env
    collector = FinancialDataCollector(timeout=30)

    print(f"Fetching financial data for {ticker}...")
    print("Making 5 parallel API calls to Alpha Vantage:\n")

    # Fetch all data in parallel
    data = await collector.fetch_all_data(ticker)

    # Display results
    print("=" * 80)
    print(f"RESULTS FOR {ticker}")
    print("=" * 80)

    # Check for errors
    has_errors = any(data['errors'].values())
    if has_errors:
        print("\nERRORS ENCOUNTERED:")
        print("-" * 80)
        for endpoint, error in data['errors'].items():
            if error:
                print(f"  {endpoint}: {error}")
        print()

    # Display Overview Data
    if data['overview']:
        print("\nCOMPANY OVERVIEW:")
        print("-" * 80)
        overview = data['overview']
        print(f"  Name:                 {overview.get('Name', 'N/A')}")
        print(f"  Symbol:               {overview.get('Symbol', 'N/A')}")
        print(f"  Sector:               {overview.get('Sector', 'N/A')}")
        print(f"  Industry:             {overview.get('Industry', 'N/A')}")
        print(f"  Market Cap:           ${overview.get('MarketCapitalization', 'N/A')}")
        print(f"  P/E Ratio:            {overview.get('PERatio', 'N/A')}")
        print(f"  EPS:                  ${overview.get('EPS', 'N/A')}")
        print(f"  Dividend Yield:       {overview.get('DividendYield', 'N/A')}")
        print(f"  52 Week High:         ${overview.get('52WeekHigh', 'N/A')}")
        print(f"  52 Week Low:          ${overview.get('52WeekLow', 'N/A')}")

    # Display Quote Data
    if data['quote']:
        print("\nCURRENT QUOTE:")
        print("-" * 80)
        quote = data['quote'].get('Global Quote', {})
        print(f"  Current Price:        ${quote.get('05. price', 'N/A')}")
        print(f"  Change:               {quote.get('09. change', 'N/A')}")
        print(f"  Change Percent:       {quote.get('10. change percent', 'N/A')}")
        print(f"  Volume:               {quote.get('06. volume', 'N/A')}")
        print(f"  Previous Close:       ${quote.get('08. previous close', 'N/A')}")
        print(f"  Open:                 ${quote.get('02. open', 'N/A')}")
        print(f"  High:                 ${quote.get('03. high', 'N/A')}")
        print(f"  Low:                  ${quote.get('04. low', 'N/A')}")

    # Display Income Statement Summary
    if data['income_statement']:
        print("\nINCOME STATEMENT:")
        print("-" * 80)
        income = data['income_statement']
        annual_reports = income.get('annualReports', [])
        if annual_reports:
            latest = annual_reports[0]
            print(f"  Fiscal Date:          {latest.get('fiscalDateEnding', 'N/A')}")
            print(f"  Total Revenue:        ${latest.get('totalRevenue', 'N/A')}")
            print(f"  Gross Profit:         ${latest.get('grossProfit', 'N/A')}")
            print(f"  Operating Income:     ${latest.get('operatingIncome', 'N/A')}")
            print(f"  Net Income:           ${latest.get('netIncome', 'N/A')}")
            print(f"  EPS:                  ${latest.get('eps', 'N/A')}")

    # Display Balance Sheet Summary
    if data['balance_sheet']:
        print("\nBALANCE SHEET:")
        print("-" * 80)
        balance = data['balance_sheet']
        annual_reports = balance.get('annualReports', [])
        if annual_reports:
            latest = annual_reports[0]
            print(f"  Fiscal Date:          {latest.get('fiscalDateEnding', 'N/A')}")
            print(f"  Total Assets:         ${latest.get('totalAssets', 'N/A')}")
            print(f"  Total Liabilities:    ${latest.get('totalLiabilities', 'N/A')}")
            print(f"  Total Equity:         ${latest.get('totalShareholderEquity', 'N/A')}")
            print(f"  Current Assets:       ${latest.get('currentAssets', 'N/A')}")
            print(f"  Current Liabilities:  ${latest.get('currentLiabilities', 'N/A')}")

    # Display Cash Flow Summary
    if data['cash_flow']:
        print("\nCASH FLOW:")
        print("-" * 80)
        cash_flow = data['cash_flow']
        annual_reports = cash_flow.get('annualReports', [])
        if annual_reports:
            latest = annual_reports[0]
            print(f"  Fiscal Date:          {latest.get('fiscalDateEnding', 'N/A')}")
            print(f"  Operating Cash Flow:  ${latest.get('operatingCashflow', 'N/A')}")
            print(f"  Investing Cash Flow:  ${latest.get('cashflowFromInvestment', 'N/A')}")
            print(f"  Financing Cash Flow:  ${latest.get('cashflowFromFinancing', 'N/A')}")
            print(f"  Capital Expenditures: ${latest.get('capitalExpenditures', 'N/A')}")

    print("\n" + "=" * 80)
    print("Data collection complete!")
    print("=" * 80)


async def main():
    """Main entry point for the example script."""
    # Example: Fetch data for Apple Inc.
    await analyze_stock('AAPL')

    # Uncomment to test other stocks:
    # await analyze_stock('MSFT')
    # await analyze_stock('GOOGL')
    # await analyze_stock('TSLA')


if __name__ == "__main__":
    asyncio.run(main())
