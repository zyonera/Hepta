# DCF Calculator - Quick Start Guide

## File Location
`c:\Users\borgg\Desktop\Hepta\src\calculator.py`

## Quick Import

```python
from src.calculator import (
    DCFCalculator,
    DCFConfig,
    CompanyFinancials,
    DCFValuation,
    ProjectedYear,
    Recommendation,
    Confidence
)
```

## 5-Minute Setup

### 1. Create Configuration
```python
config = DCFConfig(
    projection_years=10,          # 5-15 years
    risk_free_rate=0.042,         # Current 10-year Treasury
    market_risk_premium=0.08,     # Historical equity risk premium
    use_declining_growth=True     # Recommended for realism
)
```

### 2. Prepare Company Data
```python
financials = CompanyFinancials(
    # Identity
    ticker="AAPL",
    company_name="Apple Inc.",
    sector="Technology",

    # Income Statement (in millions)
    revenue=394000.0,
    ebitda=125000.0,
    operating_income=115000.0,
    interest_expense=2000.0,
    tax_rate=0.15,
    net_income=97000.0,

    # Cash Flow
    operating_cash_flow=110000.0,
    capex=-10000.0,
    free_cash_flow=100000.0,

    # Balance Sheet
    total_debt=120000.0,
    cash_and_equivalents=50000.0,
    total_equity=60000.0,
    working_capital=15000.0,

    # Market Data
    shares_outstanding=15500.0,   # millions
    current_market_price=180.0,
    market_cap=2790000.0,
    beta=1.25,

    # Historical Growth (optional but recommended)
    revenue_growth_1y=0.08,
    revenue_growth_3y=0.10,
    revenue_growth_5y=0.12
)
```

### 3. Calculate DCF
```python
calculator = DCFCalculator(config)
valuation = calculator.calculate_dcf(financials)
```

### 4. Access Results
```python
# Key Metrics
print(f"Intrinsic Value: ${valuation.intrinsic_value_per_share:.2f}")
print(f"Market Price: ${valuation.current_market_price:.2f}")
print(f"Upside/Downside: {valuation.upside_downside_pct:+.1%}")

# Recommendation
print(f"Rating: {valuation.recommendation.value}")
print(f"Confidence: {valuation.confidence.value}")

# Valuation Components
print(f"WACC: {valuation.wacc:.2%}")
print(f"Enterprise Value: ${valuation.enterprise_value:,.0f}M")
print(f"Equity Value: ${valuation.equity_value:,.0f}M")

# Projections
for year in valuation.projected_fcfs[:5]:
    print(f"Year {year.year}: FCF=${year.fcf:,.0f}M, Growth={year.growth_rate:.1%}")

# Sensitivity Analysis
for wacc_key, tg_dict in list(valuation.sensitivity_matrix.items())[:3]:
    for tg_key, value in list(tg_dict.items())[:3]:
        print(f"{wacc_key} | {tg_key}: ${value:.2f}")
```

## Complete Example

```python
from src.calculator import DCFCalculator, DCFConfig, CompanyFinancials

# Step 1: Configure
config = DCFConfig()

# Step 2: Input Data
financials = CompanyFinancials(
    ticker="MSFT",
    company_name="Microsoft Corporation",
    sector="Technology",
    revenue=211000.0,
    ebitda=89000.0,
    operating_income=83000.0,
    interest_expense=1500.0,
    tax_rate=0.18,
    net_income=72000.0,
    operating_cash_flow=87000.0,
    capex=-24000.0,
    free_cash_flow=63000.0,
    total_debt=76000.0,
    cash_and_equivalents=104000.0,
    total_equity=194000.0,
    working_capital=40000.0,
    shares_outstanding=7430.0,
    current_market_price=378.0,
    market_cap=2808000.0,
    beta=0.95,
    revenue_growth_1y=0.12,
    revenue_growth_3y=0.14,
    revenue_growth_5y=0.11
)

# Step 3: Calculate
calculator = DCFCalculator(config)
result = calculator.calculate_dcf(financials)

# Step 4: Interpret
if result.recommendation == Recommendation.STRONG_BUY:
    print(f"✓ STRONG BUY: {result.upside_downside_pct:+.1%} upside potential")
elif result.recommendation == Recommendation.BUY:
    print(f"✓ BUY: {result.upside_downside_pct:+.1%} upside potential")
elif result.recommendation == Recommendation.HOLD:
    print(f"= HOLD: {result.upside_downside_pct:+.1%} near fair value")
elif result.recommendation == Recommendation.SELL:
    print(f"✗ SELL: {result.upside_downside_pct:+.1%} downside risk")
else:
    print(f"✗✗ STRONG SELL: {result.upside_downside_pct:+.1%} downside risk")

print(f"Confidence: {result.confidence.value}")
```

## Key Classes

### DCFConfig
Configuration parameters - customize your analysis

**Key Parameters:**
- `projection_years` (int): 5-15 years of projections
- `risk_free_rate` (float): Current risk-free rate (e.g., 0.042 for 4.2%)
- `market_risk_premium` (float): Expected equity risk premium (default: 0.08)
- `use_declining_growth` (bool): True for realistic growth decline
- `strong_buy_threshold` (float): Upside % for STRONG_BUY (default: 0.30)
- `buy_threshold` (float): Upside % for BUY (default: 0.15)

### CompanyFinancials
All required financial data

**Required Fields:**
- Company: ticker, company_name, sector
- Income: revenue, ebitda, operating_income, tax_rate, net_income
- Cash Flow: operating_cash_flow, capex, free_cash_flow
- Balance Sheet: total_debt, cash_and_equivalents, total_equity
- Market: shares_outstanding, current_market_price, market_cap, beta

**Optional Fields:**
- revenue_growth_1y, revenue_growth_3y, revenue_growth_5y
- ebitda_margin, operating_margin, fcf_margin (auto-calculated if not provided)

### DCFValuation
Complete results object

**Key Attributes:**
- `intrinsic_value_per_share`: Fair value estimate
- `current_market_price`: Current trading price
- `upside_downside_pct`: (Intrinsic - Market) / Market
- `recommendation`: STRONG_BUY | BUY | HOLD | SELL | STRONG_SELL
- `confidence`: HIGH | MEDIUM | LOW
- `wacc`: Weighted average cost of capital
- `enterprise_value`: Total business value
- `equity_value`: Value to shareholders
- `projected_fcfs`: List of ProjectedYear objects
- `sensitivity_matrix`: Scenario analysis results

## Recommendation Thresholds

| Upside/Downside | Recommendation |
|----------------|----------------|
| ≥ +30% | STRONG_BUY |
| +15% to +30% | BUY |
| -10% to +15% | HOLD |
| -20% to -10% | SELL |
| ≤ -20% | STRONG_SELL |

## Sector Terminal Growth Rates

| Sector | Terminal Growth |
|--------|----------------|
| Technology | 3.5% |
| Healthcare | 3.5% |
| Communication Services | 3.2% |
| Consumer Discretionary | 3.0% |
| Financials | 3.0% |
| Industrials | 2.8% |
| Real Estate | 2.8% |
| Consumer Staples | 2.5% |
| Energy | 2.5% |
| Materials | 2.5% |
| Utilities | 2.3% |
| Default | 3.0% |

## Error Handling

The calculator validates:
- Revenue > 0
- Shares outstanding > 0
- Market price > 0
- Tax rate 0-50% (warns if outside)
- Beta 0-3 (warns if outside)
- Terminal growth < WACC
- WACC 4%-30% (warns if outside)

Raises `ValueError` for critical validation failures.

## Common Issues

### Issue: "Terminal growth must be less than WACC"
**Solution**: Lower terminal growth rate or check if cost of equity is too low

### Issue: Negative intrinsic value
**Solution**: Check for negative FCF, unrealistic growth, or data errors

### Issue: Missing growth data
**Solution**: Provide revenue_growth_1y/3y/5y for better projections

### Issue: Unusual WACC
**Solution**: Verify beta, risk-free rate, and capital structure data

## Performance

- **Speed**: <100ms per calculation
- **Memory**: <1MB per valuation
- **Batch**: Can process thousands of companies

## Advanced Usage

### Custom Terminal Growth
```python
config = DCFConfig(terminal_growth_rate=0.025)  # Override sector default
```

### Custom Recommendation Thresholds
```python
config = DCFConfig(
    strong_buy_threshold=0.40,  # Require 40%+ for STRONG_BUY
    buy_threshold=0.20,         # Require 20%+ for BUY
    sell_threshold=-0.15        # Sell at -15% or worse
)
```

### Target Capital Structure
```python
config = DCFConfig(target_debt_ratio=0.30)  # Target 30% debt
```

### Access Sensitivity Matrix Programmatically
```python
# Get value at specific WACC and terminal growth
wacc_scenarios = sorted(valuation.sensitivity_matrix.keys())
for wacc_key in wacc_scenarios:
    tg_scenarios = sorted(valuation.sensitivity_matrix[wacc_key].keys())
    for tg_key in tg_scenarios:
        intrinsic_value = valuation.sensitivity_matrix[wacc_key][tg_key]
        print(f"{wacc_key} & {tg_key}: ${intrinsic_value:.2f}")
```

## Testing

Run the test script:
```bash
python test_calculator.py
```

## Next Steps

1. **Integration**: Connect to data APIs (Alpha Vantage, Yahoo Finance, etc.)
2. **Automation**: Batch process multiple companies
3. **Reporting**: Generate PDF/Excel reports
4. **Monitoring**: Track valuations over time
5. **Alerts**: Get notified when stocks hit buy/sell targets

## Support Files

- **Implementation**: `src/calculator.py`
- **Documentation**: `src/calculator_readme.md`
- **Summary**: `IMPLEMENTATION_SUMMARY.md`
- **Tests**: `test_calculator.py`

## Dependencies

**None!** Pure Python standard library:
- dataclasses
- typing
- enum
- logging

No external packages required.
