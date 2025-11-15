"""
Financial Data Collector Module for DCF Analysis Tool

This module provides asynchronous data collection from Alpha Vantage API
for comprehensive DCF (Discounted Cash Flow) analysis.
"""

import asyncio
import os
from typing import Dict, Any, Optional
import aiohttp


class FinancialDataCollector:
    """
    Asynchronous financial data collector using Alpha Vantage API.

    This class fetches comprehensive financial data including company overview,
    income statements, balance sheets, cash flow statements, and current quotes
    using parallel async HTTP requests for optimal performance.
    """

    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, api_key: Optional[str] = None, timeout: int = 30):
        """
        Initialize the FinancialDataCollector.

        Args:
            api_key: Alpha Vantage API key. If None, will attempt to load from
                    ALPHA_VANTAGE_API_KEY environment variable
            timeout: Request timeout in seconds (default: 30)

        Raises:
            ValueError: If no API key is provided and none found in environment
        """
        self.api_key = api_key or os.getenv('ALPHA_VANTAGE_API_KEY')
        if not self.api_key:
            raise ValueError(
                "API key required. Provide via api_key parameter or "
                "set ALPHA_VANTAGE_API_KEY environment variable"
            )
        self.timeout = aiohttp.ClientTimeout(total=timeout)

    async def fetch_all_data(self, ticker: str) -> Dict[str, Any]:
        """
        Fetch all financial data for a given ticker in parallel.

        Makes 5 parallel API calls to Alpha Vantage:
        1. OVERVIEW - Company overview and fundamental data
        2. INCOME_STATEMENT - Annual and quarterly income statements
        3. BALANCE_SHEET - Annual and quarterly balance sheets
        4. CASH_FLOW - Annual and quarterly cash flow statements
        5. GLOBAL_QUOTE - Current price quote and trading data

        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'MSFT')

        Returns:
            Dictionary containing all fetched data with keys:
            - overview: Company overview data
            - income_statement: Income statement data
            - balance_sheet: Balance sheet data
            - cash_flow: Cash flow statement data
            - quote: Current price quote data
            - errors: Dictionary of any errors encountered per endpoint

        Example:
            >>> collector = FinancialDataCollector(config)
            >>> data = await collector.fetch_all_data('AAPL')
            >>> print(data['overview']['Name'])
        """
        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            # Execute all API calls in parallel using asyncio.gather
            results = await asyncio.gather(
                self._get_overview(session, ticker),
                self._get_income_statement(session, ticker),
                self._get_balance_sheet(session, ticker),
                self._get_cash_flow(session, ticker),
                self._get_quote(session, ticker),
                return_exceptions=True
            )

            # Parse results and handle any exceptions
            overview, income_statement, balance_sheet, cash_flow, quote = results

            return {
                'ticker': ticker,
                'overview': overview if not isinstance(overview, Exception) else None,
                'income_statement': income_statement if not isinstance(income_statement, Exception) else None,
                'balance_sheet': balance_sheet if not isinstance(balance_sheet, Exception) else None,
                'cash_flow': cash_flow if not isinstance(cash_flow, Exception) else None,
                'quote': quote if not isinstance(quote, Exception) else None,
                'errors': {
                    'overview': str(overview) if isinstance(overview, Exception) else None,
                    'income_statement': str(income_statement) if isinstance(income_statement, Exception) else None,
                    'balance_sheet': str(balance_sheet) if isinstance(balance_sheet, Exception) else None,
                    'cash_flow': str(cash_flow) if isinstance(cash_flow, Exception) else None,
                    'quote': str(quote) if isinstance(quote, Exception) else None,
                }
            }

    async def _get_overview(self, session: aiohttp.ClientSession, ticker: str) -> Dict[str, Any]:
        """
        Fetch company overview data from Alpha Vantage.

        Args:
            session: Active aiohttp ClientSession
            ticker: Stock ticker symbol

        Returns:
            Dictionary containing company overview data

        Raises:
            aiohttp.ClientError: For HTTP request failures
            asyncio.TimeoutError: For request timeout
            ValueError: For invalid API response
        """
        params = {
            'function': 'OVERVIEW',
            'symbol': ticker,
            'apikey': self.api_key
        }
        return await self._make_request(session, params, 'OVERVIEW')

    async def _get_income_statement(self, session: aiohttp.ClientSession, ticker: str) -> Dict[str, Any]:
        """
        Fetch income statement data from Alpha Vantage.

        Args:
            session: Active aiohttp ClientSession
            ticker: Stock ticker symbol

        Returns:
            Dictionary containing annual and quarterly income statements

        Raises:
            aiohttp.ClientError: For HTTP request failures
            asyncio.TimeoutError: For request timeout
            ValueError: For invalid API response
        """
        params = {
            'function': 'INCOME_STATEMENT',
            'symbol': ticker,
            'apikey': self.api_key
        }
        return await self._make_request(session, params, 'INCOME_STATEMENT')

    async def _get_balance_sheet(self, session: aiohttp.ClientSession, ticker: str) -> Dict[str, Any]:
        """
        Fetch balance sheet data from Alpha Vantage.

        Args:
            session: Active aiohttp ClientSession
            ticker: Stock ticker symbol

        Returns:
            Dictionary containing annual and quarterly balance sheets

        Raises:
            aiohttp.ClientError: For HTTP request failures
            asyncio.TimeoutError: For request timeout
            ValueError: For invalid API response
        """
        params = {
            'function': 'BALANCE_SHEET',
            'symbol': ticker,
            'apikey': self.api_key
        }
        return await self._make_request(session, params, 'BALANCE_SHEET')

    async def _get_cash_flow(self, session: aiohttp.ClientSession, ticker: str) -> Dict[str, Any]:
        """
        Fetch cash flow statement data from Alpha Vantage.

        Args:
            session: Active aiohttp ClientSession
            ticker: Stock ticker symbol

        Returns:
            Dictionary containing annual and quarterly cash flow statements

        Raises:
            aiohttp.ClientError: For HTTP request failures
            asyncio.TimeoutError: For request timeout
            ValueError: For invalid API response
        """
        params = {
            'function': 'CASH_FLOW',
            'symbol': ticker,
            'apikey': self.api_key
        }
        return await self._make_request(session, params, 'CASH_FLOW')

    async def _get_quote(self, session: aiohttp.ClientSession, ticker: str) -> Dict[str, Any]:
        """
        Fetch current price quote from Alpha Vantage.

        Args:
            session: Active aiohttp ClientSession
            ticker: Stock ticker symbol

        Returns:
            Dictionary containing current price quote and trading data

        Raises:
            aiohttp.ClientError: For HTTP request failures
            asyncio.TimeoutError: For request timeout
            ValueError: For invalid API response
        """
        params = {
            'function': 'GLOBAL_QUOTE',
            'symbol': ticker,
            'apikey': self.api_key
        }
        return await self._make_request(session, params, 'GLOBAL_QUOTE')

    async def _make_request(
        self,
        session: aiohttp.ClientSession,
        params: Dict[str, str],
        endpoint_name: str
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to Alpha Vantage API with error handling.

        Args:
            session: Active aiohttp ClientSession
            params: Query parameters for the API request
            endpoint_name: Name of the endpoint for error reporting

        Returns:
            Parsed JSON response from the API

        Raises:
            aiohttp.ClientError: For HTTP request failures
            asyncio.TimeoutError: For request timeout
            ValueError: For invalid API response or API errors
        """
        try:
            async with session.get(self.BASE_URL, params=params) as response:
                # Check for HTTP errors
                response.raise_for_status()

                # Parse JSON response
                data = await response.json()

                # Check for API-level errors
                if 'Error Message' in data:
                    raise ValueError(f"API Error ({endpoint_name}): {data['Error Message']}")

                if 'Note' in data:
                    # API rate limit exceeded
                    raise ValueError(f"API Rate Limit ({endpoint_name}): {data['Note']}")

                if 'Information' in data:
                    # API information message (usually rate limiting)
                    raise ValueError(f"API Info ({endpoint_name}): {data['Information']}")

                # Validate that we got actual data
                if not data or len(data) == 0:
                    raise ValueError(f"Empty response from {endpoint_name}")

                return data

        except aiohttp.ClientError as e:
            raise aiohttp.ClientError(f"HTTP Error ({endpoint_name}): {str(e)}")

        except asyncio.TimeoutError as e:
            raise asyncio.TimeoutError(f"Request timeout ({endpoint_name}): {str(e)}")

        except ValueError as e:
            # Re-raise ValueError with context
            raise

        except Exception as e:
            # Catch any other unexpected errors
            raise RuntimeError(f"Unexpected error ({endpoint_name}): {str(e)}")


# Example usage
async def main():
    """Example usage of FinancialDataCollector."""
    # Initialize collector (API key loaded from environment variable)
    collector = FinancialDataCollector()

    # Or provide API key explicitly:
    # collector = FinancialDataCollector(api_key="your_api_key_here", timeout=30)

    # Fetch data for Apple Inc.
    data = await collector.fetch_all_data('AAPL')

    # Check for errors
    if any(data['errors'].values()):
        print("Errors encountered:")
        for endpoint, error in data['errors'].items():
            if error:
                print(f"  {endpoint}: {error}")

    # Access the data
    if data['overview']:
        print(f"\nCompany: {data['overview'].get('Name', 'N/A')}")
        print(f"Sector: {data['overview'].get('Sector', 'N/A')}")

    if data['quote']:
        quote_data = data['quote'].get('Global Quote', {})
        print(f"Current Price: ${quote_data.get('05. price', 'N/A')}")


if __name__ == "__main__":
    # Run the example
    asyncio.run(main())
