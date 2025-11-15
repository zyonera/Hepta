"""
DCF Calculator Module - Performs discounted cash flow valuations
"""
from typing import Dict, List, Any
from ..config import DCFConfig


class DCFCalculator:
    """Calculates intrinsic value using Discounted Cash Flow methodology."""
    
    def __init__(self, config: DCFConfig):
        self.config = config
    
    def calculate(self, financials: Dict[str, Any]) -> Dict[str, Any]:
        """Perform full DCF valuation calculation."""
        sector = financials.get('sector', 'N/A')
        terminal_growth = self.config.get_terminal_growth_rate(sector)
        beta = financials.get('beta', 1.0)
        cost_of_equity = self.config.risk_free_rate + beta * self.config.market_risk_premium
        equity_weight = 1 / (1 + self.config.debt_ratio)
        debt_weight = self.config.debt_ratio / (1 + self.config.debt_ratio)
        wacc = cost_of_equity * equity_weight + self.config.cost_of_debt * debt_weight
        projections = self._project_cash_flows(financials)
        final_fcf = projections[-1]['fcf'] if projections else 0
        terminal_value = (final_fcf * (1 + terminal_growth)) / (wacc - terminal_growth)
        pv_fcf = 0
        for i, proj in enumerate(projections):
            discount_factor = (1 + wacc) ** (i + 1)
            proj['pv_fcf'] = proj['fcf'] / discount_factor
            pv_fcf += proj['pv_fcf']
        pv_terminal = terminal_value / ((1 + wacc) ** self.config.projection_years)
        enterprise_value = pv_fcf + pv_terminal
        total_debt = financials.get('total_debt', 0)
        cash = financials.get('cash', 0)
        equity_value = enterprise_value - total_debt + cash
        shares_outstanding = financials.get('shares_outstanding', 0)
        intrinsic_value = equity_value / shares_outstanding if shares_outstanding > 0 else 0
        target_price = intrinsic_value * (1 - self.config.margin_of_safety)
        current_price = financials.get('current_price', 0)
        upside = ((intrinsic_value - current_price) / current_price) * 100 if current_price > 0 else 0
        margin_upside = ((target_price - current_price) / current_price) * 100 if current_price > 0 else 0
        return {
            'wacc': wacc, 'cost_of_equity': cost_of_equity, 'cost_of_debt': self.config.cost_of_debt,
            'equity_weight': equity_weight, 'debt_weight': debt_weight,
            'terminal_growth_rate': terminal_growth, 'tax_rate': self.config.tax_rate,
            'projection_years': self.config.projection_years, 'projections': projections,
            'pv_fcf': pv_fcf, 'terminal_value': terminal_value, 'pv_terminal_value': pv_terminal,
            'enterprise_value': enterprise_value, 'equity_value': equity_value,
            'intrinsic_value_per_share': intrinsic_value, 'margin_of_safety': self.config.margin_of_safety,
            'target_price': target_price, 'current_price': current_price,
            'upside_pct': upside, 'upside_with_margin_pct': margin_upside,
        }
    
    def _project_cash_flows(self, financials: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Project future free cash flows."""
        projections = []
        historical_revenue = financials.get('historical_revenue', [])
        if not historical_revenue: return []
        base_revenue = historical_revenue[0]['revenue']
        revenue_growth = financials.get('revenue_growth_rate', 0.05)
        ebitda_margin = financials.get('ebitda_margin', 0.25)
        capex_pct = financials.get('capex_pct_revenue', 0.03)
        nwc_pct = financials.get('nwc_pct_revenue', 0.05)
        prev_revenue = base_revenue
        for year in range(self.config.projection_years):
            revenue = prev_revenue * (1 + revenue_growth)
            ebitda = revenue * ebitda_margin
            da = revenue * 0.02
            ebit = ebitda - da
            taxes = ebit * self.config.tax_rate
            nopat = ebit - taxes
            nopat_plus_da = nopat + da
            capex = revenue * capex_pct
            nwc_change = revenue * nwc_pct if year == 0 else (revenue - prev_revenue) * nwc_pct
            fcf = nopat_plus_da - capex - nwc_change
            projections.append({'year': year + 1, 'revenue': revenue, 'ebitda': ebitda,
                              'ebit': ebit, 'nopat': nopat, 'capex': capex,
                              'nwc_change': nwc_change, 'fcf': fcf, 'pv_fcf': 0})
            prev_revenue = revenue
        return projections
