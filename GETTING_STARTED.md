# Getting Started with Hepta DCF Analyzer

## Quick Start Guide

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Key

Edit the `.env` file and add your Alpha Vantage API key:

```bash
# Open .env file
# Replace the placeholder with your actual API key
ALPHA_VANTAGE_KEY=your_actual_key_here
```

Get a free API key at: https://www.alphavantage.co/support/#api-key

### 3. Run Your First Analysis

```bash
# Analyze Apple Inc.
python -m src.main AAPL
```

Or run interactively:

```bash
python -m src.main
# Then enter ticker when prompted
```

### 4. Export Results

After analysis completes, choose export option:
- Option 1: Excel file (.xlsx)
- Option 2: No export

## Example Session

```bash
$ python -m src.main MSFT

======================================================================
  HEPTA - Advanced DCF Stock Valuation Analyzer
======================================================================

======================================================================
  Starting DCF Analysis for MSFT
======================================================================

Step 1/4: Fetching financial data from Alpha Vantage...

Step 2/4: Analyzing financial statements...

Step 3/4: Calculating DCF valuation...

Step 4/4: Analysis complete!

[Analysis results displayed here...]

Would you like to export the results?
1. Excel file (.xlsx)
2. No export

Choose (1-2): 1

Excel file created: DCF_MSFT_20251115.xlsx

Analysis complete!
```

## Customizing Analysis

### Modify DCF Assumptions

Edit `.env` file to customize:

```env
# Conservative analysis
DCF_WACC=0.12                  # Higher discount rate
DCF_TERMINAL_GROWTH=0.020      # Lower growth assumption
DCF_MARGIN_OF_SAFETY=0.30      # Larger safety margin
DCF_CONSERVATIVE_MODE=True     # Apply conservative adjustments
```

### Run Different Scenarios

```bash
# Base case
python -m src.main AAPL

# Edit .env for conservative assumptions
# Run conservative case
python -m src.main AAPL

# Edit .env for optimistic assumptions
# Run optimistic case
python -m src.main AAPL
```

## Supported Tickers

Any publicly traded stock with data available on Alpha Vantage:
- US Stocks: AAPL, MSFT, GOOGL, AMZN, etc.
- International: Add exchange suffix (e.g., VOD.LON)

## Tips for Best Results

1. **Stable Companies**: DCF works best for established companies with predictable cash flows
2. **Complete Data**: Some tickers may have incomplete financial data
3. **Sector Knowledge**: Understand the sector to validate assumptions
4. **Rate Limits**: Free API allows 5 calls/minute - wait between analyses
5. **Multiple Scenarios**: Run conservative, base, and optimistic cases

## Troubleshooting

### "API Rate Limit Exceeded"
Wait 60 seconds between analyses or upgrade to premium API

### "No Data Available"
- Verify ticker symbol is correct
- Try adding exchange suffix for international stocks
- Check if company reports financial statements

### Import Errors
Reinstall dependencies:
```bash
pip install -r requirements.txt
```

## Next Steps

1. Read the full README.md for detailed documentation
2. Explore src/config.py to understand sector-specific settings
3. Customize DCF parameters in .env for your investment style
4. Export results to Excel and adjust formulas for sensitivity analysis

Happy analyzing!
