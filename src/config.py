"""
Configuration module for DCF analysis
Handles all DCF assumptions and parameters
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class DCFConfig:
    """
    Configuration class containing all DCF valuation assumptions and parameters.

    Attributes:
        wacc: Weighted Average Cost of Capital (as decimal, e.g., 0.10 for 10%)
        terminal_growth_rate: Long-term growth rate for terminal value (as decimal)
        tax_rate: Corporate tax rate (as decimal)
        projection_years: Number of years to project cash flows
        risk_free_rate: Risk-free rate for CAPM calculations (as decimal)
        market_risk_premium: Expected market return above risk-free rate (as decimal)
        debt_ratio: Target debt-to-equity ratio
        cost_of_debt: After-tax cost of debt (as decimal)
        sector_growth_rates: Dictionary of sector-specific terminal growth rates
        conservative_mode: If True, apply more conservative assumptions
        margin_of_safety: Discount percentage for valuation (as decimal)
    """

    wacc: float = 0.10
    terminal_growth_rate: float = 0.025
    tax_rate: float = 0.21
    projection_years: int = 5
    risk_free_rate: float = 0.045
    market_risk_premium: float = 0.085
    debt_ratio: float = 0.30
    cost_of_debt: float = 0.05
    sector_growth_rates: Dict[str, float] = field(default_factory=dict)
    conservative_mode: bool = False
    margin_of_safety: float = 0.20

    def __post_init__(self):
        """Validate configuration parameters after initialization."""
        self._validate_parameters()

        # Initialize sector growth rates if not provided
        if not self.sector_growth_rates:
            self.sector_growth_rates = get_sector_growth_rates()

    def _validate_parameters(self) -> None:
        """
        Validate that all configuration parameters are within reasonable ranges.

        Raises:
            ValueError: If any parameter is invalid
        """
        if not 0 <= self.wacc <= 1:
            raise ValueError(f"WACC must be between 0 and 1, got {self.wacc}")

        if not -0.05 <= self.terminal_growth_rate <= 0.10:
            raise ValueError(
                f"Terminal growth rate should be between -5% and 10%, got {self.terminal_growth_rate}"
            )

        if not 0 <= self.tax_rate <= 1:
            raise ValueError(f"Tax rate must be between 0 and 1, got {self.tax_rate}")

        if not 1 <= self.projection_years <= 20:
            raise ValueError(
                f"Projection years must be between 1 and 20, got {self.projection_years}"
            )

        if not 0 <= self.risk_free_rate <= 0.20:
            raise ValueError(
                f"Risk-free rate must be between 0 and 20%, got {self.risk_free_rate}"
            )

        if not 0 <= self.market_risk_premium <= 0.30:
            raise ValueError(
                f"Market risk premium must be between 0 and 30%, got {self.market_risk_premium}"
            )

        if not 0 <= self.debt_ratio <= 5:
            raise ValueError(f"Debt ratio must be between 0 and 5, got {self.debt_ratio}")

        if not 0 <= self.cost_of_debt <= 0.50:
            raise ValueError(
                f"Cost of debt must be between 0 and 50%, got {self.cost_of_debt}"
            )

        if not 0 <= self.margin_of_safety <= 0.90:
            raise ValueError(
                f"Margin of safety must be between 0 and 90%, got {self.margin_of_safety}"
            )

    def get_terminal_growth_rate(self, sector: Optional[str] = None) -> float:
        """
        Get the appropriate terminal growth rate for a given sector.

        Args:
            sector: Industry sector name. If None, returns default rate.

        Returns:
            Terminal growth rate as decimal
        """
        if sector and sector in self.sector_growth_rates:
            return self.sector_growth_rates[sector]
        return self.terminal_growth_rate

    def apply_conservative_adjustments(self) -> None:
        """
        Apply more conservative assumptions if conservative_mode is enabled.
        This reduces growth rates and increases discount rates.
        """
        if self.conservative_mode:
            # Increase WACC by 1%
            self.wacc = min(self.wacc + 0.01, 0.20)

            # Reduce terminal growth rate by 0.5%
            self.terminal_growth_rate = max(self.terminal_growth_rate - 0.005, 0.015)

            # Increase margin of safety by 10%
            self.margin_of_safety = min(self.margin_of_safety + 0.10, 0.50)

            # Reduce sector growth rates
            for sector in self.sector_growth_rates:
                self.sector_growth_rates[sector] = max(
                    self.sector_growth_rates[sector] - 0.005, 0.015
                )


def get_sector_growth_rates() -> Dict[str, float]:
    """
    Get sector-specific terminal growth rates.

    Returns:
        Dictionary mapping sector names to terminal growth rates (as decimals)

    Notes:
        - Technology sectors typically have higher growth rates
        - Mature industries have lower growth rates
        - Rates are designed to be sustainable long-term (2-5%)
    """
    return {
        # Technology
        "Technology": 0.035,
        "Software": 0.040,
        "Semiconductors": 0.035,
        "Internet": 0.038,
        "Cloud Computing": 0.040,
        "Artificial Intelligence": 0.045,
        "Cybersecurity": 0.040,

        # Healthcare
        "Healthcare": 0.030,
        "Biotechnology": 0.035,
        "Pharmaceuticals": 0.028,
        "Medical Devices": 0.030,
        "Healthcare Services": 0.030,

        # Financial Services
        "Financial Services": 0.025,
        "Banking": 0.023,
        "Insurance": 0.024,
        "Asset Management": 0.026,
        "FinTech": 0.035,

        # Consumer
        "Consumer Discretionary": 0.027,
        "Consumer Staples": 0.023,
        "E-commerce": 0.038,
        "Retail": 0.024,
        "Luxury Goods": 0.028,

        # Industrial
        "Industrials": 0.025,
        "Aerospace & Defense": 0.027,
        "Construction": 0.024,
        "Manufacturing": 0.024,

        # Energy & Materials
        "Energy": 0.022,
        "Renewable Energy": 0.035,
        "Oil & Gas": 0.020,
        "Materials": 0.023,
        "Mining": 0.022,

        # Utilities & Real Estate
        "Utilities": 0.020,
        "Real Estate": 0.022,
        "REITs": 0.023,

        # Telecom & Media
        "Telecommunications": 0.022,
        "Media & Entertainment": 0.026,
        "Streaming": 0.032,

        # Other
        "Automotive": 0.024,
        "Transportation": 0.025,
        "Logistics": 0.027,
        "Agriculture": 0.023,

        # Default for unknown sectors
        "Other": 0.025,
    }


def load_config() -> DCFConfig:
    """
    Load DCF configuration from environment variables.

    Environment Variables:
        DCF_WACC: Weighted Average Cost of Capital (default: 0.10)
        DCF_TERMINAL_GROWTH: Terminal growth rate (default: 0.025)
        DCF_TAX_RATE: Corporate tax rate (default: 0.21)
        DCF_PROJECTION_YEARS: Number of projection years (default: 5)
        DCF_RISK_FREE_RATE: Risk-free rate (default: 0.045)
        DCF_MARKET_RISK_PREMIUM: Market risk premium (default: 0.085)
        DCF_DEBT_RATIO: Target debt-to-equity ratio (default: 0.30)
        DCF_COST_OF_DEBT: After-tax cost of debt (default: 0.05)
        DCF_CONSERVATIVE_MODE: Enable conservative mode (default: False)
        DCF_MARGIN_OF_SAFETY: Margin of safety discount (default: 0.20)

    Returns:
        DCFConfig instance with parameters loaded from environment or defaults

    Raises:
        ValueError: If any environment variable contains an invalid value
    """
    try:
        config = DCFConfig(
            wacc=float(os.getenv("DCF_WACC", "0.10")),
            terminal_growth_rate=float(os.getenv("DCF_TERMINAL_GROWTH", "0.025")),
            tax_rate=float(os.getenv("DCF_TAX_RATE", "0.21")),
            projection_years=int(os.getenv("DCF_PROJECTION_YEARS", "5")),
            risk_free_rate=float(os.getenv("DCF_RISK_FREE_RATE", "0.045")),
            market_risk_premium=float(os.getenv("DCF_MARKET_RISK_PREMIUM", "0.085")),
            debt_ratio=float(os.getenv("DCF_DEBT_RATIO", "0.30")),
            cost_of_debt=float(os.getenv("DCF_COST_OF_DEBT", "0.05")),
            conservative_mode=os.getenv("DCF_CONSERVATIVE_MODE", "False").lower() == "true",
            margin_of_safety=float(os.getenv("DCF_MARGIN_OF_SAFETY", "0.20")),
        )

        # Apply conservative adjustments if enabled
        if config.conservative_mode:
            config.apply_conservative_adjustments()

        return config

    except (ValueError, TypeError) as e:
        raise ValueError(f"Error loading configuration from environment: {str(e)}")


def get_default_config() -> DCFConfig:
    """
    Get a DCFConfig instance with default values.

    Returns:
        DCFConfig instance with default parameters
    """
    return DCFConfig()
