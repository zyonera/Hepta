"""
Main DCF Analyzer Application
"""
import asyncio
import os
import sys
from typing import Optional
from dotenv import load_dotenv

from .config import DCFConfig, load_config
from .collector import FinancialDataCollector
from .analysis.financial_analyzer import FinancialAnalyzer
from .analysis.dcf_calculator import DCFCalculator
from .exporters.excel_exporter import ExcelExporter


class DCFAnalyzer:
    """Main DCF Analyzer orchestrates the complete stock valuation workflow."""
    
    def __init__(self, config: DCFConfig):
        self.config = config
        self.collector = FinancialDataCollector(config)
        self.analyzer = FinancialAnalyzer()
        self.calculator = DCFCalculator(config)
    
    async def analyze_stock(self, ticker: str) -> tuple:
        """Perform complete DCF analysis for a stock."""
        print(f"\n{'='*70}")
        print(f"  Starting DCF Analysis for {ticker.upper()}")
        print(f"{'='*70}\n")
        
        print("Step 1/4: Fetching financial data...")
        raw_data = await self.collector.fetch_all_data(ticker)
        
        if any(raw_data['errors'].values()):
            print("\nWarnings during data fetch:")
            for endpoint, error in raw_data['errors'].items():
                if error:
                    print(f"  - {endpoint}: {error}")
        
        print("\nStep 2/4: Analyzing financial statements...")
        financials = self.analyzer.analyze(raw_data)
        
        print("\nStep 3/4: Calculating DCF valuation...")
        valuation = self.calculator.calculate(financials)
        
        print("\nStep 4/4: Analysis complete!\n")
        self._print_results(financials, valuation)
        
        return financials, valuation
    
    def _print_results(self, fin: dict, val: dict):
        """Print formatted results to console."""
        print(f"\n{'='*70}")
        print(f"  DCF VALUATION REPORT")
        print(f"{'='*70}\n")
        
        print(f"Company:     {fin.get('company_name', 'N/A')}")
        print(f"Ticker:      {fin.get('ticker', 'N/A')}")
        print(f"Sector:      {fin.get('sector', 'N/A')}")
        
        print(f"\n{'-'*70}")
        print("CURRENT METRICS")
        print(f"{'-'*70}")
        cp = fin.get('current_price', 0)
        mc = fin.get('market_cap', 0)
        print(f"Current Price:        ${cp:,.2f}")
        print(f"Market Cap:           ${mc:,.0f}")
        print(f"P/E Ratio:            {fin.get('pe_ratio', 0):.2f}")
        print(f"Beta:                 {fin.get('beta', 0):.2f}")
        
        print(f"\n{'-'*70}")
        print("FINANCIAL SNAPSHOT")
        print(f"{'-'*70}")
        print(f"Total Debt:           ${fin.get('total_debt', 0):,.0f}")
        print(f"Cash:                 ${fin.get('cash', 0):,.0f}")
        print(f"Revenue Growth:       {fin.get('revenue_growth_rate', 0)*100:.2f}%")
        print(f"Operating Margin:     {fin.get('operating_margin', 0)*100:.2f}%")
        
        print(f"\n{'-'*70}")
        print("DCF ASSUMPTIONS")
        print(f"{'-'*70}")
        print(f"WACC:                 {val.get('wacc', 0)*100:.2f}%")
        print(f"Terminal Growth:      {val.get('terminal_growth_rate', 0)*100:.2f}%")
        print(f"Tax Rate:             {val.get('tax_rate', 0)*100:.2f}%")
        print(f"Projection Years:     {val.get('projection_years', 5)}")
        
        projections = val.get('projections', [])
        if projections:
            print(f"\n{'-'*70}")
            print("PROJECTED FREE CASH FLOWS")
            print(f"{'-'*70}")
            print(f"{'Year':<8} {'Revenue':>15} {'FCF':>15} {'PV of FCF':>15}")
            for proj in projections:
                yr = proj['year']
                rev = proj['revenue']
                fcf = proj['fcf']
                pv = proj['pv_fcf']
                print(f"{yr:<8} ${rev:>14,.0f} ${fcf:>14,.0f} ${pv:>14,.0f}")
        
        print(f"\n{'='*70}")
        print("VALUATION SUMMARY")
        print(f"{'='*70}")
        print(f"Enterprise Value:             ${val.get('enterprise_value', 0):,.0f}")
        print(f"Equity Value:                 ${val.get('equity_value', 0):,.0f}")
        print(f"\n{'-'*70}")
        
        intrinsic = val.get('intrinsic_value_per_share', 0)
        target = val.get('target_price', 0)
        current = val.get('current_price', 0)
        upside = val.get('upside_pct', 0)
        
        print(f"Intrinsic Value per Share:    ${intrinsic:,.2f}")
        print(f"Target Price (w/ Margin):     ${target:,.2f}")
        print(f"Current Price:                ${current:,.2f}")
        print(f"\nUpside/Downside:              {upside:+.2f}%")
        
        print(f"\n{'='*70}")
        if upside > 20:
            rec = "STRONG BUY"
        elif upside > 10:
            rec = "BUY"
        elif upside > -10:
            rec = "HOLD"
        else:
            rec = "SELL"
        print(f"  RECOMMENDATION: {rec}")
        print(f"{'='*70}\n")


async def main():
    """Main CLI entry point."""
    load_dotenv()
    
    print("\n" + "="*70)
    print("  HEPTA - Advanced DCF Stock Valuation Analyzer")
    print("="*70 + "\n")
    
    api_key = os.getenv('ALPHA_VANTAGE_KEY')
    if not api_key:
        print("Error: ALPHA_VANTAGE_KEY not found.")
        return
    
    try:
        config = load_config()
        config.alpha_vantage_key = api_key
    except Exception as e:
        print(f"Error loading config: {e}")
        return
    
    if len(sys.argv) > 1:
        ticker = sys.argv[1]
    else:
        ticker = input("Enter stock ticker: ").strip().upper()
    
    if not ticker:
        print("Error: No ticker provided.")
        return
    
    analyzer = DCFAnalyzer(config)
    
    try:
        financials, valuation = await analyzer.analyze_stock(ticker)
        
        print("\nWould you like to export the results?")
        print("1. Excel file (.xlsx)")
        print("2. No export")
        
        choice = input("\nChoose (1-2): ").strip()
        
        if choice == '1':
            try:
                from .exporters.excel_exporter import ExcelExporter
                exporter = ExcelExporter()
                filename = exporter.export(financials, valuation)
                print(f"\nExcel file created: {filename}")
            except Exception as e:
                print(f"Error exporting: {e}")
        
        print("\nAnalysis complete!\n")
        
    except KeyboardInterrupt:
        print("\n\nAnalysis cancelled.")
    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    asyncio.run(main())
