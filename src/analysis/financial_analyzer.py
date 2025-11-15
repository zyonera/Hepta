"""
Financial Analyzer Module - Analyzes financial data and computes key metrics for DCF valuation.
"""
from typing import Dict, List, Any
import statistics

class FinancialAnalyzer:
    def __init__(self):
        pass
    
    def analyze(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        financials = {
            "ticker": raw_data.get("ticker", "N/A"),
            "company_name": "N/A", "sector": "N/A", "currency": "USD",
            "current_price": 0, "shares_outstanding": 0, "market_cap": 0,
            "total_debt": 0, "cash": 0, "revenue_growth_rate": 0,
            "ebitda_margin": 0, "operating_margin": 0,
            "capex_pct_revenue": 0, "nwc_pct_revenue": 0,
            "historical_revenue": [], "historical_fcf": [], "errors": []
        }
        try:
            if raw_data.get("overview"):
                financials.update(self._analyze_overview(raw_data["overview"]))
            if raw_data.get("quote"):
                financials.update(self._analyze_quote(raw_data["quote"]))
            if raw_data.get("income_statement"):
                financials.update(self._analyze_income_statement(raw_data["income_statement"]))
            if raw_data.get("balance_sheet"):
                financials.update(self._analyze_balance_sheet(raw_data["balance_sheet"]))
            if raw_data.get("cash_flow"):
                financials.update(self._analyze_cash_flow(raw_data["cash_flow"]))
            financials.update(self._calculate_derived_metrics(financials))
        except Exception as e:
            financials["errors"].append(f"Error: {str(e)}")
        return financials
    
    def _analyze_overview(self, overview: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "company_name": overview.get("Name", "N/A"),
            "sector": overview.get("Sector", "N/A"),
            "industry": overview.get("Industry", "N/A"),
            "market_cap": self._safe_float(overview.get("MarketCapitalization", 0)),
            "ebitda": self._safe_float(overview.get("EBITDA", 0)),
            "pe_ratio": self._safe_float(overview.get("PERatio", 0)),
            "beta": self._safe_float(overview.get("Beta", 1.0)),
            "shares_outstanding": self._safe_float(overview.get("SharesOutstanding", 0)),
        }
    
    def _analyze_quote(self, quote: Dict[str, Any]) -> Dict[str, Any]:
        gq = quote.get("Global Quote", {})
        return {"current_price": self._safe_float(gq.get("05. price", 0))}
    
    def _analyze_income_statement(self, income_data: Dict[str, Any]) -> Dict[str, Any]:
        reports = income_data.get("annualReports", [])
        if not reports: return {}
        hist = []
        for r in reports[:5]:
            rev = self._safe_float(r.get("totalRevenue", 0))
            oi = self._safe_float(r.get("operatingIncome", 0))
            hist.append({"year": r.get("fiscalDateEnding"), "revenue": rev, "operating_income": oi, "operating_margin": oi/rev if rev > 0 else 0})
        growth = self._calculate_growth_rate([h["revenue"] for h in hist if h["revenue"] > 0])
        margins = [h["operating_margin"] for h in hist if h["operating_margin"] > 0]
        return {"historical_revenue": hist, "revenue_growth_rate": growth, "operating_margin": statistics.mean(margins) if margins else 0}
    
    def _analyze_balance_sheet(self, balance_data: Dict[str, Any]) -> Dict[str, Any]:
        reports = balance_data.get("annualReports", [])
        if not reports: return {}
        latest = reports[0]
        return {
            "total_debt": self._safe_float(latest.get("shortTermDebt", 0)) + self._safe_float(latest.get("longTermDebt", 0)),
            "cash": self._safe_float(latest.get("cashAndCashEquivalentsAtCarryingValue", 0)),
            "working_capital": self._safe_float(latest.get("totalCurrentAssets", 0)) - self._safe_float(latest.get("totalCurrentLiabilities", 0))
        }
    
    def _analyze_cash_flow(self, cf_data: Dict[str, Any]) -> Dict[str, Any]:
        reports = cf_data.get("annualReports", [])
        if not reports: return {}
        hist = []
        for r in reports[:5]:
            ocf = self._safe_float(r.get("operatingCashflow", 0))
            capex = self._safe_float(r.get("capitalExpenditures", 0))
            hist.append({"year": r.get("fiscalDateEnding"), "operating_cashflow": ocf, "capex": capex, "fcf": ocf - abs(capex)})
        return {"historical_fcf": hist}
    
    def _calculate_derived_metrics(self, fin: Dict[str, Any]) -> Dict[str, Any]:
        d = {"capex_pct_revenue": 0.03, "nwc_pct_revenue": 0.05}
        if fin.get("historical_revenue") and fin.get("historical_fcf"):
            revs, fcfs = fin["historical_revenue"], fin["historical_fcf"]
            if revs and fcfs:
                pcts = [abs(fcfs[i]["capex"])/revs[i]["revenue"] for i in range(min(len(revs), len(fcfs))) if revs[i]["revenue"] > 0]
                if pcts: d["capex_pct_revenue"] = statistics.mean(pcts)
        if fin.get("working_capital") and fin.get("historical_revenue"):
            if fin["historical_revenue"] and fin["historical_revenue"][0]["revenue"] > 0:
                d["nwc_pct_revenue"] = fin["working_capital"] / fin["historical_revenue"][0]["revenue"]
        d["ebitda_margin"] = fin.get("operating_margin", 0) + 0.02
        return d
    
    def _calculate_growth_rate(self, vals: List[float]) -> float:
        if len(vals) < 2: return 0
        pv = [v for v in vals if v > 0]
        if len(pv) < 2: return 0
        try:
            return max(min((pv[0]/pv[-1])**(1/(len(pv)-1)) - 1, 1.0), -0.5)
        except: return 0
    
    def _safe_float(self, val: Any) -> float:
        try: return float(val) if val is not None else 0
        except: return 0
