"""
Data processing module for DCF analysis
Extracts and processes financial data from API responses
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CompanyFinancials:
    """
    Cleaned and processed financial data for a company.

    Attributes:
        symbol: Stock ticker symbol
        name: Company name
        sector: Industry sector
        industry: Specific industry
        market_cap: Market capitalization
        shares_outstanding: Number of outstanding shares
        revenue_history: List of annual revenues (most recent first)
        ebitda_history: List of annual EBITDA values
        ocf_history: List of operating cash flow values
        capex_history: List of capital expenditure values (absolute values)
        net_income_history: List of net income values
        revenue_years: List of fiscal years for revenue data
        avg_ebitda_margin: Average EBITDA margin over available history
        avg_revenue_growth: Average year-over-year revenue growth rate
        avg_ocf_margin: Average operating cash flow margin
        beta: Stock beta (systematic risk measure)
        current_stock_price: Current stock price
        metadata: Additional metadata and processing information
    """

    symbol: str
    name: str
    sector: str = "Unknown"
    industry: str = "Unknown"
    market_cap: float = 0.0
    shares_outstanding: float = 0.0

    revenue_history: List[float] = field(default_factory=list)
    ebitda_history: List[float] = field(default_factory=list)
    ocf_history: List[float] = field(default_factory=list)
    capex_history: List[float] = field(default_factory=list)
    net_income_history: List[float] = field(default_factory=list)

    revenue_years: List[str] = field(default_factory=list)

    avg_ebitda_margin: float = 0.0
    avg_revenue_growth: float = 0.0
    avg_ocf_margin: float = 0.0

    beta: Optional[float] = None
    current_stock_price: Optional[float] = None

    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Initialize metadata with processing timestamp."""
        if "processed_at" not in self.metadata:
            self.metadata["processed_at"] = datetime.now().isoformat()

    def get_most_recent_revenue(self) -> Optional[float]:
        """Get the most recent annual revenue."""
        return self.revenue_history[0] if self.revenue_history else None

    def get_most_recent_ebitda(self) -> Optional[float]:
        """Get the most recent annual EBITDA."""
        return self.ebitda_history[0] if self.ebitda_history else None

    def get_most_recent_fcf(self) -> Optional[float]:
        """
        Calculate most recent free cash flow (OCF - CapEx).

        Returns:
            Free cash flow, or None if data not available
        """
        if self.ocf_history and self.capex_history:
            return self.ocf_history[0] - self.capex_history[0]
        return None

    def has_sufficient_data(self, min_years: int = 3) -> bool:
        """
        Check if sufficient historical data is available for DCF.

        Args:
            min_years: Minimum years of data required

        Returns:
            True if sufficient data is available
        """
        return (
            len(self.revenue_history) >= min_years
            and len(self.ocf_history) >= min_years
            and self.shares_outstanding > 0
        )


class DataProcessor:
    """
    Processes raw financial data from API responses into clean, usable format.

    This class extracts relevant financial metrics from API responses,
    handles missing data, and calculates derived metrics needed for DCF analysis.
    """

    def __init__(self):
        """Initialize the DataProcessor."""
        self.processing_errors: List[str] = []
        self.processing_warnings: List[str] = []

    def reset(self) -> None:
        """Clear all processing errors and warnings."""
        self.processing_errors.clear()
        self.processing_warnings.clear()

    def process_all_data(
        self,
        overview: Dict[str, Any],
        income_statement: Dict[str, Any],
        balance_sheet: Dict[str, Any],
        cash_flow: Dict[str, Any],
        max_years: int = 5,
    ) -> CompanyFinancials:
        """
        Process all financial data into a CompanyFinancials object.

        Args:
            overview: Company overview data from API
            income_statement: Income statement data from API
            balance_sheet: Balance sheet data from API
            cash_flow: Cash flow statement data from API
            max_years: Maximum years of historical data to extract

        Returns:
            CompanyFinancials object with processed data

        Raises:
            ValueError: If required data is missing or invalid
        """
        self.reset()

        # Extract basic company information
        symbol = overview.get("Symbol", "UNKNOWN")
        name = overview.get("Name", "Unknown Company")
        sector = overview.get("Sector", "Unknown")
        industry = overview.get("Industry", "Unknown")

        logger.info(f"Processing data for {symbol} - {name}")

        # Extract market data
        market_cap = self._safe_float(overview.get("MarketCapitalization"), "Market Cap")
        shares_outstanding = self._safe_float(
            overview.get("SharesOutstanding"), "Shares Outstanding"
        )
        beta = self._safe_float(overview.get("Beta"), "Beta", required=False)

        # Extract current stock price (if available)
        current_price = None
        if "50DayMovingAverage" in overview:
            current_price = self._safe_float(
                overview.get("50DayMovingAverage"), "Stock Price", required=False
            )

        # Extract historical financial data
        revenue_history, revenue_years = self._extract_revenue_history(
            income_statement, max_years
        )
        ebitda_history = self._extract_ebitda_history(income_statement, max_years)
        ocf_history = self._extract_ocf_history(cash_flow, max_years)
        capex_history = self._extract_capex_history(cash_flow, max_years)
        net_income_history = self._extract_net_income_history(
            income_statement, max_years
        )

        # Calculate derived metrics
        avg_ebitda_margin = self._calculate_avg_ebitda_margin(
            revenue_history, ebitda_history
        )
        avg_revenue_growth = self._calculate_avg_growth_rate(revenue_history)
        avg_ocf_margin = self._calculate_avg_ocf_margin(revenue_history, ocf_history)

        # Create CompanyFinancials object
        financials = CompanyFinancials(
            symbol=symbol,
            name=name,
            sector=sector,
            industry=industry,
            market_cap=market_cap,
            shares_outstanding=shares_outstanding,
            revenue_history=revenue_history,
            ebitda_history=ebitda_history,
            ocf_history=ocf_history,
            capex_history=capex_history,
            net_income_history=net_income_history,
            revenue_years=revenue_years,
            avg_ebitda_margin=avg_ebitda_margin,
            avg_revenue_growth=avg_revenue_growth,
            avg_ocf_margin=avg_ocf_margin,
            beta=beta,
            current_stock_price=current_price,
            metadata={
                "processing_errors": self.processing_errors.copy(),
                "processing_warnings": self.processing_warnings.copy(),
                "years_available": len(revenue_years),
                "max_years_requested": max_years,
            },
        )

        logger.info(
            f"Processed {len(revenue_years)} years of data for {symbol}. "
            f"Avg revenue growth: {avg_revenue_growth:.2%}, "
            f"Avg EBITDA margin: {avg_ebitda_margin:.2%}"
        )

        return financials

    def _extract_revenue_history(
        self, income_statement: Dict[str, Any], max_years: int
    ) -> Tuple[List[float], List[str]]:
        """
        Extract revenue history from income statement.

        Args:
            income_statement: Income statement data
            max_years: Maximum years to extract

        Returns:
            Tuple of (revenue values list, fiscal years list)
        """
        revenues = []
        years = []

        if "annualReports" not in income_statement:
            self.processing_errors.append("No annual reports in income statement")
            return revenues, years

        reports = income_statement["annualReports"][:max_years]

        for report in reports:
            fiscal_year = report.get("fiscalDateEnding", "Unknown")
            revenue = self._safe_float(
                report.get("totalRevenue"),
                f"Revenue for {fiscal_year}",
                required=False,
            )

            if revenue is not None and revenue > 0:
                revenues.append(revenue)
                years.append(fiscal_year)
            else:
                self.processing_warnings.append(
                    f"Missing or invalid revenue for {fiscal_year}"
                )

        if not revenues:
            self.processing_errors.append("No valid revenue data found")

        return revenues, years

    def _extract_ebitda_history(
        self, income_statement: Dict[str, Any], max_years: int
    ) -> List[float]:
        """
        Extract EBITDA history from income statement.

        If EBITDA is not directly available, attempts to calculate it from
        operating income and depreciation/amortization.

        Args:
            income_statement: Income statement data
            max_years: Maximum years to extract

        Returns:
            List of EBITDA values
        """
        ebitda_values = []

        if "annualReports" not in income_statement:
            return ebitda_values

        reports = income_statement["annualReports"][:max_years]

        for report in reports:
            fiscal_year = report.get("fiscalDateEnding", "Unknown")
            ebitda = None

            # Try to get EBITDA directly
            if "ebitda" in report and report["ebitda"]:
                ebitda = self._safe_float(
                    report["ebitda"],
                    f"EBITDA for {fiscal_year}",
                    required=False,
                )

            # If not available, try to calculate from operating income + D&A
            if ebitda is None:
                operating_income = self._safe_float(
                    report.get("operatingIncome"),
                    f"Operating Income for {fiscal_year}",
                    required=False,
                )
                depreciation = self._safe_float(
                    report.get("depreciationAndAmortization"),
                    f"D&A for {fiscal_year}",
                    required=False,
                )

                if operating_income is not None and depreciation is not None:
                    ebitda = operating_income + abs(depreciation)
                    self.processing_warnings.append(
                        f"Calculated EBITDA for {fiscal_year} from operating income + D&A"
                    )
                elif operating_income is not None:
                    # Use operating income as proxy if D&A not available
                    ebitda = operating_income
                    self.processing_warnings.append(
                        f"Using operating income as EBITDA proxy for {fiscal_year}"
                    )

            if ebitda is not None:
                ebitda_values.append(ebitda)
            else:
                self.processing_warnings.append(
                    f"Could not determine EBITDA for {fiscal_year}"
                )
                # Append 0 to maintain alignment with revenue history
                ebitda_values.append(0.0)

        return ebitda_values

    def _extract_ocf_history(
        self, cash_flow: Dict[str, Any], max_years: int
    ) -> List[float]:
        """
        Extract operating cash flow history.

        Args:
            cash_flow: Cash flow statement data
            max_years: Maximum years to extract

        Returns:
            List of operating cash flow values
        """
        ocf_values = []

        if "annualReports" not in cash_flow:
            self.processing_errors.append("No annual reports in cash flow statement")
            return ocf_values

        reports = cash_flow["annualReports"][:max_years]

        for report in reports:
            fiscal_year = report.get("fiscalDateEnding", "Unknown")
            ocf = self._safe_float(
                report.get("operatingCashflow"),
                f"Operating Cash Flow for {fiscal_year}",
                required=False,
            )

            if ocf is not None:
                ocf_values.append(ocf)
            else:
                self.processing_warnings.append(
                    f"Missing operating cash flow for {fiscal_year}"
                )
                ocf_values.append(0.0)

        return ocf_values

    def _extract_capex_history(
        self, cash_flow: Dict[str, Any], max_years: int
    ) -> List[float]:
        """
        Extract capital expenditures history.

        CapEx is typically reported as negative in cash flow statements,
        so this function converts it to positive (absolute) values.

        Args:
            cash_flow: Cash flow statement data
            max_years: Maximum years to extract

        Returns:
            List of CapEx values (as positive numbers)
        """
        capex_values = []

        if "annualReports" not in cash_flow:
            return capex_values

        reports = cash_flow["annualReports"][:max_years]

        for report in reports:
            fiscal_year = report.get("fiscalDateEnding", "Unknown")
            capex = self._safe_float(
                report.get("capitalExpenditures"),
                f"CapEx for {fiscal_year}",
                required=False,
            )

            if capex is not None:
                # Convert to positive value (CapEx is usually negative in statements)
                capex_values.append(abs(capex))
            else:
                self.processing_warnings.append(
                    f"Missing capital expenditures for {fiscal_year}"
                )
                capex_values.append(0.0)

        return capex_values

    def _extract_net_income_history(
        self, income_statement: Dict[str, Any], max_years: int
    ) -> List[float]:
        """
        Extract net income history.

        Args:
            income_statement: Income statement data
            max_years: Maximum years to extract

        Returns:
            List of net income values
        """
        net_income_values = []

        if "annualReports" not in income_statement:
            return net_income_values

        reports = income_statement["annualReports"][:max_years]

        for report in reports:
            fiscal_year = report.get("fiscalDateEnding", "Unknown")
            net_income = self._safe_float(
                report.get("netIncome"),
                f"Net Income for {fiscal_year}",
                required=False,
            )

            if net_income is not None:
                net_income_values.append(net_income)
            else:
                self.processing_warnings.append(
                    f"Missing net income for {fiscal_year}"
                )
                net_income_values.append(0.0)

        return net_income_values

    def _calculate_avg_ebitda_margin(
        self, revenue_history: List[float], ebitda_history: List[float]
    ) -> float:
        """
        Calculate average EBITDA margin.

        Args:
            revenue_history: List of revenue values
            ebitda_history: List of EBITDA values

        Returns:
            Average EBITDA margin as decimal (e.g., 0.25 for 25%)
        """
        if not revenue_history or not ebitda_history:
            return 0.0

        # Ensure we have matching data
        min_length = min(len(revenue_history), len(ebitda_history))
        if min_length == 0:
            return 0.0

        margins = []
        for i in range(min_length):
            if revenue_history[i] > 0:
                margin = ebitda_history[i] / revenue_history[i]
                margins.append(margin)

        if not margins:
            return 0.0

        avg_margin = sum(margins) / len(margins)

        # Sanity check: EBITDA margin should typically be between -50% and 100%
        if avg_margin < -0.5 or avg_margin > 1.0:
            self.processing_warnings.append(
                f"Unusual EBITDA margin calculated: {avg_margin:.2%}"
            )

        return avg_margin

    def _calculate_avg_growth_rate(self, values: List[float]) -> float:
        """
        Calculate average year-over-year growth rate.

        Args:
            values: List of values (most recent first)

        Returns:
            Average growth rate as decimal (e.g., 0.10 for 10% growth)
        """
        if len(values) < 2:
            return 0.0

        growth_rates = []

        # Calculate YoY growth rates (values are in reverse chronological order)
        for i in range(len(values) - 1):
            current = values[i]
            previous = values[i + 1]

            if previous > 0:
                growth_rate = (current - previous) / previous
                growth_rates.append(growth_rate)

        if not growth_rates:
            return 0.0

        avg_growth = sum(growth_rates) / len(growth_rates)

        # Warn if growth rate seems unusual
        if abs(avg_growth) > 1.0:  # More than 100% growth/decline
            self.processing_warnings.append(
                f"Unusual average growth rate: {avg_growth:.2%}"
            )

        return avg_growth

    def _calculate_avg_ocf_margin(
        self, revenue_history: List[float], ocf_history: List[float]
    ) -> float:
        """
        Calculate average operating cash flow margin.

        Args:
            revenue_history: List of revenue values
            ocf_history: List of operating cash flow values

        Returns:
            Average OCF margin as decimal
        """
        if not revenue_history or not ocf_history:
            return 0.0

        min_length = min(len(revenue_history), len(ocf_history))
        if min_length == 0:
            return 0.0

        margins = []
        for i in range(min_length):
            if revenue_history[i] > 0:
                margin = ocf_history[i] / revenue_history[i]
                margins.append(margin)

        if not margins:
            return 0.0

        return sum(margins) / len(margins)

    def _safe_float(
        self,
        value: Any,
        field_name: str,
        required: bool = True,
    ) -> Optional[float]:
        """
        Safely convert a value to float with error handling.

        Args:
            value: Value to convert
            field_name: Name of field for error messages
            required: Whether this field is required

        Returns:
            Float value or None if conversion fails

        Raises:
            ValueError: If required field cannot be converted
        """
        if value is None or value == "None" or value == "":
            if required:
                error_msg = f"Required field '{field_name}' is missing"
                self.processing_errors.append(error_msg)
                raise ValueError(error_msg)
            return None

        try:
            return float(value)
        except (ValueError, TypeError) as e:
            if required:
                error_msg = f"Cannot convert '{field_name}' to float: {value}"
                self.processing_errors.append(error_msg)
                raise ValueError(error_msg)
            else:
                self.processing_warnings.append(
                    f"Could not convert '{field_name}' to float: {value}"
                )
                return None
