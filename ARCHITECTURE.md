# DCF Analysis Tool - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     DCF Analysis Tool                            │
│                   Core Infrastructure v0.1.0                     │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    Configuration Layer                           │
├─────────────────────────────────────────────────────────────────┤
│  src/config.py (262 lines)                                      │
│                                                                  │
│  • DCFConfig dataclass                                          │
│    - WACC, terminal growth, tax rate, projection years          │
│    - Risk-free rate, market risk premium                        │
│    - Conservative mode, margin of safety                        │
│                                                                  │
│  • Sector-specific terminal growth rates (40+ sectors)          │
│    - Technology: 3.5-4.5%                                       │
│    - Healthcare: 2.8-3.5%                                       │
│    - Financial: 2.3-3.5%                                        │
│    - Utilities: 2.0-2.2%                                        │
│    - And more...                                                │
│                                                                  │
│  • Environment variable loading                                 │
│  • Parameter validation                                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Validation Layer                              │
├─────────────────────────────────────────────────────────────────┤
│  src/validator.py (565 lines)                                   │
│                                                                  │
│  • ValidationResult dataclass                                   │
│    - is_valid, errors, warnings                                 │
│    - quality_score (0-100)                                      │
│    - details dictionary                                         │
│                                                                  │
│  • DataValidator class                                          │
│    ┌──────────────────────────────────────────┐               │
│    │ validate_api_response()                   │               │
│    │  - Check API errors                       │               │
│    │  - Detect rate limits                     │               │
│    │  - Verify data presence                   │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ validate_overview()                       │               │
│    │  - Required: Symbol, Name, Sector         │               │
│    │  - Important: EBITDA, Revenue, Beta       │               │
│    │  - Numeric validation                     │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ calculate_data_quality()                  │               │
│    │  - Overview: 25 pts                       │               │
│    │  - Income Statement: 25 pts               │               │
│    │  - Balance Sheet: 20 pts                  │               │
│    │  - Cash Flow: 30 pts                      │               │
│    │  Total: 0-100 scale                       │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ check_dcf_prerequisites()                 │               │
│    │  - Minimum years check                    │               │
│    │  - Revenue completeness                   │               │
│    │  - Cash flow availability                 │               │
│    │  - CapEx data validation                  │               │
│    └──────────────────────────────────────────┘               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Processing Layer                              │
├─────────────────────────────────────────────────────────────────┤
│  src/processor.py (605 lines)                                   │
│                                                                  │
│  • CompanyFinancials dataclass                                  │
│    - Company info (symbol, name, sector, industry)              │
│    - Market data (market cap, shares, beta, price)              │
│    - Historical data (5 years max):                             │
│      * Revenue history                                          │
│      * EBITDA history                                           │
│      * Operating cash flow                                      │
│      * Capital expenditures                                     │
│      * Net income                                               │
│    - Derived metrics:                                           │
│      * Average EBITDA margin                                    │
│      * Average revenue growth                                   │
│      * Average OCF margin                                       │
│    - Helper methods:                                            │
│      * get_most_recent_revenue()                                │
│      * get_most_recent_ebitda()                                 │
│      * get_most_recent_fcf()                                    │
│      * has_sufficient_data()                                    │
│                                                                  │
│  • DataProcessor class                                          │
│    ┌──────────────────────────────────────────┐               │
│    │ process_all_data()                        │               │
│    │  Main pipeline:                           │               │
│    │  1. Extract company info                  │               │
│    │  2. Extract market data                   │               │
│    │  3. Extract historical financials         │               │
│    │  4. Calculate derived metrics             │               │
│    │  5. Create CompanyFinancials object       │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ _extract_revenue_history()                │               │
│    │  - 5 years of annual revenue              │               │
│    │  - Fiscal year tracking                   │               │
│    │  - Missing data warnings                  │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ _extract_ebitda_history()                 │               │
│    │  - Direct EBITDA extraction               │               │
│    │  - Fallback: OpIncome + D&A               │               │
│    │  - Proxy: Operating Income                │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ _extract_ocf_history()                    │               │
│    │  - Operating cash flow                    │               │
│    │  - Handles missing data                   │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ _extract_capex_history()                  │               │
│    │  - Capital expenditures                   │               │
│    │  - Auto-convert to positive               │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ _calculate_avg_ebitda_margin()            │               │
│    │  - Revenue vs EBITDA                      │               │
│    │  - Average over available years           │               │
│    │  - Sanity checks                          │               │
│    └──────────────────────────────────────────┘               │
│    ┌──────────────────────────────────────────┐               │
│    │ _calculate_avg_growth_rate()              │               │
│    │  - YoY growth calculation                 │               │
│    │  - Handles reverse chronology             │               │
│    │  - Unusual value warnings                 │               │
│    └──────────────────────────────────────────┘               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Export Layer (Future)                         │
├─────────────────────────────────────────────────────────────────┤
│  src/exporters/ (ready for implementation)                      │
│                                                                  │
│  • GoogleSheetsExporter (planned)                               │
│  • ExcelExporter (planned)                                      │
│  • HTMLReportGenerator (planned)                                │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

```
┌─────────────┐
│   API Data  │
│  (Overview, │
│   Income,   │
│   Balance,  │
│  CashFlow)  │
└──────┬──────┘
       │
       ↓
┌─────────────────────────────┐
│  1. API Response Validation │
│     (validate_api_response) │
└──────┬──────────────────────┘
       │
       ↓
┌─────────────────────────────┐
│  2. Overview Validation     │
│     (validate_overview)     │
└──────┬──────────────────────┘
       │
       ↓
┌─────────────────────────────┐
│  3. DCF Prerequisites Check │
│     (check_dcf_prereqs)     │
└──────┬──────────────────────┘
       │
       ↓
┌─────────────────────────────┐
│  4. Data Quality Scoring    │
│     (calculate_quality)     │
│     Score: 0-100            │
└──────┬──────────────────────┘
       │
       ↓ [if valid]
┌─────────────────────────────┐
│  5. Data Processing         │
│     (process_all_data)      │
└──────┬──────────────────────┘
       │
       ├─→ Extract Revenue History (5 years)
       ├─→ Extract EBITDA History
       ├─→ Extract OCF History
       ├─→ Extract CapEx History
       ├─→ Calculate Avg Margins
       ├─→ Calculate Growth Rates
       │
       ↓
┌─────────────────────────────┐
│  6. CompanyFinancials       │
│     Object Created          │
│     ✓ Ready for DCF         │
└──────┬──────────────────────┘
       │
       ↓
┌─────────────────────────────┐
│  7. DCF Calculation         │
│     (Future Module)         │
│     - Use Config params     │
│     - Use Financials data   │
└─────────────────────────────┘
```

## Module Dependencies

```
src/config.py
  ↓
  • No dependencies
  • Uses: os, dataclasses, typing
  • Provides: DCFConfig, load_config()

src/validator.py
  ↓
  • No internal dependencies
  • Uses: typing, dataclasses, datetime
  • Provides: DataValidator, ValidationResult

src/processor.py
  ↓
  • No internal dependencies
  • Uses: typing, dataclasses, datetime, logging
  • Provides: DataProcessor, CompanyFinancials

Integration (in main application):
  ├─→ config (load settings)
  ├─→ validator (check data)
  └─→ processor (extract metrics)
```

## Class Hierarchy

```
Configuration Classes:
  └─ DCFConfig (dataclass)
      • 11 configuration parameters
      • Sector growth rates dictionary
      • Validation methods
      • Conservative adjustments

Validation Classes:
  ├─ ValidationResult (dataclass)
  │   • is_valid: bool
  │   • errors: List[str]
  │   • warnings: List[str]
  │   • quality_score: float
  │   • details: Dict[str, Any]
  │
  └─ DataValidator (class)
      • 7 validation methods
      • Error/warning tracking
      • Quality scoring algorithms

Processing Classes:
  ├─ CompanyFinancials (dataclass)
  │   • 18 attributes
  │   • 4 helper methods
  │   • Metadata tracking
  │
  └─ DataProcessor (class)
      • 10 processing methods
      • Error/warning tracking
      • Safe conversion utilities
```

## Error Handling Strategy

```
┌────────────────────────────────────────┐
│         Error Handling Levels          │
├────────────────────────────────────────┤
│                                        │
│  Level 1: API Response Validation     │
│  ────────────────────────────────────  │
│  • Check for Error Message            │
│  • Check for rate limits (Note)       │
│  • Verify data presence               │
│  → Early exit if invalid              │
│                                        │
│  Level 2: Data Validation             │
│  ────────────────────────────────────  │
│  • Required field checks              │
│  • Numeric format validation          │
│  • Range checks                       │
│  → Collect errors/warnings            │
│                                        │
│  Level 3: Processing Validation       │
│  ────────────────────────────────────  │
│  • Safe float conversion              │
│  • Missing data handling              │
│  • Calculated value sanity checks     │
│  → Graceful degradation               │
│                                        │
│  Level 4: Quality Scoring             │
│  ────────────────────────────────────  │
│  • 0-100 quality score                │
│  • Warnings at < 70                   │
│  • Errors at < 50                     │
│  → User decision point                │
│                                        │
└────────────────────────────────────────┘
```

## Code Statistics

```
┌───────────────────────────────────────────────┐
│           Code Metrics                        │
├───────────────────────────────────────────────┤
│ src/config.py              262 lines          │
│ src/validator.py           565 lines          │
│ src/processor.py           605 lines          │
│ src/exporters/__init__.py   20 lines          │
│ test_core_infrastructure   267 lines          │
├───────────────────────────────────────────────┤
│ Total Core Code:         1,719 lines          │
│                                               │
│ Documentation:                                │
│ - INFRASTRUCTURE_SUMMARY.md  (~400 lines)     │
│ - QUICK_REFERENCE.md         (~350 lines)     │
│ - ARCHITECTURE.md            (this file)      │
└───────────────────────────────────────────────┘
```

## Design Principles

1. **Separation of Concerns**
   - Configuration: Pure data and settings
   - Validation: No processing, only checks
   - Processing: No validation, assumes valid input

2. **Type Safety**
   - Complete type hints throughout
   - Dataclasses for structured data
   - Optional types for nullable fields

3. **Error Handling**
   - Never silent failures
   - Collect all errors/warnings
   - Provide actionable messages

4. **Extensibility**
   - Easy to add new sectors
   - Easy to add new metrics
   - Easy to add new validators

5. **Testability**
   - Pure functions where possible
   - Mock-friendly design
   - Comprehensive test suite

## Integration Points

```
┌──────────────────────────────────────────────┐
│         External Integration Points          │
├──────────────────────────────────────────────┤
│                                              │
│  Input: API Data                             │
│  ──────────────                              │
│  • Alpha Vantage                             │
│  • Financial Modeling Prep                   │
│  • Yahoo Finance                             │
│  • Custom data sources                       │
│                                              │
│  Configuration: Environment                  │
│  ───────────────────────────                 │
│  • .env file                                 │
│  • Environment variables                     │
│  • Command-line args (future)                │
│                                              │
│  Output: Next Modules                        │
│  ─────────────────────                       │
│  • DCF Calculator (use CompanyFinancials)    │
│  • Scenario Analysis (use Config)            │
│  • Report Generators (use all)               │
│                                              │
└──────────────────────────────────────────────┘
```

## Future Expansion Areas

1. **DCF Calculator Module**
   - Use CompanyFinancials data
   - Apply DCFConfig parameters
   - Project future cash flows
   - Calculate terminal value
   - Compute intrinsic value

2. **Analysis Module**
   - Scenario analysis (best/base/worst)
   - Sensitivity analysis
   - Monte Carlo simulation
   - Comparable company analysis

3. **Export Module**
   - Google Sheets integration
   - Excel with formulas
   - HTML professional reports
   - PDF generation

4. **API Integration**
   - Alpha Vantage connector
   - Rate limiting handling
   - Caching layer
   - Batch processing

5. **CLI Interface**
   - Command-line arguments
   - Interactive mode
   - Batch processing
   - Progress indicators

## Quality Assurance

```
✓ Type Hints: 100% coverage
✓ Docstrings: All public methods documented
✓ Error Handling: Comprehensive try-catch blocks
✓ Input Validation: All inputs validated
✓ Unit Tests: Core functionality tested
✓ Integration Tests: Module interop tested
✓ Code Style: Consistent formatting
✓ Logging: Strategic logging points
```

---

**Architecture Version**: 1.0
**Last Updated**: 2025-11-15
**Status**: Core infrastructure complete ✓
**Ready For**: DCF calculator implementation
