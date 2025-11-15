# DCF Infrastructure - Quick Reference Guide

## Module Import Guide

```python
# Configuration
from src.config import DCFConfig, load_config, get_sector_growth_rates

# Validation
from src.validator import DataValidator, ValidationResult

# Processing
from src.processor import DataProcessor, CompanyFinancials
```

## Common Workflows

### 1. Complete DCF Data Validation Pipeline

```python
from src.config import load_config
from src.validator import DataValidator
from src.processor import DataProcessor

# Setup
config = load_config()
validator = DataValidator()
processor = DataProcessor()

# Validate all data
validation_result = validator.validate_all(
    overview, income_statement, balance_sheet, cash_flow
)

if not validation_result.is_valid:
    print(f"Validation failed: {validation_result.errors}")
    exit(1)

print(f"Data quality score: {validation_result.quality_score}/100")

# Process financial data
financials = processor.process_all_data(
    overview, income_statement, balance_sheet, cash_flow
)

# Check if ready for DCF
if financials.has_sufficient_data(min_years=3):
    sector_growth = config.get_terminal_growth_rate(financials.sector)
    print(f"Ready for DCF with {sector_growth:.2%} terminal growth")
else:
    print("Insufficient data for DCF analysis")
```

### 2. Quick Data Quality Check

```python
from src.validator import DataValidator

validator = DataValidator()

# Quick validation
quality_score = validator.calculate_data_quality(
    overview=overview_data,
    income_statement=income_data,
    cash_flow=cf_data
)

print(f"Data quality: {quality_score}/100")

# Interpretation:
# 80-100: Excellent
# 60-79:  Good
# 40-59:  Fair
# 0-39:   Poor
```

### 3. Extract Key Metrics

```python
from src.processor import DataProcessor

processor = DataProcessor()
financials = processor.process_all_data(
    overview, income_statement, balance_sheet, cash_flow
)

# Key metrics
print(f"Company: {financials.name} ({financials.symbol})")
print(f"Sector: {financials.sector}")
print(f"Market Cap: ${financials.market_cap:,.0f}")
print(f"\nHistorical Metrics:")
print(f"Revenue Growth: {financials.avg_revenue_growth:.2%}")
print(f"EBITDA Margin: {financials.avg_ebitda_margin:.2%}")
print(f"OCF Margin: {financials.avg_ocf_margin:.2%}")
print(f"\nMost Recent:")
print(f"Revenue: ${financials.get_most_recent_revenue():,.0f}")
print(f"EBITDA: ${financials.get_most_recent_ebitda():,.0f}")
print(f"Free Cash Flow: ${financials.get_most_recent_fcf():,.0f}")
```

### 4. Custom Configuration

```python
from src.config import DCFConfig

# Conservative configuration
config = DCFConfig(
    wacc=0.12,                    # 12% WACC
    terminal_growth_rate=0.020,   # 2% terminal growth
    tax_rate=0.25,                # 25% tax rate
    projection_years=10,           # 10-year projection
    conservative_mode=True,
    margin_of_safety=0.30         # 30% margin of safety
)

config.apply_conservative_adjustments()
```

### 5. Sector-Specific Analysis

```python
from src.config import get_sector_growth_rates

# Get all sector growth rates
sector_rates = get_sector_growth_rates()

# View high-growth sectors
tech_sectors = {k: v for k, v in sector_rates.items()
                if v >= 0.035}
print("High-growth sectors:")
for sector, rate in sorted(tech_sectors.items(),
                           key=lambda x: x[1], reverse=True):
    print(f"  {sector}: {rate:.2%}")

# Output:
# Artificial Intelligence: 4.50%
# Software: 4.00%
# Cloud Computing: 4.00%
# Cybersecurity: 4.00%
# E-commerce: 3.80%
# ...
```

## Key Classes and Methods

### DCFConfig

```python
config = DCFConfig()

# Methods
config.get_terminal_growth_rate(sector="Technology")  # Returns 0.035
config.apply_conservative_adjustments()               # Modify for safety
```

### DataValidator

```python
validator = DataValidator()

# Methods
validator.validate_api_response(data, "API Name")
validator.validate_overview(overview_data)
validator.calculate_data_quality(overview, income, balance, cashflow)
validator.check_dcf_prerequisites(overview, income, cashflow, min_years=3)
validator.validate_all(overview, income, balance, cashflow)
```

### ValidationResult

```python
result = validator.validate_overview(overview_data)

# Properties
result.is_valid          # bool
result.errors            # List[str]
result.warnings          # List[str]
result.quality_score     # float (0-100)
result.details           # Dict[str, Any]

# Methods
result.add_error("Error message")
result.add_warning("Warning message")
```

### DataProcessor

```python
processor = DataProcessor()

# Main method
financials = processor.process_all_data(
    overview, income_statement, balance_sheet, cash_flow, max_years=5
)

# Access errors/warnings
processor.processing_errors    # List[str]
processor.processing_warnings  # List[str]
```

### CompanyFinancials

```python
# Properties
financials.symbol                  # str
financials.name                    # str
financials.sector                  # str
financials.market_cap              # float
financials.shares_outstanding      # float
financials.revenue_history         # List[float]
financials.ebitda_history          # List[float]
financials.ocf_history            # List[float]
financials.capex_history          # List[float]
financials.avg_revenue_growth     # float
financials.avg_ebitda_margin      # float
financials.beta                    # Optional[float]

# Methods
financials.get_most_recent_revenue()      # Optional[float]
financials.get_most_recent_ebitda()       # Optional[float]
financials.get_most_recent_fcf()          # Optional[float]
financials.has_sufficient_data(min_years) # bool
```

## Error Handling Patterns

### Pattern 1: Graceful Degradation

```python
processor = DataProcessor()

try:
    financials = processor.process_all_data(
        overview, income, balance, cashflow
    )

    # Check for processing issues
    if processor.processing_errors:
        print("Errors occurred:")
        for error in processor.processing_errors:
            print(f"  - {error}")

    if processor.processing_warnings:
        print("Warnings:")
        for warning in processor.processing_warnings:
            print(f"  - {warning}")

except ValueError as e:
    print(f"Critical error: {e}")
```

### Pattern 2: Validation Before Processing

```python
validator = DataValidator()

# Validate first
result = validator.check_dcf_prerequisites(
    overview, income_statement, cash_flow
)

if not result.is_valid:
    print("Cannot proceed with DCF:")
    for error in result.errors:
        print(f"  - {error}")
    exit(1)

if result.quality_score < 50:
    print(f"Warning: Low quality score ({result.quality_score})")
    proceed = input("Continue anyway? (y/n): ")
    if proceed.lower() != 'y':
        exit(0)

# Process with confidence
processor = DataProcessor()
financials = processor.process_all_data(...)
```

## Testing Your Integration

```python
# Run the provided test suite
python test_core_infrastructure.py

# Should output:
# ALL TESTS PASSED!
# Core infrastructure is working correctly.
# Ready for DCF calculation implementation.
```

## Environment Variable Configuration

Create a `.env` file:

```bash
DCF_WACC=0.10
DCF_TERMINAL_GROWTH=0.025
DCF_TAX_RATE=0.21
DCF_PROJECTION_YEARS=5
DCF_CONSERVATIVE_MODE=False
```

Then load:

```python
from src.config import load_config

config = load_config()  # Automatically reads from environment
```

## File Locations

```
C:\Users\borgg\Desktop\Hepta\
├── src\config.py              # Configuration module
├── src\validator.py           # Validation module
├── src\processor.py           # Processing module
└── src\exporters\__init__.py  # Exporters package
```

## Common Pitfalls

1. **Missing Required Fields**: Always validate before processing
2. **Negative CapEx**: Processor automatically converts to positive
3. **Missing EBITDA**: Processor calculates from operating income + D&A
4. **Quality Score**: < 50 indicates serious data issues
5. **Sector Names**: Use exact names from `get_sector_growth_rates()`

## Performance Tips

1. **Reuse Instances**: Create validator/processor once, use multiple times
2. **Batch Validation**: Use `validate_all()` instead of individual checks
3. **Quality Threshold**: Set minimum quality score (e.g., 60) before processing
4. **Max Years**: Limit historical data to what's needed (default: 5 years)

## Next Implementation Steps

1. Implement DCF calculator using `CompanyFinancials` data
2. Add scenario analysis (best/base/worst case)
3. Create exporters for Google Sheets/Excel
4. Build CLI interface
5. Add API integration layer

---

**Quick Test Command**:
```bash
cd C:\Users\borgg\Desktop\Hepta
python test_core_infrastructure.py
```

**Status**: Infrastructure complete and tested ✓
