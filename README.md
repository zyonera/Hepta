# Hepta - Advanced DCF Stock Valuation Analyzer

A professional-grade Discounted Cash Flow (DCF) analysis tool that provides intrinsic stock valuations using real-time financial data from Alpha Vantage.

## Features

- Automated Data Collection: Fetches comprehensive financial data asynchronously from Alpha Vantage API
- Advanced DCF Calculations: Implements industry-standard DCF methodology with customizable assumptions
- Sector-Specific Analysis: Applies sector-appropriate growth rates and metrics
- Multiple Export Formats: Export results to Excel (.xlsx) or Google Sheets with live formulas
- Beautiful Console Output: Clean, formatted terminal output with investment recommendations
- Highly Configurable: Customize WACC, terminal growth rates, tax rates, and more
- Error Handling: Robust error handling and validation throughout the pipeline
- Async Architecture: Fast parallel API calls for optimal performance

## Project Structure

```
Hepta/
├── src/
│   ├── __init__.py                 # Package initialization
│   ├── main.py                     # Main CLI application
│   ├── config.py                   # DCF configuration and parameters
│   ├── collector.py                # Financial data collection from APIs
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── financial_analyzer.py  # Financial statement analysis
│   │   └── dcf_calculator.py      # DCF valuation calculations
│   └── exporters/
│       ├── __init__.py
│       ├── excel_exporter.py      # Excel file export
│       └── google_sheets.py       # Google Sheets export
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
└── README.md                      # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- Alpha Vantage API key (free at https://www.alphavantage.co/support/#api-key)
- (Optional) Google Cloud credentials for Google Sheets export

### Setup

1. Clone or download the repository

```bash
cd /path/to/Hepta
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your Alpha Vantage API key:

```env
ALPHA_VANTAGE_KEY=your_actual_api_key_here
```

## Usage

### Basic Usage

Run analysis for a stock ticker:

```bash
python -m src.main AAPL
```

Or run interactively:

```bash
python -m src.main
```

### Export Options

After analysis completes, you can export results:

1. Excel - Creates a `.xlsx` file with formulas
2. Google Sheets - Creates a Google Sheet (requires credentials)

## Configuration

### DCF Parameters

Customize valuation assumptions in `.env`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| DCF_WACC | 0.10 | Weighted Average Cost of Capital (10%) |
| DCF_TERMINAL_GROWTH | 0.025 | Long-term growth rate (2.5%) |
| DCF_TAX_RATE | 0.21 | Corporate tax rate (21%) |
| DCF_PROJECTION_YEARS | 5 | Years to project cash flows |
| DCF_RISK_FREE_RATE | 0.045 | Risk-free rate for CAPM (4.5%) |
| DCF_MARKET_RISK_PREMIUM | 0.085 | Market risk premium (8.5%) |
| DCF_DEBT_RATIO | 0.30 | Target debt-to-equity ratio |
| DCF_COST_OF_DEBT | 0.05 | After-tax cost of debt (5%) |
| DCF_MARGIN_OF_SAFETY | 0.20 | Safety margin discount (20%) |

### Sector-Specific Growth Rates

The tool automatically applies sector-appropriate terminal growth rates:

- Technology/Software: 3.5% - 4.5%
- Healthcare: 2.8% - 3.5%
- Financial Services: 2.3% - 2.6%
- Consumer Staples: 2.3%
- Energy: 2.0% - 2.2%
- Utilities: 2.0%

See `src/config.py` for the complete list.

## API Requirements

### Alpha Vantage API

Free Tier Limits:
- 5 API calls per minute
- 500 API calls per day

Required Endpoints:
- OVERVIEW - Company overview and fundamentals
- INCOME_STATEMENT - Annual and quarterly income statements
- BALANCE_SHEET - Annual and quarterly balance sheets
- CASH_FLOW - Annual and quarterly cash flow statements
- GLOBAL_QUOTE - Current stock price

## How DCF Valuation Works

### Methodology

1. Project Future Cash Flows
   - Project revenue for 5 years (configurable)
   - Apply EBITDA margins to estimate profitability
   - Calculate Free Cash Flow (FCF) = NOPAT + D&A - CapEx - Change in NWC

2. Calculate Terminal Value
   - Terminal Value = Final FCF × (1 + g) / (WACC - g)
   - Where g = terminal growth rate (sector-specific)

3. Discount to Present Value
   - Discount each FCF and terminal value using WACC
   - PV = FCF / (1 + WACC)^year

4. Calculate Enterprise Value
   - Enterprise Value = Sum of PV of FCFs + PV of Terminal Value

5. Calculate Equity Value
   - Equity Value = Enterprise Value - Net Debt + Cash

6. Per Share Valuation
   - Intrinsic Value = Equity Value / Shares Outstanding
   - Target Price = Intrinsic Value × (1 - Margin of Safety)

## Limitations

- API Dependency: Relies on Alpha Vantage data quality and availability
- Assumptions Sensitivity: DCF values are highly sensitive to assumptions (WACC, growth rates)
- Historical Data: Uses historical trends which may not predict future performance
- No Guarantee: This is a valuation tool, not investment advice
- Rate Limits: Subject to API rate limits (5 calls/minute for free tier)

## Best Practices

1. Compare Multiple Scenarios: Run analyses with different assumptions
2. Cross-Reference: Compare DCF results with other valuation methods
3. Understand the Business: DCF is most reliable for stable, predictable businesses
4. Margin of Safety: Always apply a margin of safety for uncertainty
5. Regular Updates: Re-run analysis quarterly when new financials are released

## Disclaimer

This tool is for educational and research purposes only. It does not constitute financial advice. Always conduct your own research and consult with financial professionals before making investment decisions.

## License

MIT License - Feel free to use and modify for your own purposes.

---

Built with passion for fundamental analysis and value investing
