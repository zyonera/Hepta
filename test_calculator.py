"""
Test script for DCF Calculator
Demonstrates the calculator with sample data
"""

import sys
sys.path.insert(0, r'c:\Users\borgg\Desktop\Hepta\src')

from calculator import (
    DCFCalculator,
    DCFConfig,
    CompanyFinancials,
    ProjectedYear,
    DCFValuation,
    Recommendation,
    Confidence
)


def test_dcf_calculator():
    """Test DCF calculator with sample company data"""

    # Sample company financials (example: a tech company)
    financials = CompanyFinancials(
        # Company Info
        ticker="TECH",
        company_name="Tech Company Inc.",
        sector="Technology",

        # Income Statement (in millions)
        revenue=10000.0,
        ebitda=3000.0,
        operating_income=2500.0,
        interest_expense=100.0,
        tax_rate=0.21,
        net_income=1800.0,

        # Cash Flow Statement
        operating_cash_flow=2800.0,
        capex=-500.0,
        free_cash_flow=2300.0,

        # Balance Sheet
        total_debt=2000.0,
        cash_and_equivalents=5000.0,
        total_equity=15000.0,
        working_capital=3000.0,

        # Market Data
        shares_outstanding=1000.0,  # millions
        current_market_price=50.0,
        market_cap=50000.0,
        beta=1.2,

        # Growth Metrics
        revenue_growth_1y=0.15,
        revenue_growth_3y=0.20,
        revenue_growth_5y=0.18
    )

    # Create DCF configuration
    config = DCFConfig(
        projection_years=10,
        risk_free_rate=0.042,
        market_risk_premium=0.08,
        use_declining_growth=True
    )

    # Initialize calculator
    calculator = DCFCalculator(config)

    # Calculate DCF
    print("=" * 80)
    print("DCF VALUATION ANALYSIS")
    print("=" * 80)
    print(f"\nCompany: {financials.company_name} ({financials.ticker})")
    print(f"Sector: {financials.sector}")
    print(f"\nCurrent Market Price: ${financials.current_market_price:.2f}")
    print(f"Market Cap: ${financials.market_cap:,.0f}M")

    try:
        valuation = calculator.calculate_dcf(financials)

        print("\n" + "=" * 80)
        print("VALUATION RESULTS")
        print("=" * 80)

        print(f"\nWACC: {valuation.wacc:.2%}")
        print(f"Terminal Growth Rate: {valuation.terminal_growth_rate:.2%}")

        print(f"\n--- Cash Flow Projections (First 5 Years) ---")
        for pf in valuation.projected_fcfs[:5]:
            print(f"Year {pf.year}: Revenue=${pf.revenue:,.0f}M, "
                  f"FCF=${pf.fcf:,.0f}M, Growth={pf.growth_rate:.1%}")

        print(f"\n--- Valuation Summary ---")
        print(f"PV of Projected FCFs: ${valuation.pv_of_fcfs:,.0f}M")
        print(f"Terminal Value: ${valuation.terminal_value:,.0f}M")
        print(f"PV of Terminal Value: ${valuation.pv_terminal_value:,.0f}M")
        print(f"Enterprise Value: ${valuation.enterprise_value:,.0f}M")
        print(f"Equity Value: ${valuation.equity_value:,.0f}M")

        print(f"\n--- Per Share Analysis ---")
        print(f"Intrinsic Value per Share: ${valuation.intrinsic_value_per_share:.2f}")
        print(f"Current Market Price: ${valuation.current_market_price:.2f}")
        print(f"Upside/Downside: {valuation.upside_downside_pct:+.2%}")

        print(f"\n--- Recommendation ---")
        print(f"Rating: {valuation.recommendation.value}")
        print(f"Confidence: {valuation.confidence.value}")

        print(f"\n--- Sensitivity Analysis ---")
        print("Intrinsic Value per Share at different WACC and Terminal Growth rates:")

        # Print sensitivity matrix header
        tg_values = sorted(set(
            float(k.split('_')[1].rstrip('%')) / 100
            for wacc_dict in valuation.sensitivity_matrix.values()
            for k in wacc_dict.keys()
        ))

        print(f"\n{'WACC \\ TG':<12}", end="")
        for tg in tg_values[:5]:  # Show first 5 columns
            print(f"{tg:>10.1%}", end="")
        print()
        print("-" * 70)

        # Print sensitivity matrix rows (first 5 rows)
        wacc_keys = sorted(valuation.sensitivity_matrix.keys())[:5]
        for wacc_key in wacc_keys:
            wacc_val = float(wacc_key.split('_')[1].rstrip('%')) / 100
            print(f"{wacc_val:<12.1%}", end="")
            tg_keys = sorted(valuation.sensitivity_matrix[wacc_key].keys())[:5]
            for tg_key in tg_keys:
                value = valuation.sensitivity_matrix[wacc_key][tg_key]
                print(f"${value:>9.2f}", end="")
            print()

        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE")
        print("=" * 80)

    except Exception as e:
        print(f"\nError during DCF calculation: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_dcf_calculator()
