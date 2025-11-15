"""
Data validation module for DCF analysis
Validates API responses, company data, and DCF prerequisites
"""

from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ValidationResult:
    """
    Result of data validation.

    Attributes:
        is_valid: Whether the data passed validation
        errors: List of error messages
        warnings: List of warning messages
        quality_score: Data quality score (0-100)
        details: Additional validation details
    """

    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    quality_score: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)

    def add_error(self, message: str) -> None:
        """Add an error message and mark validation as failed."""
        self.errors.append(message)
        self.is_valid = False

    def add_warning(self, message: str) -> None:
        """Add a warning message."""
        self.warnings.append(message)

    def __str__(self) -> str:
        """String representation of validation result."""
        status = "VALID" if self.is_valid else "INVALID"
        return (
            f"ValidationResult(status={status}, "
            f"quality={self.quality_score:.1f}, "
            f"errors={len(self.errors)}, "
            f"warnings={len(self.warnings)})"
        )


class DataValidator:
    """
    Validates financial data for DCF analysis.

    This class performs comprehensive validation of API responses,
    company overview data, and ensures all prerequisites for DCF
    analysis are met.
    """

    def __init__(self):
        """Initialize the DataValidator."""
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def reset(self) -> None:
        """Clear all errors and warnings."""
        self.errors.clear()
        self.warnings.clear()

    def validate_api_response(
        self, response: Dict[str, Any], endpoint_name: str = "API"
    ) -> ValidationResult:
        """
        Validate API response for errors and completeness.

        Args:
            response: API response dictionary
            endpoint_name: Name of the API endpoint for error messages

        Returns:
            ValidationResult with validation status and any errors
        """
        result = ValidationResult(is_valid=True)

        # Check if response exists
        if not response:
            result.add_error(f"{endpoint_name} returned empty response")
            return result

        # Check for API error messages
        if "Error Message" in response:
            result.add_error(f"{endpoint_name} error: {response['Error Message']}")
            return result

        if "error" in response:
            result.add_error(f"{endpoint_name} error: {response['error']}")
            return result

        if "Note" in response:
            # Alpha Vantage rate limit message
            result.add_error(
                f"{endpoint_name} rate limited: {response['Note']}"
            )
            return result

        # Check for Information message (sometimes indicates issues)
        if "Information" in response:
            result.add_warning(
                f"{endpoint_name} info: {response['Information']}"
            )

        # Validate response contains data
        if not any(key for key in response.keys() if key not in ["Meta Data", "Information"]):
            result.add_error(f"{endpoint_name} contains no usable data")
            return result

        result.details["endpoint"] = endpoint_name
        result.details["validated_at"] = datetime.now().isoformat()

        return result

    def validate_overview(self, overview: Dict[str, Any]) -> ValidationResult:
        """
        Validate company overview data for completeness and quality.

        Args:
            overview: Company overview dictionary from API

        Returns:
            ValidationResult with validation status and quality metrics
        """
        result = ValidationResult(is_valid=True)

        # Required fields for basic analysis
        required_fields = [
            "Symbol",
            "Name",
            "Sector",
            "Industry",
            "MarketCapitalization",
        ]

        # Check required fields
        missing_fields = []
        for field in required_fields:
            if field not in overview or not overview[field] or overview[field] == "None":
                missing_fields.append(field)

        if missing_fields:
            result.add_error(
                f"Missing required overview fields: {', '.join(missing_fields)}"
            )

        # Important fields for DCF (warnings if missing)
        important_fields = [
            "EBITDA",
            "RevenueTTM",
            "ProfitMargin",
            "OperatingMarginTTM",
            "Beta",
            "52WeekHigh",
            "52WeekLow",
            "SharesOutstanding",
        ]

        missing_important = []
        for field in important_fields:
            if field not in overview or not overview[field] or overview[field] == "None":
                missing_important.append(field)

        if missing_important:
            result.add_warning(
                f"Missing important overview fields: {', '.join(missing_important)}"
            )

        # Validate numeric fields
        numeric_fields = {
            "MarketCapitalization": "Market Cap",
            "EBITDA": "EBITDA",
            "RevenueTTM": "Revenue",
            "SharesOutstanding": "Shares Outstanding",
        }

        for field, display_name in numeric_fields.items():
            if field in overview and overview[field] and overview[field] != "None":
                try:
                    value = float(overview[field])
                    if value <= 0:
                        result.add_warning(
                            f"{display_name} is not positive: {value}"
                        )
                except (ValueError, TypeError):
                    result.add_warning(
                        f"Invalid {display_name} value: {overview.get(field)}"
                    )

        # Check for penny stocks or very small companies
        if "MarketCapitalization" in overview:
            try:
                market_cap = float(overview["MarketCapitalization"])
                if market_cap < 50_000_000:  # Less than $50M
                    result.add_warning(
                        f"Very small market cap: ${market_cap:,.0f} - DCF may be unreliable"
                    )
            except (ValueError, TypeError):
                pass

        # Store overview summary in details
        result.details["symbol"] = overview.get("Symbol", "Unknown")
        result.details["name"] = overview.get("Name", "Unknown")
        result.details["sector"] = overview.get("Sector", "Unknown")
        result.details["industry"] = overview.get("Industry", "Unknown")

        return result

    def calculate_data_quality(
        self,
        overview: Optional[Dict[str, Any]] = None,
        income_statement: Optional[Dict[str, Any]] = None,
        balance_sheet: Optional[Dict[str, Any]] = None,
        cash_flow: Optional[Dict[str, Any]] = None,
    ) -> float:
        """
        Calculate overall data quality score (0-100).

        Args:
            overview: Company overview data
            income_statement: Income statement data
            balance_sheet: Balance sheet data
            cash_flow: Cash flow statement data

        Returns:
            Quality score from 0 (worst) to 100 (best)
        """
        score = 0.0
        max_score = 100.0

        # Overview quality (25 points)
        if overview:
            overview_score = self._score_overview_quality(overview)
            score += overview_score * 0.25
        else:
            # Missing overview is critical
            return 0.0

        # Income statement quality (25 points)
        if income_statement:
            income_score = self._score_statement_quality(
                income_statement, "annualReports"
            )
            score += income_score * 0.25
        else:
            score += 0  # Missing income statement

        # Balance sheet quality (20 points)
        if balance_sheet:
            balance_score = self._score_statement_quality(
                balance_sheet, "annualReports"
            )
            score += balance_score * 0.20
        else:
            score += 0  # Missing balance sheet

        # Cash flow quality (30 points - most important for DCF)
        if cash_flow:
            cf_score = self._score_statement_quality(cash_flow, "annualReports")
            score += cf_score * 0.30
        else:
            score += 0  # Missing cash flow

        return round(score, 2)

    def _score_overview_quality(self, overview: Dict[str, Any]) -> float:
        """
        Score the quality of overview data (0-100).

        Args:
            overview: Company overview dictionary

        Returns:
            Quality score from 0 to 100
        """
        score = 0.0
        total_checks = 0

        # Critical fields (10 points each)
        critical_fields = [
            "Symbol",
            "Name",
            "Sector",
            "MarketCapitalization",
            "SharesOutstanding",
        ]

        for field in critical_fields:
            total_checks += 10
            if field in overview and overview[field] and overview[field] != "None":
                try:
                    if field in ["MarketCapitalization", "SharesOutstanding"]:
                        value = float(overview[field])
                        if value > 0:
                            score += 10
                    else:
                        score += 10
                except (ValueError, TypeError):
                    pass

        # Important fields (5 points each)
        important_fields = [
            "EBITDA",
            "RevenueTTM",
            "ProfitMargin",
            "OperatingMarginTTM",
            "Beta",
        ]

        for field in important_fields:
            total_checks += 5
            if field in overview and overview[field] and overview[field] != "None":
                try:
                    float(overview[field])
                    score += 5
                except (ValueError, TypeError):
                    pass

        # Additional fields (2.5 points each)
        additional_fields = [
            "Description",
            "52WeekHigh",
            "52WeekLow",
            "DividendYield",
        ]

        for field in additional_fields:
            total_checks += 2.5
            if field in overview and overview[field] and overview[field] != "None":
                score += 2.5

        # Normalize to 0-100
        return (score / total_checks) * 100 if total_checks > 0 else 0.0

    def _score_statement_quality(
        self, statement: Dict[str, Any], reports_key: str
    ) -> float:
        """
        Score the quality of a financial statement (0-100).

        Args:
            statement: Financial statement dictionary
            reports_key: Key for accessing reports (e.g., 'annualReports')

        Returns:
            Quality score from 0 to 100
        """
        if reports_key not in statement:
            return 0.0

        reports = statement[reports_key]
        if not reports or len(reports) == 0:
            return 0.0

        score = 0.0

        # Number of years available (40 points - up to 5 years)
        years_available = min(len(reports), 5)
        score += (years_available / 5.0) * 40

        # Data completeness in most recent year (60 points)
        most_recent = reports[0]
        total_fields = len(most_recent)
        filled_fields = sum(
            1 for v in most_recent.values()
            if v and v != "None" and v != ""
        )

        if total_fields > 0:
            completeness = (filled_fields / total_fields) * 60
            score += completeness

        return score

    def check_dcf_prerequisites(
        self,
        overview: Dict[str, Any],
        income_statement: Dict[str, Any],
        cash_flow: Dict[str, Any],
        min_years: int = 3,
    ) -> ValidationResult:
        """
        Check if minimum data is available for DCF analysis.

        Args:
            overview: Company overview data
            income_statement: Income statement data
            cash_flow: Cash flow statement data
            min_years: Minimum years of historical data required

        Returns:
            ValidationResult indicating if DCF can be performed
        """
        result = ValidationResult(is_valid=True)

        # Check overview data
        overview_result = self.validate_overview(overview)
        if not overview_result.is_valid:
            result.add_error("Company overview validation failed")
            result.errors.extend(overview_result.errors)

        # Check for shares outstanding (needed for valuation)
        if "SharesOutstanding" not in overview or not overview["SharesOutstanding"]:
            result.add_error("Shares outstanding not available")
        else:
            try:
                shares = float(overview["SharesOutstanding"])
                if shares <= 0:
                    result.add_error("Invalid shares outstanding value")
            except (ValueError, TypeError):
                result.add_error("Invalid shares outstanding format")

        # Check income statement data
        if "annualReports" not in income_statement:
            result.add_error("No annual income statement data available")
        else:
            reports = income_statement["annualReports"]
            if len(reports) < min_years:
                result.add_error(
                    f"Insufficient income statement history: "
                    f"{len(reports)} years (minimum {min_years} required)"
                )
            else:
                # Check for revenue data
                revenue_count = sum(
                    1 for report in reports[:min_years]
                    if "totalRevenue" in report and report["totalRevenue"]
                )
                if revenue_count < min_years:
                    result.add_error(
                        f"Incomplete revenue data: only {revenue_count} "
                        f"of {min_years} years available"
                    )

                # Check for EBITDA or operating income
                ebitda_count = sum(
                    1 for report in reports[:min_years]
                    if "ebitda" in report and report["ebitda"]
                )
                operating_income_count = sum(
                    1 for report in reports[:min_years]
                    if "operatingIncome" in report and report["operatingIncome"]
                )

                if ebitda_count < min_years and operating_income_count < min_years:
                    result.add_warning(
                        "Limited EBITDA/operating income data - "
                        "may affect DCF accuracy"
                    )

        # Check cash flow data
        if "annualReports" not in cash_flow:
            result.add_error("No annual cash flow data available")
        else:
            reports = cash_flow["annualReports"]
            if len(reports) < min_years:
                result.add_error(
                    f"Insufficient cash flow history: "
                    f"{len(reports)} years (minimum {min_years} required)"
                )
            else:
                # Check for operating cash flow
                ocf_count = sum(
                    1 for report in reports[:min_years]
                    if "operatingCashflow" in report and report["operatingCashflow"]
                )
                if ocf_count < min_years:
                    result.add_error(
                        f"Incomplete operating cash flow data: only {ocf_count} "
                        f"of {min_years} years available"
                    )

                # Check for CapEx data
                capex_count = sum(
                    1 for report in reports[:min_years]
                    if "capitalExpenditures" in report
                    and report["capitalExpenditures"]
                )
                if capex_count < min_years:
                    result.add_warning(
                        f"Incomplete CapEx data: only {capex_count} "
                        f"of {min_years} years available"
                    )

        # Calculate data quality score
        quality_score = self.calculate_data_quality(
            overview=overview,
            income_statement=income_statement,
            cash_flow=cash_flow,
        )
        result.quality_score = quality_score

        # Warn if quality is low
        if quality_score < 50:
            result.add_warning(
                f"Low data quality score ({quality_score:.1f}/100) - "
                "DCF results may be unreliable"
            )
        elif quality_score < 70:
            result.add_warning(
                f"Moderate data quality score ({quality_score:.1f}/100)"
            )

        result.details["data_quality"] = quality_score
        result.details["min_years_required"] = min_years

        return result

    def validate_all(
        self,
        overview: Dict[str, Any],
        income_statement: Dict[str, Any],
        balance_sheet: Dict[str, Any],
        cash_flow: Dict[str, Any],
    ) -> ValidationResult:
        """
        Perform comprehensive validation of all financial data.

        Args:
            overview: Company overview data
            income_statement: Income statement data
            balance_sheet: Balance sheet data
            cash_flow: Cash flow statement data

        Returns:
            ValidationResult with comprehensive validation status
        """
        self.reset()
        result = ValidationResult(is_valid=True)

        # Validate each API response
        api_validations = [
            ("Overview", overview),
            ("Income Statement", income_statement),
            ("Balance Sheet", balance_sheet),
            ("Cash Flow", cash_flow),
        ]

        for name, data in api_validations:
            api_result = self.validate_api_response(data, name)
            if not api_result.is_valid:
                result.is_valid = False
                result.errors.extend(api_result.errors)
            result.warnings.extend(api_result.warnings)

        # Check DCF prerequisites
        dcf_result = self.check_dcf_prerequisites(
            overview, income_statement, cash_flow
        )
        if not dcf_result.is_valid:
            result.is_valid = False
            result.errors.extend(dcf_result.errors)
        result.warnings.extend(dcf_result.warnings)
        result.quality_score = dcf_result.quality_score

        # Consolidate details
        result.details.update(dcf_result.details)

        return result
