# Hepta DCF Analyzer - Project Summary

## Overview

Hepta is a production-ready Discounted Cash Flow (DCF) stock valuation analyzer that fetches real-time financial data and calculates intrinsic stock values.

## Complete File Structure

```
Hepta/
├── src/
│   ├── __init__.py                 # Package initialization
│   ├── main.py                     # Main CLI application (DCFAnalyzer class)
│   ├── config.py                   # DCF configuration with sector-specific settings
│   ├── collector.py                # Async data fetching from Alpha Vantage
│   │
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── financial_analyzer.py  # Analyzes financial statements
│   │   └── dcf_calculator.py      # Performs DCF calculations
│   │
│   └── exporters/
│       ├── __init__.py
│       ├── excel_exporter.py      # Excel export with formulas
│       └── google_sheets.py       # Google Sheets export
│
├── requirements.txt               # Python dependencies
├── .env                          # Your API keys (DO NOT COMMIT)
├── .env.example                  # Environment template
├── README.md                     # Full documentation
├── GETTING_STARTED.md           # Quick start guide
├── PROJECT_SUMMARY.md           # This file
└── test_installation.py         # Installation verification script
```

## Key Components

### 1. Main Application (src/main.py)

**DCFAnalyzer Class:**
- `__init__(config)` - Initialize all components
- `analyze_stock(ticker)` - Orchestrates complete analysis pipeline
- `_print_results(financials, valuation)` - Beautiful console output

**main() Function:**
- CLI entry point
- Gets user input for ticker
- Runs analysis
- Offers export options

### 2. Configuration (src/config.py)

**DCFConfig Class:**
- Valuation parameters (WACC, growth rates, etc.)
- Sector-specific terminal growth rates
- Validation and conservative mode
- Environment variable loading

### 3. Data Collection (src/collector.py)

**FinancialDataCollector Class:**
- Async parallel API calls to Alpha Vantage
- Fetches: overview, income statement, balance sheet, cash flow, quote
- Error handling and retry logic

### 4. Analysis Module

**FinancialAnalyzer (src/analysis/financial_analyzer.py):**
- Parses raw financial data
- Calculates growth rates, margins, ratios
- Extracts key metrics for DCF

**DCFCalculator (src/analysis/dcf_calculator.py):**
- Projects future cash flows
- Calculates terminal value
- Discounts to present value
- Computes intrinsic value per share

### 5. Exporters

**ExcelExporter (src/exporters/excel_exporter.py):**
- Creates formatted Excel files
- Includes all calculations and assumptions
- Professional formatting

**GoogleSheetsExporter (src/exporters/google_sheets.py):**
- Creates Google Sheets with live formulas
- Editable assumptions with auto-recalculation
- Formatted and shareable

## Usage Flow

```
1. User Input
   └─> Enter ticker symbol (e.g., AAPL)

2. Data Collection
   └─> Fetch data from Alpha Vantage API
       ├─> Company overview
       ├─> Income statements (5 years)
       ├─> Balance sheets (5 years)
       ├─> Cash flow statements (5 years)
       └─> Current quote

3. Financial Analysis
   └─> Extract and calculate:
       ├─> Revenue growth rate
       ├─> Operating margins
       ├─> CapEx as % of revenue
       ├─> Working capital requirements
       └─> Historical FCF

4. DCF Valuation
   └─> Calculate:
       ├─> Project 5 years of FCF
       ├─> Calculate terminal value
       ├─> Discount to present value
       ├─> Enterprise value
       ├─> Equity value
       └─> Intrinsic value per share

5. Results Display
   └─> Console output with:
       ├─> Company info
       ├─> Financial metrics
       ├─> DCF assumptions
       ├─> Projected cash flows
       ├─> Valuation summary
       └─> Investment recommendation

6. Export (Optional)
   └─> Export to Excel or Google Sheets
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API key
# Edit .env and add: ALPHA_VANTAGE_KEY=your_key

# 3. Test installation
python test_installation.py

# 4. Run analysis
python -m src.main AAPL
```

## Key Features

- **Async Performance**: Parallel API calls for fast data fetching
- **Sector Intelligence**: Applies sector-specific growth rates automatically
- **Configurable**: Customize all DCF assumptions via .env
- **Professional Output**: Clean console display with formatted tables
- **Export Ready**: Excel and Google Sheets export with formulas
- **Error Handling**: Robust error handling throughout
- **Production Ready**: Clean architecture, proper error handling, logging

## DCF Methodology

**Formula:**
```
Intrinsic Value = (PV of Projected FCF + PV of Terminal Value - Net Debt) / Shares

Where:
- FCF = NOPAT + D&A - CapEx - Change in NWC
- Terminal Value = Final FCF × (1 + g) / (WACC - g)
- PV = Future Value / (1 + WACC)^year
```

## Default Assumptions

- **WACC**: 10%
- **Terminal Growth**: 2.5% (varies by sector)
- **Tax Rate**: 21%
- **Projection Years**: 5
- **Margin of Safety**: 20%

All customizable in .env file!

## API Requirements

**Alpha Vantage** (Required):
- Free API key: https://www.alphavantage.co/support/#api-key
- 5 calls/minute, 500 calls/day (free tier)

**Google Cloud** (Optional, for Sheets export):
- Service account credentials
- Google Sheets API enabled

## Example Analysis Output

```
======================================================================
  DCF VALUATION REPORT
======================================================================

Company:     Apple Inc.
Ticker:      AAPL
Sector:      Technology

----------------------------------------------------------------------
CURRENT METRICS
----------------------------------------------------------------------
Current Price:        $178.50
Market Cap:           $2,850,000,000,000

----------------------------------------------------------------------
VALUATION SUMMARY
----------------------------------------------------------------------
Intrinsic Value per Share:    $195.50
Target Price (w/ Margin):     $156.40
Current Price:                $178.50

Upside/Downside:              +9.52%

======================================================================
  RECOMMENDATION: BUY
======================================================================
```

## Testing

```bash
# Verify installation
python test_installation.py

# Run quick test
python -m src.main AAPL
```

## Customization Examples

### Conservative Analysis
```env
DCF_WACC=0.12
DCF_TERMINAL_GROWTH=0.020
DCF_MARGIN_OF_SAFETY=0.30
DCF_CONSERVATIVE_MODE=True
```

### Growth Stock Analysis
```env
DCF_WACC=0.09
DCF_TERMINAL_GROWTH=0.035
DCF_MARGIN_OF_SAFETY=0.15
```

## Support

1. Read README.md for full documentation
2. Check GETTING_STARTED.md for quick start
3. Run test_installation.py to verify setup
4. Review src/config.py for all parameters

## Development

The project follows clean architecture principles:
- Separation of concerns (data, analysis, calculation, export)
- Async/await for performance
- Type hints for code clarity
- Comprehensive error handling
- Modular design for easy extension

## Next Steps

1. Test with different stock tickers
2. Experiment with different assumptions
3. Compare results with market prices
4. Run scenario analyses (conservative, base, optimistic)
5. Export to Excel and build sensitivity tables

---

**Ready to analyze stocks like a professional investor!**
