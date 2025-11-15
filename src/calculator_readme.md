# DCF Calculation Engine Documentation

## Overview

The DCF (Discounted Cash Flow) calculation engine at `src/calculator.py` implements a comprehensive, production-ready valuation methodology. This document explains the implementation details, methodology, and usage.

## Architecture

### Data Classes

#### 1. ProjectedYear
Holds one year of projected financials:
- `year`: Projection year (1-10)
- `revenue`: Projected revenue
- `ebitda`: Projected EBITDA
- `capex`: Capital expenditures
- `nwc_change`: Change in net working capital
- `fcf`: Free cash flow
- `growth_rate`: Revenue growth rate for the year

#### 2. DCFValuation
Complete DCF valuation results including:
- **WACC Metrics**: `wacc`, `terminal_growth_rate`
- **Projections**: `projected_fcfs` (list of ProjectedYear objects)
- **Present Values**: `discounted_cash_flows`, `pv_of_fcfs`, `pv_terminal_value`
- **Valuation**: `enterprise_value`, `equity_value`, `intrinsic_value_per_share`
- **Market Comparison**: `current_market_price`, `upside_downside_pct`
- **Recommendations**: `recommendation` (BUY/SELL/HOLD), `confidence` (HIGH/MEDIUM/LOW)
- **Sensitivity**: `sensitivity_matrix` for scenario analysis

#### 3. CompanyFinancials
Input data structure containing:
- Company information (ticker, name, sector)
- Income statement data (revenue, EBITDA, operating income, taxes)
- Cash flow data (operating CF, CapEx, FCF)
- Balance sheet data (debt, cash, equity, working capital)
- Market data (shares, price, market cap, beta)
- Historical growth metrics

#### 4. DCFConfig
Configuration parameters for DCF calculation:
- Projection period (default: 10 years)
- Market assumptions (risk-free rate, market risk premium)
- Terminal growth rates
- Growth modeling options
- Recommendation thresholds
- Sensitivity analysis ranges

## 7-Step DCF Methodology

### Step 1: Calculate WACC
**Method**: `_calculate_wacc()`

Calculates the Weighted Average Cost of Capital using:

```
WACC = (E/V × Cost of Equity) + (D/V × Cost of Debt × (1 - Tax Rate))
```

Where:
- **Cost of Equity** = Risk-Free Rate + Beta × Market Risk Premium (CAPM)
- **Cost of Debt** = Interest Expense / Total Debt
- **E/V** = Equity weight in capital structure
- **D/V** = Debt weight in capital structure

**Features**:
- Uses CAPM for cost of equity
- Supports target capital structure override
- Validates WACC is within reasonable bounds (4%-30%)
- Logs component breakdown for transparency

### Step 2: Project Free Cash Flows
**Method**: `_project_fcf()`

Projects 5-10 years of free cash flows with:

**Growth Modeling**:
- Estimates initial growth from weighted historical data
- Implements declining growth schedule (optional)
- Linear interpolation from initial to terminal growth
- Caps growth at reasonable levels (-20% to 50%)

**FCF Calculation**:
```
FCF = NOPAT + D&A - CapEx - ΔNWCge
```

Where:
- **NOPAT** = EBIT × (1 - Tax Rate)
- **D&A** = Depreciation & Amortization (estimated as % of revenue)
- **CapEx** = Capital Expenditures (declining % of revenue)
- **ΔNWC** = Change in Net Working Capital (5% of revenue growth)

**Assumptions**:
- EBITDA margin maintains or slightly improves
- CapEx intensity decreases as company matures
- NWC grows with revenue
- D&A approximated at 3% of revenue

### Step 3: Calculate Terminal Value
**Method**: `_calculate_terminal_value()`

Uses Gordon Growth Model:

```
Terminal Value = FCF(n+1) / (WACC - g)
               = FCF(n) × (1 + g) / (WACC - g)
```

**Features**:
- Sector-specific terminal growth rates
- Validates terminal growth < WACC
- Handles negative FCF edge cases
- Configurable growth bounds (2.5%-4.0%)

**Sector Terminal Growth Rates**:
- Technology: 3.5%
- Healthcare: 3.5%
- Consumer Discretionary: 3.0%
- Financials: 3.0%
- Industrials: 2.8%
- Consumer Staples: 2.5%
- Energy: 2.5%
- Utilities: 2.3%
- Default: 3.0%

### Step 4: Discount Cash Flows
**Method**: `_discount_cash_flows()`

Discounts projected cash flows to present value:

```
PV(FCF) = FCF / (1 + WACC)^year
```

Returns:
- List of discounted cash flows for each year
- Sum represents PV of all projected FCFs

### Step 5: Calculate Enterprise Value
**Calculation**: `enterprise_value = pv_of_fcfs + pv_terminal_value`

Enterprise Value represents the total value of the business operations.

### Step 6: Calculate Equity Value
**Formula**: `equity_value = enterprise_value + cash - debt`

Adjusts enterprise value to equity value by:
- Adding cash and equivalents (non-operating asset)
- Subtracting total debt (claim on equity holders)

### Step 7: Derive Intrinsic Value per Share
**Formula**: `intrinsic_value_per_share = equity_value / shares_outstanding`

Calculates per-share intrinsic value and compares to market price:

```
Upside/Downside = (Intrinsic Value - Market Price) / Market Price
```

## Investment Recommendations

### Recommendation Logic
**Method**: `_generate_recommendation()`

Based on upside/downside percentage:

| Upside/Downside | Recommendation |
|----------------|----------------|
| ≥ +30% | STRONG BUY |
| ≥ +15% | BUY |
| +10% to -10% | HOLD |
| -10% to -20% | SELL |
| ≤ -20% | STRONG SELL |

### Confidence Assessment
**Method**: `_assess_confidence()`

Confidence level based on:
- Historical data completeness (deduct 5-15 points if missing)
- FCF stability (deduct 20 points if negative in first 5 years)
- Growth rate reasonableness (deduct 10 points if >30%)
- Current FCF health (deduct 15 points if negative)

**Scoring**:
- **HIGH**: Score ≥ 75
- **MEDIUM**: Score 50-74
- **LOW**: Score < 50

## Sensitivity Analysis

**Method**: `_sensitivity_analysis()`

Creates a matrix showing how intrinsic value changes with different assumptions:

**WACC Sensitivity**: ± 2% in 1% increments
**Terminal Growth Sensitivity**: ± 1% in 0.5% increments

Produces a 5x5 matrix of intrinsic values for scenario analysis.

## Error Handling & Validation

### Input Validation
- Revenue must be positive
- Shares outstanding must be positive
- Market price must be positive
- Tax rate should be 0-50%
- Beta should be 0-3 (warnings for outliers)

### Calculation Safeguards
- Terminal growth must be less than WACC
- WACC bounded to 4%-30%
- Growth rates capped at reasonable levels
- Negative FCF handling with warnings
- Zero/negative equity warnings

### Logging
Comprehensive logging at multiple levels:
- INFO: Major calculation steps and results
- WARNING: Unusual values or edge cases
- DEBUG: Detailed component breakdowns
- ERROR: Calculation failures

## Usage Example

```python
from calculator import DCFCalculator, DCFConfig, CompanyFinancials

# Configure DCF parameters
config = DCFConfig(
    projection_years=10,
    risk_free_rate=0.042,
    market_risk_premium=0.08,
    use_declining_growth=True
)

# Create company financials
financials = CompanyFinancials(
    ticker="AAPL",
    company_name="Apple Inc.",
    sector="Technology",
    revenue=394000.0,  # $394B
    ebitda=125000.0,
    operating_income=115000.0,
    interest_expense=2000.0,
    tax_rate=0.15,
    net_income=97000.0,
    operating_cash_flow=110000.0,
    capex=-10000.0,
    free_cash_flow=100000.0,
    total_debt=120000.0,
    cash_and_equivalents=50000.0,
    total_equity=60000.0,
    working_capital=15000.0,
    shares_outstanding=15500.0,
    current_market_price=180.0,
    market_cap=2790000.0,
    beta=1.25,
    revenue_growth_1y=0.08,
    revenue_growth_3y=0.10,
    revenue_growth_5y=0.12
)

# Calculate DCF
calculator = DCFCalculator(config)
valuation = calculator.calculate_dcf(financials)

# Access results
print(f"Intrinsic Value: ${valuation.intrinsic_value_per_share:.2f}")
print(f"Recommendation: {valuation.recommendation}")
print(f"Upside: {valuation.upside_downside_pct:+.1%}")
```

## Key Features

### 1. Declining Growth Schedule
Realistic growth modeling that:
- Starts with historical growth rates
- Gradually declines to terminal growth
- Prevents unrealistic perpetual high growth
- Configurable for different scenarios

### 2. Sector-Specific Assumptions
Different terminal growth rates by sector reflecting:
- Industry maturity
- Competitive dynamics
- Economic characteristics

### 3. Comprehensive Validation
Multiple validation layers:
- Input data validation
- Calculation sanity checks
- Result reasonableness tests
- Edge case handling

### 4. Transparency
Detailed logging and breakdowns:
- WACC component breakdown
- FCF projection details
- Terminal value calculation
- Sensitivity scenarios

### 5. Production-Ready
Enterprise-grade implementation:
- Type hints throughout
- Comprehensive docstrings
- Error handling
- Logging infrastructure
- Configuration management

## Performance Characteristics

- **Time Complexity**: O(n) where n = projection years
- **Memory**: Minimal - stores only projection years and sensitivity matrix
- **Scalability**: Can handle thousands of valuations per minute

## Limitations & Assumptions

1. **Historical Data Dependency**: Requires quality historical financial data
2. **Linear Growth Decline**: Uses linear interpolation (could use exponential)
3. **D&A Estimation**: Approximates D&A as 3% of revenue
4. **NWC Simplification**: Uses 5% of revenue growth
5. **Market Data**: Requires current market price and beta
6. **Terminal Value Sensitivity**: Results highly sensitive to terminal assumptions

## Future Enhancements

Potential improvements:
1. Monte Carlo simulation for probabilistic valuation
2. Multi-scenario analysis (bull/base/bear)
3. Comparable company analysis integration
4. Real options valuation for growth companies
5. Credit risk modeling for cost of debt
6. Currency conversion for international companies
7. Automated data fetching from APIs

## References

- **WACC**: Corporate Finance by Ross, Westerfield, Jaffe
- **Terminal Value**: Valuation by McKinsey & Company
- **DCF Methodology**: Investment Valuation by Aswath Damodaran
- **CAPM**: Financial Markets by Robert Shiller

## Support

For issues or questions about the DCF calculator:
1. Check this documentation
2. Review the code comments and docstrings
3. Examine the test cases in `test_calculator.py`
4. Enable DEBUG logging for detailed execution traces
