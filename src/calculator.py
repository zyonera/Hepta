"""
DCF Calculation Engine
Implements comprehensive Discounted Cash Flow valuation methodology
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class Recommendation(str, Enum):
    """Investment recommendation categories"""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"


class Confidence(str, Enum):
    """Confidence levels for valuation"""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


@dataclass
class ProjectedYear:
    """Holds one year of projected financials"""
    year: int
    revenue: float
    ebitda: float
    capex: float
    nwc_change: float
    fcf: float
    growth_rate: float

    def __post_init__(self):
        """Validate projected year data"""
        if self.year < 0:
            raise ValueError(f"Invalid year: {self.year}")
        if self.growth_rate < -1.0 or self.growth_rate > 10.0:
            logger.warning(f"Unusual growth rate in year {self.year}: {self.growth_rate:.2%}")


@dataclass
class DCFValuation:
    """Complete DCF valuation results"""
    # WACC and Terminal Growth
    wacc: float
    terminal_growth_rate: float

    # Projected Cash Flows
    projected_fcfs: List[ProjectedYear]

    # Discounted Cash Flows
    discounted_cash_flows: List[float]
    pv_of_fcfs: float

    # Terminal Value
    terminal_value: float
    pv_terminal_value: float

    # Valuation Metrics
    enterprise_value: float
    equity_value: float
    intrinsic_value_per_share: float

    # Market Comparison
    current_market_price: float
    upside_downside_pct: float

    # Recommendation
    recommendation: Recommendation
    confidence: Confidence

    # Sensitivity Analysis
    sensitivity_matrix: Dict[str, Dict[str, float]] = field(default_factory=dict)

    def __post_init__(self):
        """Validate DCF valuation results"""
        if self.wacc <= 0 or self.wacc > 1:
            raise ValueError(f"Invalid WACC: {self.wacc:.2%}")
        if self.terminal_growth_rate < 0 or self.terminal_growth_rate >= self.wacc:
            raise ValueError(
                f"Terminal growth ({self.terminal_growth_rate:.2%}) must be less than WACC ({self.wacc:.2%})"
            )
        if self.enterprise_value < 0:
            logger.warning(f"Negative enterprise value: {self.enterprise_value:,.0f}")


@dataclass
class CompanyFinancials:
    """Company financial data required for DCF"""
    # Company Info
    ticker: str
    company_name: str
    sector: str

    # Income Statement (TTM or Latest Year)
    revenue: float
    ebitda: float
    operating_income: float
    interest_expense: float
    tax_rate: float
    net_income: float

    # Cash Flow Statement
    operating_cash_flow: float
    capex: float
    free_cash_flow: float

    # Balance Sheet
    total_debt: float
    cash_and_equivalents: float
    total_equity: float
    working_capital: float

    # Market Data
    shares_outstanding: float
    current_market_price: float
    market_cap: float
    beta: float

    # Growth Metrics (Historical)
    revenue_growth_1y: Optional[float] = None
    revenue_growth_3y: Optional[float] = None
    revenue_growth_5y: Optional[float] = None

    # Margins
    ebitda_margin: Optional[float] = None
    operating_margin: Optional[float] = None
    fcf_margin: Optional[float] = None

    def __post_init__(self):
        """Calculate derived metrics if not provided"""
        if self.ebitda_margin is None and self.revenue > 0:
            self.ebitda_margin = self.ebitda / self.revenue

        if self.operating_margin is None and self.revenue > 0:
            self.operating_margin = self.operating_income / self.revenue

        if self.fcf_margin is None and self.revenue > 0:
            self.fcf_margin = self.free_cash_flow / self.revenue


@dataclass
class DCFConfig:
    """Configuration parameters for DCF calculation"""
    # Projection Period
    projection_years: int = 10

    # Market Assumptions
    risk_free_rate: float = 0.042  # 10-year Treasury yield
    market_risk_premium: float = 0.08  # Historical equity risk premium

    # Terminal Value
    terminal_growth_rate: Optional[float] = None  # If None, use sector-specific

    # Growth Assumptions
    use_declining_growth: bool = True
    min_terminal_growth: float = 0.025
    max_terminal_growth: float = 0.04

    # WACC Calculation
    target_debt_ratio: Optional[float] = None  # If None, use current capital structure

    # Recommendation Thresholds (upside/downside %)
    strong_buy_threshold: float = 0.30  # 30%+ upside
    buy_threshold: float = 0.15  # 15%+ upside
    hold_threshold_upper: float = 0.10  # 10% upside
    hold_threshold_lower: float = -0.10  # -10% downside
    sell_threshold: float = -0.20  # -20%+ downside

    # Sensitivity Analysis
    wacc_range: Tuple[float, float] = (-0.02, 0.02)  # +/- 2%
    terminal_growth_range: Tuple[float, float] = (-0.01, 0.01)  # +/- 1%

    def __post_init__(self):
        """Validate configuration"""
        if self.projection_years < 5 or self.projection_years > 15:
            raise ValueError(f"Projection years must be between 5-15, got {self.projection_years}")

        if self.risk_free_rate < 0 or self.risk_free_rate > 0.20:
            raise ValueError(f"Invalid risk-free rate: {self.risk_free_rate:.2%}")

        if self.market_risk_premium < 0 or self.market_risk_premium > 0.20:
            raise ValueError(f"Invalid market risk premium: {self.market_risk_premium:.2%}")


class DCFCalculator:
    """
    Comprehensive DCF Valuation Calculator

    Implements a complete 7-step DCF methodology:
    1. Project Free Cash Flows
    2. Calculate WACC
    3. Calculate Terminal Value
    4. Discount Cash Flows to Present Value
    5. Calculate Enterprise Value
    6. Calculate Equity Value
    7. Derive Intrinsic Value per Share
    """

    # Sector-specific terminal growth rates
    SECTOR_TERMINAL_GROWTH = {
        "Technology": 0.035,
        "Healthcare": 0.035,
        "Consumer Discretionary": 0.030,
        "Consumer Staples": 0.025,
        "Financials": 0.030,
        "Industrials": 0.028,
        "Energy": 0.025,
        "Materials": 0.025,
        "Real Estate": 0.028,
        "Utilities": 0.023,
        "Communication Services": 0.032,
        "Default": 0.030
    }

    def __init__(self, config: DCFConfig):
        """
        Initialize DCF Calculator

        Args:
            config: DCF configuration parameters
        """
        self.config = config
        logger.info(f"DCF Calculator initialized with {config.projection_years}-year projection")

    def calculate_dcf(self, financials: CompanyFinancials) -> DCFValuation:
        """
        Main DCF calculation method

        Args:
            financials: Company financial data

        Returns:
            Complete DCF valuation results

        Raises:
            ValueError: If financial data is invalid or insufficient
        """
        logger.info(f"Starting DCF valuation for {financials.ticker} - {financials.company_name}")

        # Validate inputs
        self._validate_financials(financials)

        try:
            # Step 1 & 2: Calculate WACC
            wacc = self._calculate_wacc(financials)
            logger.info(f"WACC calculated: {wacc:.2%}")

            # Step 3: Project Free Cash Flows
            projected_fcfs = self._project_fcf(financials)
            logger.info(f"Projected {len(projected_fcfs)} years of FCF")

            # Get terminal growth rate
            terminal_growth = self._get_terminal_growth(financials.sector)
            logger.info(f"Terminal growth rate: {terminal_growth:.2%}")

            # Step 4: Discount Cash Flows
            discounted_cash_flows = self._discount_cash_flows(projected_fcfs, wacc)
            pv_of_fcfs = sum(discounted_cash_flows)
            logger.info(f"PV of projected FCFs: ${pv_of_fcfs:,.0f}")

            # Step 5: Calculate Terminal Value
            final_fcf = projected_fcfs[-1].fcf
            terminal_value = self._calculate_terminal_value(final_fcf, wacc, terminal_growth)

            # Discount terminal value to present
            pv_terminal_value = terminal_value / ((1 + wacc) ** len(projected_fcfs))
            logger.info(f"Terminal Value: ${terminal_value:,.0f}, PV: ${pv_terminal_value:,.0f}")

            # Step 6: Calculate Enterprise Value
            enterprise_value = pv_of_fcfs + pv_terminal_value
            logger.info(f"Enterprise Value: ${enterprise_value:,.0f}")

            # Step 7: Calculate Equity Value
            equity_value = enterprise_value + financials.cash_and_equivalents - financials.total_debt
            logger.info(f"Equity Value: ${equity_value:,.0f}")

            # Calculate intrinsic value per share
            if financials.shares_outstanding <= 0:
                raise ValueError("Shares outstanding must be positive")

            intrinsic_value_per_share = equity_value / financials.shares_outstanding

            # Calculate upside/downside
            upside_downside_pct = (
                (intrinsic_value_per_share - financials.current_market_price) /
                financials.current_market_price
            )

            logger.info(
                f"Intrinsic Value: ${intrinsic_value_per_share:.2f} vs "
                f"Market Price: ${financials.current_market_price:.2f} "
                f"({upside_downside_pct:+.2%})"
            )

            # Generate recommendation
            recommendation = self._generate_recommendation(upside_downside_pct)
            confidence = self._assess_confidence(financials, projected_fcfs)

            # Sensitivity analysis
            sensitivity_matrix = self._sensitivity_analysis(
                projected_fcfs, financials, wacc, terminal_growth
            )

            return DCFValuation(
                wacc=wacc,
                terminal_growth_rate=terminal_growth,
                projected_fcfs=projected_fcfs,
                discounted_cash_flows=discounted_cash_flows,
                pv_of_fcfs=pv_of_fcfs,
                terminal_value=terminal_value,
                pv_terminal_value=pv_terminal_value,
                enterprise_value=enterprise_value,
                equity_value=equity_value,
                intrinsic_value_per_share=intrinsic_value_per_share,
                current_market_price=financials.current_market_price,
                upside_downside_pct=upside_downside_pct,
                recommendation=recommendation,
                confidence=confidence,
                sensitivity_matrix=sensitivity_matrix
            )

        except Exception as e:
            logger.error(f"DCF calculation failed for {financials.ticker}: {str(e)}")
            raise

    def _validate_financials(self, financials: CompanyFinancials) -> None:
        """
        Validate financial data completeness and reasonableness

        Args:
            financials: Company financial data

        Raises:
            ValueError: If data is invalid or insufficient
        """
        if financials.revenue <= 0:
            raise ValueError("Revenue must be positive")

        if financials.shares_outstanding <= 0:
            raise ValueError("Shares outstanding must be positive")

        if financials.current_market_price <= 0:
            raise ValueError("Current market price must be positive")

        if financials.total_equity <= 0:
            logger.warning(f"Negative or zero equity for {financials.ticker}")

        # Check for reasonable tax rate
        if financials.tax_rate < 0 or financials.tax_rate > 0.5:
            logger.warning(f"Unusual tax rate: {financials.tax_rate:.2%}")

        # Check beta reasonableness
        if financials.beta < 0 or financials.beta > 3:
            logger.warning(f"Unusual beta: {financials.beta}")

    def _project_fcf(self, financials: CompanyFinancials) -> List[ProjectedYear]:
        """
        Project free cash flows for the projection period

        Methodology:
        - Start with historical revenue growth
        - Apply declining growth schedule if configured
        - Project revenue, EBITDA, CapEx, NWC changes
        - Calculate FCF for each year

        Args:
            financials: Company financial data

        Returns:
            List of projected years
        """
        projected_years = []

        # Determine initial growth rate (weighted average of historical rates)
        initial_growth = self._estimate_initial_growth(financials)
        terminal_growth = self._get_terminal_growth(financials.sector)

        logger.info(f"Initial growth: {initial_growth:.2%}, Terminal growth: {terminal_growth:.2%}")

        # Current year as base
        current_revenue = financials.revenue
        current_ebitda = financials.ebitda

        for year in range(1, self.config.projection_years + 1):
            # Calculate growth rate for this year
            if self.config.use_declining_growth:
                # Linear interpolation from initial to terminal growth
                progress = (year - 1) / (self.config.projection_years - 1)
                growth_rate = initial_growth - (initial_growth - terminal_growth) * progress
            else:
                # Use constant initial growth
                growth_rate = initial_growth if year <= 5 else terminal_growth

            # Project revenue
            revenue = current_revenue * (1 + growth_rate)

            # Project EBITDA (maintain or slightly improve margin)
            ebitda_margin = financials.ebitda_margin or (financials.ebitda / financials.revenue)
            # Assume slight margin improvement in early years, stabilization later
            margin_improvement = 0.001 if year <= 3 else 0  # 10 bps improvement
            projected_ebitda_margin = min(ebitda_margin + margin_improvement, 0.5)  # Cap at 50%
            ebitda = revenue * projected_ebitda_margin

            # Project CapEx (% of revenue, declining over time)
            historical_capex_pct = abs(financials.capex) / financials.revenue
            # CapEx as % of revenue decreases slightly as company matures
            capex_pct = historical_capex_pct * (1 - 0.01 * min(year, 5))
            capex = revenue * capex_pct

            # Project NWC change (% of revenue change)
            revenue_change = revenue - current_revenue
            nwc_change_pct = 0.05  # Assume 5% of incremental revenue goes to NWC
            nwc_change = revenue_change * nwc_change_pct

            # Calculate NOPAT (Net Operating Profit After Tax)
            # EBITDA -> EBIT (approximate D&A as % of revenue)
            da_rate = 0.03  # Assume D&A is 3% of revenue
            ebit = ebitda - (revenue * da_rate)
            nopat = ebit * (1 - financials.tax_rate)

            # Calculate FCF = NOPAT + D&A - CapEx - NWC Change
            da = revenue * da_rate
            fcf = nopat + da - capex - nwc_change

            projected_years.append(ProjectedYear(
                year=year,
                revenue=revenue,
                ebitda=ebitda,
                capex=capex,
                nwc_change=nwc_change,
                fcf=fcf,
                growth_rate=growth_rate
            ))

            # Update for next iteration
            current_revenue = revenue
            current_ebitda = ebitda

        return projected_years

    def _estimate_initial_growth(self, financials: CompanyFinancials) -> float:
        """
        Estimate initial growth rate from historical data

        Args:
            financials: Company financial data

        Returns:
            Estimated initial growth rate
        """
        growth_rates = []
        weights = []

        if financials.revenue_growth_1y is not None:
            growth_rates.append(financials.revenue_growth_1y)
            weights.append(0.5)  # Most recent gets highest weight

        if financials.revenue_growth_3y is not None:
            growth_rates.append(financials.revenue_growth_3y)
            weights.append(0.3)

        if financials.revenue_growth_5y is not None:
            growth_rates.append(financials.revenue_growth_5y)
            weights.append(0.2)

        if not growth_rates:
            # Default to sector average if no historical data
            logger.warning(f"No historical growth data, using sector terminal growth")
            return self._get_terminal_growth(financials.sector) + 0.02  # Add 2% premium

        # Weighted average
        total_weight = sum(weights)
        weighted_growth = sum(g * w for g, w in zip(growth_rates, weights)) / total_weight

        # Cap growth at reasonable levels
        weighted_growth = max(-0.20, min(weighted_growth, 0.50))  # Between -20% and 50%

        return weighted_growth

    def _calculate_wacc(self, financials: CompanyFinancials) -> float:
        """
        Calculate Weighted Average Cost of Capital (WACC)

        WACC = (E/V × Cost of Equity) + (D/V × Cost of Debt × (1 - Tax Rate))

        Where:
        - Cost of Equity = Risk-Free Rate + Beta × Market Risk Premium (CAPM)
        - Cost of Debt = Interest Expense / Total Debt
        - E = Market value of equity
        - D = Market value of debt
        - V = E + D

        Args:
            financials: Company financial data

        Returns:
            WACC as a decimal
        """
        # Calculate Cost of Equity using CAPM
        cost_of_equity = (
            self.config.risk_free_rate +
            financials.beta * self.config.market_risk_premium
        )

        # Calculate Cost of Debt
        if financials.total_debt > 0 and financials.interest_expense > 0:
            cost_of_debt = financials.interest_expense / financials.total_debt
        else:
            # Use risk-free rate + credit spread if no debt data
            cost_of_debt = self.config.risk_free_rate + 0.02  # 2% credit spread

        # After-tax cost of debt
        after_tax_cost_of_debt = cost_of_debt * (1 - financials.tax_rate)

        # Capital structure weights
        if self.config.target_debt_ratio is not None:
            # Use target capital structure
            weight_debt = self.config.target_debt_ratio
            weight_equity = 1 - self.config.target_debt_ratio
        else:
            # Use current market values
            total_value = financials.market_cap + financials.total_debt
            if total_value > 0:
                weight_equity = financials.market_cap / total_value
                weight_debt = financials.total_debt / total_value
            else:
                # Fallback to book values
                total_value = financials.total_equity + financials.total_debt
                weight_equity = financials.total_equity / total_value if total_value > 0 else 0.8
                weight_debt = 1 - weight_equity

        # Calculate WACC
        wacc = (weight_equity * cost_of_equity) + (weight_debt * after_tax_cost_of_debt)

        logger.debug(
            f"WACC Components: CoE={cost_of_equity:.2%}, "
            f"CoD={cost_of_debt:.2%}, "
            f"E/V={weight_equity:.2%}, "
            f"D/V={weight_debt:.2%}"
        )

        # Sanity check
        if wacc < 0.04 or wacc > 0.30:
            logger.warning(f"Unusual WACC calculated: {wacc:.2%}")

        return wacc

    def _calculate_terminal_value(
        self,
        final_fcf: float,
        wacc: float,
        terminal_growth: float
    ) -> float:
        """
        Calculate terminal value using Gordon Growth Model

        Terminal Value = FCF(n+1) / (WACC - g)
                       = FCF(n) × (1 + g) / (WACC - g)

        Args:
            final_fcf: Final year free cash flow
            wacc: Weighted average cost of capital
            terminal_growth: Terminal growth rate

        Returns:
            Terminal value

        Raises:
            ValueError: If terminal growth >= WACC
        """
        if terminal_growth >= wacc:
            raise ValueError(
                f"Terminal growth rate ({terminal_growth:.2%}) must be less than "
                f"WACC ({wacc:.2%})"
            )

        if final_fcf <= 0:
            logger.warning(f"Negative or zero final FCF: ${final_fcf:,.0f}")
            # Use a small positive value to avoid negative terminal value
            final_fcf = max(final_fcf, 1000)

        # Project FCF one year beyond projection period
        fcf_next_year = final_fcf * (1 + terminal_growth)

        # Gordon Growth Model
        terminal_value = fcf_next_year / (wacc - terminal_growth)

        logger.debug(
            f"Terminal Value: FCF(final)=${final_fcf:,.0f}, "
            f"FCF(n+1)=${fcf_next_year:,.0f}, "
            f"TV=${terminal_value:,.0f}"
        )

        return terminal_value

    def _discount_cash_flows(
        self,
        projected_fcfs: List[ProjectedYear],
        wacc: float
    ) -> List[float]:
        """
        Discount projected cash flows to present value

        PV = FCF / (1 + WACC)^year

        Args:
            projected_fcfs: List of projected years
            wacc: Weighted average cost of capital

        Returns:
            List of discounted cash flows
        """
        discounted_cash_flows = []

        for projected_year in projected_fcfs:
            discount_factor = (1 + wacc) ** projected_year.year
            pv = projected_year.fcf / discount_factor
            discounted_cash_flows.append(pv)

        return discounted_cash_flows

    def _generate_recommendation(self, upside_downside_pct: float) -> Recommendation:
        """
        Generate investment recommendation based on upside/downside

        Args:
            upside_downside_pct: Upside/downside percentage

        Returns:
            Investment recommendation
        """
        if upside_downside_pct >= self.config.strong_buy_threshold:
            return Recommendation.STRONG_BUY
        elif upside_downside_pct >= self.config.buy_threshold:
            return Recommendation.BUY
        elif upside_downside_pct >= self.config.hold_threshold_lower:
            return Recommendation.HOLD
        elif upside_downside_pct >= self.config.sell_threshold:
            return Recommendation.SELL
        else:
            return Recommendation.STRONG_SELL

    def _assess_confidence(
        self,
        financials: CompanyFinancials,
        projected_fcfs: List[ProjectedYear]
    ) -> Confidence:
        """
        Assess confidence level in the valuation

        Factors considered:
        - Data completeness
        - FCF stability
        - Growth rate reasonableness
        - Sector characteristics

        Args:
            financials: Company financial data
            projected_fcfs: List of projected years

        Returns:
            Confidence level
        """
        confidence_score = 100  # Start at 100

        # Deduct for missing historical growth data
        if financials.revenue_growth_1y is None:
            confidence_score -= 15
        if financials.revenue_growth_3y is None:
            confidence_score -= 10
        if financials.revenue_growth_5y is None:
            confidence_score -= 5

        # Deduct for negative or volatile FCF
        fcf_values = [pf.fcf for pf in projected_fcfs]
        if any(fcf <= 0 for fcf in fcf_values[:5]):  # Check first 5 years
            confidence_score -= 20

        # Deduct for extreme growth rates
        for pf in projected_fcfs:
            if abs(pf.growth_rate) > 0.30:  # >30% growth
                confidence_score -= 10
                break

        # Deduct for negative current FCF
        if financials.free_cash_flow <= 0:
            confidence_score -= 15

        # Assess based on score
        if confidence_score >= 75:
            return Confidence.HIGH
        elif confidence_score >= 50:
            return Confidence.MEDIUM
        else:
            return Confidence.LOW

    def _sensitivity_analysis(
        self,
        projected_fcfs: List[ProjectedYear],
        financials: CompanyFinancials,
        base_wacc: float,
        base_terminal_growth: float
    ) -> Dict[str, Dict[str, float]]:
        """
        Perform sensitivity analysis on key assumptions

        Creates a matrix showing how intrinsic value changes with:
        - Different WACC assumptions
        - Different terminal growth rate assumptions

        Args:
            projected_fcfs: Base case projected FCFs
            financials: Company financial data
            base_wacc: Base case WACC
            base_terminal_growth: Base case terminal growth rate

        Returns:
            Sensitivity matrix with intrinsic values per share
        """
        sensitivity_matrix = {}

        # Define sensitivity ranges
        wacc_adjustments = [-0.02, -0.01, 0, 0.01, 0.02]  # +/- 2%
        tg_adjustments = [-0.01, -0.005, 0, 0.005, 0.01]  # +/- 1%

        for wacc_adj in wacc_adjustments:
            wacc_key = f"WACC_{base_wacc + wacc_adj:.2%}"
            sensitivity_matrix[wacc_key] = {}

            for tg_adj in tg_adjustments:
                tg_key = f"TG_{base_terminal_growth + tg_adj:.2%}"

                # Calculate value with adjusted assumptions
                try:
                    adjusted_wacc = base_wacc + wacc_adj
                    adjusted_tg = base_terminal_growth + tg_adj

                    # Ensure terminal growth < WACC
                    if adjusted_tg >= adjusted_wacc:
                        sensitivity_matrix[wacc_key][tg_key] = 0.0
                        continue

                    # Recalculate with adjusted assumptions
                    discounted_cfs = self._discount_cash_flows(projected_fcfs, adjusted_wacc)
                    pv_fcfs = sum(discounted_cfs)

                    final_fcf = projected_fcfs[-1].fcf
                    terminal_value = self._calculate_terminal_value(
                        final_fcf, adjusted_wacc, adjusted_tg
                    )
                    pv_terminal = terminal_value / ((1 + adjusted_wacc) ** len(projected_fcfs))

                    enterprise_value = pv_fcfs + pv_terminal
                    equity_value = (
                        enterprise_value +
                        financials.cash_and_equivalents -
                        financials.total_debt
                    )
                    intrinsic_value = equity_value / financials.shares_outstanding

                    sensitivity_matrix[wacc_key][tg_key] = intrinsic_value

                except Exception as e:
                    logger.warning(
                        f"Sensitivity calculation failed for WACC={adjusted_wacc:.2%}, "
                        f"TG={adjusted_tg:.2%}: {str(e)}"
                    )
                    sensitivity_matrix[wacc_key][tg_key] = 0.0

        return sensitivity_matrix

    def _get_terminal_growth(self, sector: str) -> float:
        """
        Get sector-specific terminal growth rate

        Args:
            sector: Company sector

        Returns:
            Terminal growth rate
        """
        if self.config.terminal_growth_rate is not None:
            return self.config.terminal_growth_rate

        # Look up sector-specific rate
        terminal_growth = self.SECTOR_TERMINAL_GROWTH.get(
            sector,
            self.SECTOR_TERMINAL_GROWTH["Default"]
        )

        # Ensure within configured bounds
        terminal_growth = max(
            self.config.min_terminal_growth,
            min(terminal_growth, self.config.max_terminal_growth)
        )

        return terminal_growth
