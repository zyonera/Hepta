# Financial Data Collector - Quick Start Guide

## Overview

The `FinancialDataCollector` module provides asynchronous access to Alpha Vantage's financial data API for DCF (Discounted Cash Flow) analysis.

## Quick Installation

```bash
# Install dependencies
pip install aiohttp python-dotenv

# Set up API key in .env file
echo "ALPHA_VANTAGE_API_KEY=your_key_here" > .env
```

## Basic Usage

### Simple Example

```python
import asyncio
from src.collector import FinancialDataCollector

async def main():
    # Initialize (loads API key from environment)
    collector = FinancialDataCollector()

    # Fetch all data for a ticker
    data = await collector.fetch_all_data('AAPL')

    # Access the data
    print(f"Company: {data['overview']['Name']}")
    print(f"Price: ${data['quote']['Global Quote']['05. price']}")

asyncio.run(main())
```

### With Explicit API Key

```python
collector = FinancialDataCollector(api_key="your_api_key", timeout=30)
```

## What Data Does It Fetch?

The collector makes **5 parallel API calls** to get:

1. **Overview** - Company fundamentals (sector, P/E ratio, market cap, etc.)
2. **Income Statement** - Annual and quarterly revenue, profit, EPS
3. **Balance Sheet** - Assets, liabilities, shareholder equity
4. **Cash Flow** - Operating, investing, financing cash flows
5. **Quote** - Current stock price and trading data

## Response Structure

```python
{
    'ticker': 'AAPL',
    'overview': {...},           # Company overview data
    'income_statement': {...},   # Income statements
    'balance_sheet': {...},      # Balance sheets
    'cash_flow': {...},          # Cash flow statements
    'quote': {...},              # Current quote
    'errors': {                  # Error tracking
        'overview': None,         # None = success
        'income_statement': None,
        'balance_sheet': None,
        'cash_flow': None,
        'quote': None
    }
}
```

## Accessing Specific Data

### Company Information

```python
overview = data['overview']
print(f"Name: {overview['Name']}")
print(f"Sector: {overview['Sector']}")
print(f"Market Cap: {overview['MarketCapitalization']}")
print(f"P/E Ratio: {overview['PERatio']}")
```

### Latest Financial Statements

```python
# Latest annual income statement
income = data['income_statement']['annualReports'][0]
print(f"Revenue: ${income['totalRevenue']}")
print(f"Net Income: ${income['netIncome']}")

# Latest balance sheet
balance = data['balance_sheet']['annualReports'][0]
print(f"Total Assets: ${balance['totalAssets']}")

# Latest cash flow
cash_flow = data['cash_flow']['annualReports'][0]
print(f"Operating CF: ${cash_flow['operatingCashflow']}")
```

### Current Stock Quote

```python
quote = data['quote']['Global Quote']
print(f"Price: ${quote['05. price']}")
print(f"Change: {quote['10. change percent']}")
print(f"Volume: {quote['06. volume']}")
```

## Error Handling

```python
data = await collector.fetch_all_data('AAPL')

# Check for any errors
if any(data['errors'].values()):
    print("Some endpoints failed:")
    for endpoint, error in data['errors'].items():
        if error:
            print(f"  {endpoint}: {error}")

# Safely access data (will be None if error occurred)
if data['overview']:
    print(f"Company: {data['overview']['Name']}")
else:
    print("Overview data not available")
```

## Common Use Cases

### Fetching Multiple Stocks

```python
async def analyze_portfolio(tickers):
    collector = FinancialDataCollector()

    for ticker in tickers:
        data = await collector.fetch_all_data(ticker)
        print(f"{ticker}: ${data['quote']['Global Quote']['05. price']}")

        # Wait to respect API rate limits (5 calls/minute)
        await asyncio.sleep(12)  # 60 seconds / 5 calls

asyncio.run(analyze_portfolio(['AAPL', 'MSFT', 'GOOGL']))
```

### DCF Valuation Inputs

```python
data = await collector.fetch_all_data('AAPL')

# Extract key DCF inputs
fcf_data = []
for year in data['cash_flow']['annualReports'][:5]:
    operating_cf = float(year['operatingCashflow'])
    capex = float(year['capitalExpenditures'])
    fcf = operating_cf - abs(capex)
    fcf_data.append(fcf)

# Get current valuation metrics
overview = data['overview']
shares_outstanding = float(overview['SharesOutstanding'])
current_price = float(data['quote']['Global Quote']['05. price'])
```

## Configuration Options

### Timeout Configuration

```python
# Default timeout: 30 seconds
collector = FinancialDataCollector()

# Custom timeout: 60 seconds
collector = FinancialDataCollector(timeout=60)
```

### Environment Variables

Create a `.env` file:

```bash
ALPHA_VANTAGE_API_KEY=your_api_key_here
```

The collector automatically loads from this file.

## API Rate Limits

### Free Tier
- **25 requests per day**
- **5 requests per minute**

Each `fetch_all_data()` call uses **5 requests** (one per endpoint).

### Managing Rate Limits

```python
import asyncio

async def fetch_with_delay(ticker):
    collector = FinancialDataCollector()
    data = await collector.fetch_all_data(ticker)

    # Wait 60 seconds before next ticker (to stay under 5/min limit)
    await asyncio.sleep(60)

    return data
```

## Performance

### Execution Time
- **Parallel execution**: 2-5 seconds per ticker
- **Sequential would be**: 10-15 seconds per ticker
- **Speedup**: 3-5x faster using `asyncio.gather()`

## Troubleshooting

### "API key required" Error

**Solution**: Set the API key in `.env` or pass explicitly:
```python
collector = FinancialDataCollector(api_key="your_key")
```

### "API rate limit exceeded" Error

**Solution**: Wait 1 minute between requests:
```python
await asyncio.sleep(60)
```

### "Invalid ticker symbol" Error

**Solution**: Verify the ticker symbol:
```python
# Correct
data = await collector.fetch_all_data('AAPL')  # Apple Inc.

# Incorrect
data = await collector.fetch_all_data('APPLE')  # Invalid
```

### Empty or None Data

**Solution**: Check the `errors` dictionary:
```python
if data['overview'] is None:
    print(f"Error: {data['errors']['overview']}")
```

## Advanced Features

### Custom Session Management

```python
import aiohttp

async def batch_fetch(tickers):
    collector = FinancialDataCollector()
    results = []

    for ticker in tickers:
        data = await collector.fetch_all_data(ticker)
        results.append(data)
        await asyncio.sleep(12)  # Rate limit management

    return results
```

### Data Validation

```python
def validate_data(data):
    """Ensure all required fields are present."""
    required_endpoints = ['overview', 'income_statement', 'quote']

    for endpoint in required_endpoints:
        if data[endpoint] is None:
            return False, f"Missing {endpoint} data"

    return True, "Data is valid"

data = await collector.fetch_all_data('AAPL')
is_valid, message = validate_data(data)
print(message)
```

## Integration with DCF Analysis

```python
from src.collector import FinancialDataCollector
from src.calculator import DCFCalculator

async def perform_dcf_analysis(ticker):
    # Fetch data
    collector = FinancialDataCollector()
    data = await collector.fetch_all_data(ticker)

    # Extract financial metrics
    # ... process data for DCF inputs ...

    # Run DCF calculation
    # calculator = DCFCalculator(...)
    # valuation = calculator.calculate()

    return valuation
```

## Complete Example

```python
import asyncio
from dotenv import load_dotenv
from src.collector import FinancialDataCollector

async def main():
    # Load environment variables
    load_dotenv()

    # Initialize collector
    collector = FinancialDataCollector()

    # Fetch data
    print("Fetching data for Apple Inc. (AAPL)...")
    data = await collector.fetch_all_data('AAPL')

    # Check for errors
    if any(data['errors'].values()):
        print("\nErrors encountered:")
        for endpoint, error in data['errors'].items():
            if error:
                print(f"  {endpoint}: {error}")
        return

    # Display results
    print("\n" + "="*60)
    print("COMPANY OVERVIEW")
    print("="*60)
    overview = data['overview']
    print(f"Name:        {overview['Name']}")
    print(f"Sector:      {overview['Sector']}")
    print(f"Market Cap:  ${overview['MarketCapitalization']}")
    print(f"P/E Ratio:   {overview['PERatio']}")

    print("\n" + "="*60)
    print("CURRENT QUOTE")
    print("="*60)
    quote = data['quote']['Global Quote']
    print(f"Price:       ${quote['05. price']}")
    print(f"Change:      {quote['10. change percent']}")
    print(f"Volume:      {quote['06. volume']}")

    print("\n" + "="*60)
    print("LATEST FINANCIALS")
    print("="*60)
    income = data['income_statement']['annualReports'][0]
    print(f"Revenue:     ${income['totalRevenue']}")
    print(f"Net Income:  ${income['netIncome']}")
    print(f"EPS:         ${income['eps']}")

if __name__ == "__main__":
    asyncio.run(main())
```

## Next Steps

1. Run the example: `python example_usage.py`
2. Run tests: `python test_collector.py`
3. Read technical docs: See `TECHNICAL_DOCS.md`
4. Build DCF analysis: Integrate with calculator module

## Support

- API Documentation: https://www.alphavantage.co/documentation/
- Get API Key: https://www.alphavantage.co/support/#api-key
- Module Issues: See project repository
