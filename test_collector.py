"""
Unit tests for the FinancialDataCollector module.

This script validates the collector's functionality without making actual API calls.
"""

import asyncio
from unittest.mock import AsyncMock, Mock, patch
from src.collector import FinancialDataCollector


async def test_collector_initialization():
    """Test that the collector initializes correctly."""
    collector = FinancialDataCollector(api_key="test_key_123", timeout=30)

    assert collector.api_key == "test_key_123"
    assert collector.BASE_URL == "https://www.alphavantage.co/query"

    print("Test 1 PASSED: Collector initializes correctly")


async def test_fetch_all_data_structure():
    """Test that fetch_all_data returns the correct structure."""
    collector = FinancialDataCollector(api_key="test_key")

    # Mock the private methods
    mock_overview = {'Name': 'Test Company', 'Symbol': 'TEST'}
    mock_income = {'annualReports': [{'totalRevenue': '1000000'}]}
    mock_balance = {'annualReports': [{'totalAssets': '5000000'}]}
    mock_cash = {'annualReports': [{'operatingCashflow': '500000'}]}
    mock_quote = {'Global Quote': {'05. price': '150.00'}}

    with patch.object(collector, '_get_overview', return_value=mock_overview), \
         patch.object(collector, '_get_income_statement', return_value=mock_income), \
         patch.object(collector, '_get_balance_sheet', return_value=mock_balance), \
         patch.object(collector, '_get_cash_flow', return_value=mock_cash), \
         patch.object(collector, '_get_quote', return_value=mock_quote):

        data = await collector.fetch_all_data('TEST')

        # Verify structure
        assert 'ticker' in data
        assert 'overview' in data
        assert 'income_statement' in data
        assert 'balance_sheet' in data
        assert 'cash_flow' in data
        assert 'quote' in data
        assert 'errors' in data

        # Verify data
        assert data['ticker'] == 'TEST'
        assert data['overview'] == mock_overview
        assert data['income_statement'] == mock_income
        assert data['balance_sheet'] == mock_balance
        assert data['cash_flow'] == mock_cash
        assert data['quote'] == mock_quote

        # Verify no errors
        assert all(error is None for error in data['errors'].values())

        print("Test 2 PASSED: fetch_all_data returns correct structure")


async def test_error_handling():
    """Test that errors are handled gracefully."""
    collector = FinancialDataCollector(api_key="test_key")

    # Mock one successful call and one error
    mock_overview = {'Name': 'Test Company'}
    mock_error = Exception("API Error: Rate limit exceeded")

    with patch.object(collector, '_get_overview', return_value=mock_overview), \
         patch.object(collector, '_get_income_statement', side_effect=mock_error), \
         patch.object(collector, '_get_balance_sheet', return_value={}), \
         patch.object(collector, '_get_cash_flow', return_value={}), \
         patch.object(collector, '_get_quote', return_value={}):

        data = await collector.fetch_all_data('TEST')

        # Verify overview succeeded
        assert data['overview'] == mock_overview
        assert data['errors']['overview'] is None

        # Verify income_statement failed
        assert data['income_statement'] is None
        assert data['errors']['income_statement'] is not None
        assert 'API Error' in data['errors']['income_statement']

        print("Test 3 PASSED: Errors handled gracefully")


async def test_api_parameters():
    """Test that API parameters are constructed correctly."""
    collector = FinancialDataCollector(api_key="test_api_key_456")

    # Test parameter construction for each endpoint
    test_cases = [
        ('_get_overview', 'OVERVIEW'),
        ('_get_income_statement', 'INCOME_STATEMENT'),
        ('_get_balance_sheet', 'BALANCE_SHEET'),
        ('_get_cash_flow', 'CASH_FLOW'),
        ('_get_quote', 'GLOBAL_QUOTE'),
    ]

    for method_name, function_name in test_cases:
        # Mock _make_request to capture parameters
        async def mock_make_request(session, params, endpoint_name):
            assert params['function'] == function_name
            assert params['symbol'] == 'AAPL'
            assert params['apikey'] == 'test_api_key_456'
            return {'test': 'data'}

        with patch.object(collector, '_make_request', side_effect=mock_make_request):
            mock_session = Mock()
            method = getattr(collector, method_name)
            await method(mock_session, 'AAPL')

    print("Test 4 PASSED: API parameters constructed correctly")


async def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("Running FinancialDataCollector Tests")
    print("=" * 80 + "\n")

    await test_collector_initialization()
    await test_fetch_all_data_structure()
    await test_error_handling()
    await test_api_parameters()

    print("\n" + "=" * 80)
    print("All tests PASSED!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    asyncio.run(run_all_tests())
