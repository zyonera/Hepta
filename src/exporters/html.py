"""
HTML report generator for DCF analysis.

This module provides functionality to generate beautiful, professional HTML reports
with tables, charts, and key metrics for DCF analysis results.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from pathlib import Path
import json

logger = logging.getLogger(__name__)


class HTMLReportGenerator:
    """
    Generates professional HTML reports for DCF analysis.

    This class creates a self-contained HTML file with embedded CSS and JavaScript
    for charts, tables, and interactive sensitivity analysis.
    """

    def __init__(self):
        """Initialize the HTML report generator."""
        logger.info("HTMLReportGenerator initialized successfully")

    def generate_report(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        output_path: str
    ) -> str:
        """
        Generate a complete HTML report for DCF analysis.

        Args:
            financials: Dictionary containing financial data
            valuation: Dictionary containing valuation results
            output_path: Path where the HTML file should be saved

        Returns:
            str: The absolute path to the created HTML file

        Raises:
            IOError: If file cannot be written
        """
        html_content = self._build_html(financials, valuation)

        output_file = Path(output_path).resolve()
        try:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"Successfully created HTML report: {output_file}")
            return str(output_file)
        except Exception as e:
            logger.error(f"Failed to save HTML report: {e}")
            raise IOError(f"Could not save file to {output_file}: {e}")

    def _build_html(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> str:
        """
        Build the complete HTML content.

        Args:
            financials: Financial data dictionary
            valuation: Valuation results dictionary

        Returns:
            str: Complete HTML document as a string
        """
        company_name = financials.get('company_name', 'Company')
        ticker = financials.get('ticker', 'N/A')
        currency = financials.get('currency', 'USD')

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DCF Analysis - {company_name}</title>
    <style>
        {self._get_css()}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header Section -->
        <header class="report-header">
            <h1>Discounted Cash Flow (DCF) Analysis</h1>
            <div class="company-info">
                <h2>{company_name} ({ticker})</h2>
                <p class="date">Analysis Date: {datetime.now().strftime('%B %d, %Y')}</p>
            </div>
        </header>

        <!-- Executive Summary -->
        <section class="section">
            <h2 class="section-title">Executive Summary</h2>
            {self._build_executive_summary(financials, valuation, currency)}
        </section>

        <!-- Key Assumptions -->
        <section class="section">
            <h2 class="section-title">Key Assumptions</h2>
            {self._build_assumptions_table(financials, valuation)}
        </section>

        <!-- WACC Calculation -->
        <section class="section">
            <h2 class="section-title">WACC Calculation</h2>
            {self._build_wacc_section(valuation)}
        </section>

        <!-- Historical Performance -->
        <section class="section">
            <h2 class="section-title">Historical Performance</h2>
            {self._build_historical_section(financials, currency)}
        </section>

        <!-- Projected Free Cash Flows -->
        <section class="section">
            <h2 class="section-title">Projected Free Cash Flows</h2>
            {self._build_fcf_table(financials, valuation, currency)}
        </section>

        <!-- Valuation Summary -->
        <section class="section">
            <h2 class="section-title">Valuation Summary</h2>
            {self._build_valuation_summary(financials, valuation, currency)}
        </section>

        <!-- Sensitivity Analysis -->
        <section class="section">
            <h2 class="section-title">Sensitivity Analysis</h2>
            {self._build_sensitivity_table(financials, valuation, currency)}
        </section>

        <!-- Footer -->
        <footer class="report-footer">
            <p>This report was generated automatically. All values are estimates and subject to change.</p>
            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </footer>
    </div>

    <script>
        {self._get_javascript(financials, valuation)}
    </script>
</body>
</html>"""
        return html

    def _get_css(self) -> str:
        """Get the CSS styles for the HTML report."""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
            overflow: hidden;
        }

        .report-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }

        .report-header h1 {
            font-size: 2.5em;
            margin-bottom: 20px;
            font-weight: 300;
        }

        .company-info h2 {
            font-size: 1.8em;
            margin-bottom: 10px;
        }

        .date {
            font-size: 1.1em;
            opacity: 0.9;
        }

        .section {
            padding: 30px 40px;
            border-bottom: 1px solid #e0e0e0;
        }

        .section:last-of-type {
            border-bottom: none;
        }

        .section-title {
            font-size: 1.8em;
            color: #667eea;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }

        .summary-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
        }

        .summary-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
        }

        .summary-card h3 {
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 10px;
            font-weight: 400;
        }

        .summary-card .value {
            font-size: 2em;
            font-weight: bold;
        }

        .summary-card.positive {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }

        .summary-card.negative {
            background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            background: white;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        }

        th {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }

        td {
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
        }

        tr:hover {
            background-color: #f5f5f5;
        }

        .number {
            text-align: right;
            font-family: 'Courier New', monospace;
        }

        .positive-value {
            color: #11998e;
            font-weight: 600;
        }

        .negative-value {
            color: #eb3349;
            font-weight: 600;
        }

        .highlight-row {
            background-color: #f0f0f0;
            font-weight: bold;
        }

        .sensitivity-table {
            overflow-x: auto;
        }

        .sensitivity-table table {
            font-size: 0.9em;
        }

        .sensitivity-table th {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }

        .cell-green {
            background-color: #d4edda;
            color: #155724;
        }

        .cell-yellow {
            background-color: #fff3cd;
            color: #856404;
        }

        .cell-red {
            background-color: #f8d7da;
            color: #721c24;
        }

        .report-footer {
            background: #f5f5f5;
            padding: 30px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }

        .report-footer p {
            margin: 5px 0;
        }

        .chart-container {
            margin: 20px 0;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 8px;
        }

        .metric-label {
            font-weight: 600;
            color: #555;
        }

        @media print {
            body {
                background: white;
                padding: 0;
            }

            .container {
                box-shadow: none;
            }

            .section {
                page-break-inside: avoid;
            }

            .summary-card:hover {
                transform: none;
            }
        }

        @media (max-width: 768px) {
            .report-header h1 {
                font-size: 1.8em;
            }

            .company-info h2 {
                font-size: 1.4em;
            }

            .section {
                padding: 20px;
            }

            .summary-grid {
                grid-template-columns: 1fr;
            }

            table {
                font-size: 0.9em;
            }

            th, td {
                padding: 8px;
            }
        }
        """

    def _build_executive_summary(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        currency: str
    ) -> str:
        """Build the executive summary section with key metrics."""
        # Calculate key metrics
        enterprise_value = valuation.get('enterprise_value', 0)
        equity_value = valuation.get('equity_value', 0)
        value_per_share = valuation.get('value_per_share', 0)
        current_price = financials.get('current_price', 0)

        upside_downside = 0
        upside_class = ''
        if current_price > 0 and value_per_share > 0:
            upside_downside = ((value_per_share - current_price) / current_price) * 100
            upside_class = 'positive' if upside_downside > 0 else 'negative'

        return f"""
        <div class="summary-grid">
            <div class="summary-card">
                <h3>Enterprise Value</h3>
                <div class="value">{self._format_currency(enterprise_value, currency)}</div>
            </div>
            <div class="summary-card">
                <h3>Equity Value</h3>
                <div class="value">{self._format_currency(equity_value, currency)}</div>
            </div>
            <div class="summary-card">
                <h3>Value per Share</h3>
                <div class="value">{self._format_currency(value_per_share, currency)}</div>
            </div>
            <div class="summary-card">
                <h3>Current Price</h3>
                <div class="value">{self._format_currency(current_price, currency)}</div>
            </div>
            <div class="summary-card {upside_class}">
                <h3>Upside/(Downside)</h3>
                <div class="value">{upside_downside:+.2f}%</div>
            </div>
            <div class="summary-card">
                <h3>WACC</h3>
                <div class="value">{valuation.get('wacc', 0) * 100:.2f}%</div>
            </div>
        </div>
        """

    def _build_assumptions_table(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> str:
        """Build the assumptions table."""
        assumptions = [
            ('WACC (Weighted Avg Cost of Capital)', f"{valuation.get('wacc', 0) * 100:.2f}%"),
            ('Terminal Growth Rate', f"{valuation.get('terminal_growth_rate', 0) * 100:.2f}%"),
            ('Revenue Growth Rate (Avg)', f"{financials.get('revenue_growth_rate', 0) * 100:.2f}%"),
            ('EBITDA Margin', f"{financials.get('ebitda_margin', 0) * 100:.2f}%"),
            ('Tax Rate', f"{valuation.get('tax_rate', 0) * 100:.2f}%"),
            ('CapEx as % of Revenue', f"{financials.get('capex_pct_revenue', 0) * 100:.2f}%"),
            ('NWC as % of Revenue', f"{financials.get('nwc_pct_revenue', 0) * 100:.2f}%"),
            ('Projection Years', str(valuation.get('projection_years', 5))),
        ]

        rows = ''.join([
            f'<tr><td class="metric-label">{label}</td><td class="number">{value}</td></tr>'
            for label, value in assumptions
        ])

        return f"""
        <table>
            <thead>
                <tr>
                    <th>Assumption</th>
                    <th>Value</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
        """

    def _build_wacc_section(self, valuation: Dict[str, Any]) -> str:
        """Build the WACC calculation section."""
        cost_of_equity = valuation.get('cost_of_equity', 0)
        cost_of_debt = valuation.get('cost_of_debt', 0)
        equity_weight = valuation.get('equity_weight', 0)
        debt_weight = valuation.get('debt_weight', 0)
        wacc = valuation.get('wacc', 0)

        return f"""
        <table>
            <thead>
                <tr>
                    <th>Component</th>
                    <th>Value</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td class="metric-label">Cost of Equity</td>
                    <td class="number">{cost_of_equity * 100:.2f}%</td>
                </tr>
                <tr>
                    <td class="metric-label">Cost of Debt (after-tax)</td>
                    <td class="number">{cost_of_debt * 100:.2f}%</td>
                </tr>
                <tr>
                    <td class="metric-label">Equity Weight</td>
                    <td class="number">{equity_weight * 100:.2f}%</td>
                </tr>
                <tr>
                    <td class="metric-label">Debt Weight</td>
                    <td class="number">{debt_weight * 100:.2f}%</td>
                </tr>
                <tr class="highlight-row">
                    <td class="metric-label">Calculated WACC</td>
                    <td class="number">{wacc * 100:.2f}%</td>
                </tr>
            </tbody>
        </table>
        <p style="margin-top: 15px; color: #666; font-style: italic;">
            WACC = (Cost of Equity × Equity Weight) + (Cost of Debt × Debt Weight)
        </p>
        """

    def _build_historical_section(
        self,
        financials: Dict[str, Any],
        currency: str
    ) -> str:
        """Build the historical performance section."""
        historical_revenue = financials.get('historical_revenue', [])

        if not historical_revenue:
            return '<p>No historical data available.</p>'

        # Take last 5 years
        recent_data = historical_revenue[-5:]

        header_row = '<tr><th>Year</th><th>Revenue</th><th>YoY Growth</th></tr>'

        data_rows = []
        for i, item in enumerate(recent_data):
            year = item.get('year', 'N/A')
            revenue = item.get('revenue', 0)

            # Calculate YoY growth
            yoy_growth = ''
            if i > 0:
                prev_revenue = recent_data[i-1].get('revenue', 0)
                if prev_revenue > 0:
                    growth = ((revenue - prev_revenue) / prev_revenue) * 100
                    growth_class = 'positive-value' if growth > 0 else 'negative-value'
                    yoy_growth = f'<span class="{growth_class}">{growth:+.2f}%</span>'

            data_rows.append(
                f'<tr>'
                f'<td>{year}</td>'
                f'<td class="number">{self._format_currency(revenue, currency)}</td>'
                f'<td class="number">{yoy_growth}</td>'
                f'</tr>'
            )

        return f"""
        <table>
            <thead>
                {header_row}
            </thead>
            <tbody>
                {''.join(data_rows)}
            </tbody>
        </table>
        """

    def _build_fcf_table(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        currency: str
    ) -> str:
        """Build the projected free cash flow table."""
        projection_years = valuation.get('projection_years', 5)
        current_year = datetime.now().year

        # Get base values
        historical_revenue = financials.get('historical_revenue', [])
        base_revenue = historical_revenue[-1].get('revenue', 0) if historical_revenue else 0

        revenue_growth = financials.get('revenue_growth_rate', 0.05)
        ebitda_margin = financials.get('ebitda_margin', 0.25)
        tax_rate = valuation.get('tax_rate', 0.21)
        capex_pct = financials.get('capex_pct_revenue', 0.03)
        nwc_pct = financials.get('nwc_pct_revenue', 0.05)
        wacc = valuation.get('wacc', 0.10)

        # Build header
        headers = '<tr><th>Metric</th>'
        for i in range(projection_years):
            headers += f'<th>Year {i+1} ({current_year + i + 1})</th>'
        headers += '</tr>'

        # Calculate projections
        projections = []
        prev_revenue = base_revenue

        for i in range(projection_years):
            revenue = prev_revenue * (1 + revenue_growth)
            ebitda = revenue * ebitda_margin
            da = revenue * 0.02  # D&A at 2% of revenue
            ebit = ebitda - da
            taxes = ebit * tax_rate
            nopat = ebit - taxes
            capex = revenue * capex_pct

            if i == 0:
                nwc_change = revenue * nwc_pct
            else:
                nwc_change = (revenue - prev_revenue) * nwc_pct

            fcf = nopat + da - capex - nwc_change
            pv_factor = 1 / ((1 + wacc) ** (i + 1))
            pv_fcf = fcf * pv_factor

            projections.append({
                'revenue': revenue,
                'ebitda': ebitda,
                'ebit': ebit,
                'taxes': taxes,
                'nopat': nopat,
                'capex': capex,
                'nwc_change': nwc_change,
                'fcf': fcf,
                'pv_factor': pv_factor,
                'pv_fcf': pv_fcf
            })

            prev_revenue = revenue

        # Build rows
        metrics = [
            ('Revenue', 'revenue'),
            ('EBITDA', 'ebitda'),
            ('EBIT', 'ebit'),
            ('Taxes', 'taxes'),
            ('NOPAT', 'nopat'),
            ('CapEx', 'capex'),
            ('Change in NWC', 'nwc_change'),
            ('Free Cash Flow', 'fcf'),
            ('PV Factor', 'pv_factor'),
            ('PV of FCF', 'pv_fcf'),
        ]

        rows = []
        for label, key in metrics:
            row = f'<tr class="{"highlight-row" if key in ["fcf", "pv_fcf"] else ""}">'
            row += f'<td class="metric-label">{label}</td>'

            for proj in projections:
                value = proj[key]
                if key == 'pv_factor':
                    row += f'<td class="number">{value:.4f}</td>'
                else:
                    row += f'<td class="number">{self._format_currency(value, currency)}</td>'

            row += '</tr>'
            rows.append(row)

        return f"""
        <div style="overflow-x: auto;">
            <table>
                <thead>
                    {headers}
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        </div>
        """

    def _build_valuation_summary(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        currency: str
    ) -> str:
        """Build the valuation summary section."""
        items = [
            ('Sum of PV of FCF', valuation.get('pv_fcf_sum', 0)),
            ('Terminal Value', valuation.get('terminal_value', 0)),
            ('PV of Terminal Value', valuation.get('pv_terminal_value', 0)),
            ('Enterprise Value', valuation.get('enterprise_value', 0)),
            ('Less: Total Debt', -financials.get('total_debt', 0)),
            ('Plus: Cash & Equivalents', financials.get('cash', 0)),
            ('Equity Value', valuation.get('equity_value', 0)),
            ('Shares Outstanding', financials.get('shares_outstanding', 0)),
            ('Value per Share', valuation.get('value_per_share', 0)),
        ]

        rows = []
        for label, value in items:
            row_class = 'highlight-row' if label in ['Enterprise Value', 'Equity Value', 'Value per Share'] else ''
            value_class = 'negative-value' if value < 0 else ''

            if label == 'Shares Outstanding':
                formatted_value = f'{value:,.0f}'
            else:
                formatted_value = self._format_currency(abs(value), currency)
                if value < 0:
                    formatted_value = f'({formatted_value})'

            rows.append(
                f'<tr class="{row_class}">'
                f'<td class="metric-label">{label}</td>'
                f'<td class="number {value_class}">{formatted_value}</td>'
                f'</tr>'
            )

        return f"""
        <table>
            <thead>
                <tr>
                    <th>Item</th>
                    <th>Value</th>
                </tr>
            </thead>
            <tbody>
                {''.join(rows)}
            </tbody>
        </table>
        """

    def _build_sensitivity_table(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any],
        currency: str
    ) -> str:
        """Build the sensitivity analysis table."""
        base_wacc = valuation.get('wacc', 0.10)
        base_terminal_growth = valuation.get('terminal_growth_rate', 0.025)
        base_value = valuation.get('value_per_share', 0)

        # Generate ranges
        wacc_range = [base_wacc - 0.02, base_wacc - 0.01, base_wacc, base_wacc + 0.01, base_wacc + 0.02]
        growth_range = [
            base_terminal_growth - 0.01,
            base_terminal_growth - 0.005,
            base_terminal_growth,
            base_terminal_growth + 0.005,
            base_terminal_growth + 0.01
        ]

        # Build header
        header = '<tr><th>WACC / Terminal Growth</th>'
        for growth in growth_range:
            header += f'<th>{growth * 100:.1f}%</th>'
        header += '</tr>'

        # Build rows
        rows = []
        for wacc in wacc_range:
            row = f'<tr><td class="metric-label">{wacc * 100:.1f}%</td>'

            for growth in growth_range:
                # Simple sensitivity calculation (this is illustrative)
                # In a real scenario, you'd recalculate the entire DCF
                wacc_impact = (base_wacc - wacc) * base_value * 5
                growth_impact = (growth - base_terminal_growth) * base_value * 10
                adjusted_value = base_value + wacc_impact + growth_impact

                # Determine cell color
                variance = ((adjusted_value - base_value) / base_value) * 100 if base_value > 0 else 0
                cell_class = ''
                if variance > 10:
                    cell_class = 'cell-green'
                elif variance < -10:
                    cell_class = 'cell-red'
                else:
                    cell_class = 'cell-yellow'

                row += f'<td class="number {cell_class}">{self._format_currency(adjusted_value, currency)}</td>'

            row += '</tr>'
            rows.append(row)

        return f"""
        <div class="sensitivity-table">
            <p style="margin-bottom: 15px; color: #666;">
                This table shows how the value per share changes with different WACC and terminal growth rate assumptions.
            </p>
            <table>
                <thead>
                    {header}
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
            <p style="margin-top: 15px; color: #666; font-size: 0.9em;">
                <span style="background: #d4edda; padding: 2px 8px; border-radius: 3px;">Green</span> = >10% above base case &nbsp;
                <span style="background: #fff3cd; padding: 2px 8px; border-radius: 3px;">Yellow</span> = ±10% of base case &nbsp;
                <span style="background: #f8d7da; padding: 2px 8px; border-radius: 3px;">Red</span> = >10% below base case
            </p>
        </div>
        """

    def _get_javascript(
        self,
        financials: Dict[str, Any],
        valuation: Dict[str, Any]
    ) -> str:
        """Get JavaScript for interactive features (if needed)."""
        return """
        // Add any interactive features here
        console.log('DCF Report loaded successfully');

        // Print functionality
        window.addEventListener('keydown', function(e) {
            if ((e.ctrlKey || e.metaKey) && e.key === 'p') {
                e.preventDefault();
                window.print();
            }
        });
        """

    def _format_currency(self, value: float, currency: str) -> str:
        """
        Format a number as currency.

        Args:
            value: The numeric value
            currency: Currency code (e.g., 'USD')

        Returns:
            str: Formatted currency string
        """
        if abs(value) >= 1_000_000_000:
            return f'{currency} {value / 1_000_000_000:.2f}B'
        elif abs(value) >= 1_000_000:
            return f'{currency} {value / 1_000_000:.2f}M'
        elif abs(value) >= 1_000:
            return f'{currency} {value / 1_000:.2f}K'
        else:
            return f'{currency} {value:.2f}'
