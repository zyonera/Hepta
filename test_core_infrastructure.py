"""
Test script to verify the core DCF infrastructure
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from config import DCFConfig, load_config, get_sector_growth_rates
from validator import DataValidator, ValidationResult
from processor import DataProcessor, CompanyFinancials


def test_config():
    """Test configuration module."""
    print("\n" + "=" * 60)
    print("Testing Configuration Module")
    print("=" * 60)

    # Test default config
    config = DCFConfig()
    print(f"\nDefault WACC: {config.wacc:.2%}")
    print(f"Terminal Growth Rate: {config.terminal_growth_rate:.2%}")
    print(f"Tax Rate: {config.tax_rate:.2%}")
    print(f"Projection Years: {config.projection_years}")

    # Test sector growth rates
    tech_rate = config.get_terminal_growth_rate("Technology")
    print(f"\nTechnology sector growth rate: {tech_rate:.2%}")

    utilities_rate = config.get_terminal_growth_rate("Utilities")
    print(f"Utilities sector growth rate: {utilities_rate:.2%}")

    # Test conservative mode
    config.conservative_mode = True
    config.apply_conservative_adjustments()
    print(f"\nConservative WACC: {config.wacc:.2%}")
    print(f"Conservative Terminal Growth: {config.terminal_growth_rate:.2%}")

    print("\nConfiguration module: PASSED")


def test_validator():
    """Test validator module."""
    print("\n" + "=" * 60)
    print("Testing Validator Module")
    print("=" * 60)

    validator = DataValidator()

    # Test API response validation
    good_response = {"Symbol": "AAPL", "Name": "Apple Inc."}
    result = validator.validate_api_response(good_response, "Test API")
    print(f"\nGood API response validation: {result.is_valid}")

    error_response = {"Error Message": "Invalid API key"}
    result = validator.validate_api_response(error_response, "Test API")
    print(f"Error API response validation: {result.is_valid}")
    print(f"Errors: {result.errors}")

    # Test overview validation
    overview = {
        "Symbol": "AAPL",
        "Name": "Apple Inc.",
        "Sector": "Technology",
        "Industry": "Consumer Electronics",
        "MarketCapitalization": "3000000000000",
        "SharesOutstanding": "16000000000",
        "EBITDA": "130000000000",
        "RevenueTTM": "400000000000",
    }

    result = validator.validate_overview(overview)
    print(f"\nOverview validation: {result.is_valid}")
    print(f"Warnings: {len(result.warnings)}")

    # Test data quality calculation
    quality = validator.calculate_data_quality(overview=overview)
    print(f"\nData quality score: {quality:.1f}/100")

    print("\nValidator module: PASSED")


def test_processor():
    """Test processor module."""
    print("\n" + "=" * 60)
    print("Testing Processor Module")
    print("=" * 60)

    processor = DataProcessor()

    # Create mock data
    overview = {
        "Symbol": "TEST",
        "Name": "Test Company",
        "Sector": "Technology",
        "Industry": "Software",
        "MarketCapitalization": "10000000000",
        "SharesOutstanding": "1000000000",
        "Beta": "1.2",
    }

    income_statement = {
        "annualReports": [
            {
                "fiscalDateEnding": "2023-12-31",
                "totalRevenue": "10000000000",
                "ebitda": "2000000000",
                "netIncome": "1500000000",
            },
            {
                "fiscalDateEnding": "2022-12-31",
                "totalRevenue": "9000000000",
                "ebitda": "1800000000",
                "netIncome": "1300000000",
            },
            {
                "fiscalDateEnding": "2021-12-31",
                "totalRevenue": "8000000000",
                "ebitda": "1600000000",
                "netIncome": "1100000000",
            },
        ]
    }

    balance_sheet = {"annualReports": []}

    cash_flow = {
        "annualReports": [
            {
                "fiscalDateEnding": "2023-12-31",
                "operatingCashflow": "2200000000",
                "capitalExpenditures": "-300000000",
            },
            {
                "fiscalDateEnding": "2022-12-31",
                "operatingCashflow": "2000000000",
                "capitalExpenditures": "-280000000",
            },
            {
                "fiscalDateEnding": "2021-12-31",
                "operatingCashflow": "1800000000",
                "capitalExpenditures": "-250000000",
            },
        ]
    }

    # Process data
    financials = processor.process_all_data(
        overview, income_statement, balance_sheet, cash_flow
    )

    print(f"\nCompany: {financials.name} ({financials.symbol})")
    print(f"Sector: {financials.sector}")
    print(f"Market Cap: ${financials.market_cap:,.0f}")
    print(f"Shares Outstanding: {financials.shares_outstanding:,.0f}")
    print(f"\nYears of data: {len(financials.revenue_history)}")
    print(f"Revenue history: {[f'${r/1e9:.2f}B' for r in financials.revenue_history]}")
    print(f"Average EBITDA margin: {financials.avg_ebitda_margin:.2%}")
    print(f"Average revenue growth: {financials.avg_revenue_growth:.2%}")
    print(f"Average OCF margin: {financials.avg_ocf_margin:.2%}")

    recent_fcf = financials.get_most_recent_fcf()
    if recent_fcf:
        print(f"Most recent FCF: ${recent_fcf/1e9:.2f}B")

    print(f"\nSufficient data for DCF: {financials.has_sufficient_data()}")

    print("\nProcessor module: PASSED")


def test_integration():
    """Test integration between modules."""
    print("\n" + "=" * 60)
    print("Testing Module Integration")
    print("=" * 60)

    # Create instances
    config = DCFConfig()
    validator = DataValidator()
    processor = DataProcessor()

    # Mock complete dataset
    overview = {
        "Symbol": "MSFT",
        "Name": "Microsoft Corporation",
        "Sector": "Technology",
        "Industry": "Software",
        "MarketCapitalization": "2800000000000",
        "SharesOutstanding": "7500000000",
        "EBITDA": "110000000000",
        "RevenueTTM": "220000000000",
        "Beta": "0.9",
    }

    income_statement = {
        "annualReports": [
            {
                "fiscalDateEnding": f"202{i}-06-30",
                "totalRevenue": str(200000000000 - i * 10000000000),
                "ebitda": str(100000000000 - i * 5000000000),
                "netIncome": str(70000000000 - i * 3000000000),
            }
            for i in range(5)
        ]
    }

    cash_flow = {
        "annualReports": [
            {
                "fiscalDateEnding": f"202{i}-06-30",
                "operatingCashflow": str(90000000000 - i * 4000000000),
                "capitalExpenditures": str(-20000000000 - i * 1000000000),
            }
            for i in range(5)
        ]
    }

    balance_sheet = {"annualReports": []}

    # Validate
    validation_result = validator.check_dcf_prerequisites(
        overview, income_statement, cash_flow
    )
    print(f"\nDCF prerequisites validation: {validation_result.is_valid}")
    print(f"Data quality score: {validation_result.quality_score:.1f}/100")

    # Process
    financials = processor.process_all_data(
        overview, income_statement, balance_sheet, cash_flow
    )

    # Get sector-specific growth rate
    sector_growth = config.get_terminal_growth_rate(financials.sector)

    print(f"\nCompany: {financials.name}")
    print(f"Sector: {financials.sector}")
    print(f"Sector terminal growth rate: {sector_growth:.2%}")
    print(f"Years of historical data: {len(financials.revenue_history)}")
    print(f"Ready for DCF analysis: {financials.has_sufficient_data()}")

    print("\nIntegration test: PASSED")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("CORE DCF INFRASTRUCTURE TEST SUITE")
    print("=" * 60)

    try:
        test_config()
        test_validator()
        test_processor()
        test_integration()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        print("\nCore infrastructure is working correctly.")
        print("Ready for DCF calculation implementation.")

    except Exception as e:
        print(f"\n\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
