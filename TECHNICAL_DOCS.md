# Technical Documentation - Financial Data Collector

## Architecture Overview

The `FinancialDataCollector` module is designed as a production-ready, asynchronous data collection system for financial analysis. It leverages modern Python async/await patterns and the `aiohttp` library for high-performance parallel API requests.

## Design Principles

1. **Asynchronous by Default**: All I/O operations use async/await for non-blocking execution
2. **Fail-Safe**: Errors are captured and returned rather than raised, ensuring partial data collection
3. **Parallel Execution**: All 5 API endpoints are called simultaneously using `asyncio.gather()`
4. **Type Safety**: Full type annotations for better IDE support and runtime validation
5. **Comprehensive Error Handling**: Multiple layers of error detection and reporting

## Module Structure

### Class Hierarchy

```
DCFConfig (dataclass)
    └── Configuration parameters

FinancialDataCollector
    ├── __init__(config: DCFConfig)
    ├── fetch_all_data(ticker: str) -> Dict[str, Any]
    ├── _get_overview(session, ticker) -> Dict[str, Any]
    ├── _get_income_statement(session, ticker) -> Dict[str, Any]
    ├── _get_balance_sheet(session, ticker) -> Dict[str, Any]
    ├── _get_cash_flow(session, ticker) -> Dict[str, Any]
    ├── _get_quote(session, ticker) -> Dict[str, Any]
    └── _make_request(session, params, endpoint_name) -> Dict[str, Any]
```

## API Integration

### Alpha Vantage Endpoints

The module integrates with 5 Alpha Vantage API endpoints:

1. **OVERVIEW**
   - Function: `OVERVIEW`
   - Returns: Company fundamentals, sector, market cap, P/E ratio, etc.
   - Rate: Counts as 1 request

2. **INCOME_STATEMENT**
   - Function: `INCOME_STATEMENT`
   - Returns: Annual and quarterly income statements
   - Rate: Counts as 1 request

3. **BALANCE_SHEET**
   - Function: `BALANCE_SHEET`
   - Returns: Annual and quarterly balance sheets
   - Rate: Counts as 1 request

4. **CASH_FLOW**
   - Function: `CASH_FLOW`
   - Returns: Annual and quarterly cash flow statements
   - Rate: Counts as 1 request

5. **GLOBAL_QUOTE**
   - Function: `GLOBAL_QUOTE`
   - Returns: Real-time price, volume, and trading data
   - Rate: Counts as 1 request

### Request Flow

```
┌─────────────────────────────────────────────────────────────┐
│ fetch_all_data(ticker)                                      │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ├─── Creates aiohttp.ClientSession
                  │
                  ├─── asyncio.gather() starts 5 parallel tasks
                  │
    ┌─────────────┼─────────────┬──────────────┬──────────────┐
    │             │             │              │              │
    v             v             v              v              v
┌───────┐   ┌──────────┐   ┌────────┐   ┌──────────┐   ┌───────┐
│Overview│   │Income    │   │Balance │   │Cash Flow │   │Quote  │
│        │   │Statement │   │Sheet   │   │          │   │       │
└───┬───┘   └────┬─────┘   └───┬────┘   └────┬─────┘   └───┬───┘
    │            │             │             │             │
    └────────────┴─────────────┴─────────────┴─────────────┘
                               │
                               v
                    ┌──────────────────────┐
                    │ _make_request()      │
                    │ - HTTP GET           │
                    │ - JSON parsing       │
                    │ - Error checking     │
                    └──────────────────────┘
```

## Error Handling Strategy

### Error Detection Levels

1. **HTTP Level Errors**
   - Connection failures
   - Timeout errors
   - HTTP status codes (4xx, 5xx)
   - Handled by: `aiohttp.ClientError`

2. **API Level Errors**
   - Invalid ticker symbol
   - Rate limit exceeded
   - API key issues
   - Detected by: Checking for `Error Message`, `Note`, `Information` fields

3. **Data Validation Errors**
   - Empty responses
   - Missing expected fields
   - Malformed JSON
   - Handled by: Custom `ValueError` exceptions

4. **Unexpected Errors**
   - Caught by: Generic `Exception` handler
   - Wrapped as: `RuntimeError`

### Error Response Structure

When an error occurs, it's captured and included in the response:

```python
{
    'ticker': 'AAPL',
    'overview': None,  # Error occurred
    'income_statement': {...},  # Success
    'balance_sheet': {...},  # Success
    'cash_flow': None,  # Error occurred
    'quote': {...},  # Success
    'errors': {
        'overview': 'API Error (OVERVIEW): Invalid API key',
        'income_statement': None,
        'balance_sheet': None,
        'cash_flow': 'Request timeout (CASH_FLOW): ...',
        'quote': None
    }
}
```

## Performance Characteristics

### Execution Time

- **Sequential approach**: ~10-15 seconds (5 requests × 2-3 seconds each)
- **Parallel approach**: ~2-5 seconds (all requests simultaneously)
- **Speedup**: ~3-5x faster

### Resource Usage

- **Memory**: Minimal (streaming JSON parsing)
- **CPU**: Low (mostly I/O bound)
- **Network**: 5 concurrent connections per ticker

### Timeout Configuration

Default timeout: 30 seconds per request
- Configurable via `DCFConfig.timeout`
- Applied to each individual request
- Total operation time: ~timeout seconds (due to parallelism)

## Configuration Options

### DCFConfig Parameters

```python
@dataclass
class DCFConfig:
    alpha_vantage_key: str  # Required: Your API key
    timeout: int = 30       # Optional: Request timeout in seconds
    max_retries: int = 3    # Optional: Reserved for future retry logic
```

### Best Practices

1. **API Key Management**
   - Store in environment variables
   - Never commit to version control
   - Use `.env` file with `python-dotenv`

2. **Timeout Settings**
   - Default 30s is suitable for most cases
   - Increase for slow connections: 60s
   - Decrease for quick failures: 10-15s

3. **Rate Limit Management**
   - Free tier: 5 calls/minute, 25 calls/day
   - Each ticker uses 5 calls
   - Implement delays between tickers if needed

## Data Structures

### Overview Response

```python
{
    'Symbol': 'AAPL',
    'Name': 'Apple Inc',
    'Sector': 'Technology',
    'Industry': 'Consumer Electronics',
    'MarketCapitalization': '2800000000000',
    'PERatio': '28.5',
    'EPS': '6.15',
    'DividendYield': '0.0056',
    # ... many more fields
}
```

### Income Statement Response

```python
{
    'symbol': 'AAPL',
    'annualReports': [
        {
            'fiscalDateEnding': '2023-09-30',
            'totalRevenue': '383285000000',
            'grossProfit': '169148000000',
            'operatingIncome': '114301000000',
            'netIncome': '96995000000',
            # ... more fields
        }
    ],
    'quarterlyReports': [...]
}
```

### Balance Sheet Response

```python
{
    'symbol': 'AAPL',
    'annualReports': [
        {
            'fiscalDateEnding': '2023-09-30',
            'totalAssets': '352755000000',
            'totalLiabilities': '290437000000',
            'totalShareholderEquity': '62318000000',
            # ... more fields
        }
    ],
    'quarterlyReports': [...]
}
```

### Cash Flow Response

```python
{
    'symbol': 'AAPL',
    'annualReports': [
        {
            'fiscalDateEnding': '2023-09-30',
            'operatingCashflow': '110543000000',
            'cashflowFromInvestment': '-3705000000',
            'cashflowFromFinancing': '-108488000000',
            'capitalExpenditures': '-10959000000',
            # ... more fields
        }
    ],
    'quarterlyReports': [...]
}
```

### Quote Response

```python
{
    'Global Quote': {
        '01. symbol': 'AAPL',
        '02. open': '182.3500',
        '03. high': '184.9500',
        '04. low': '181.8200',
        '05. price': '184.4000',
        '06. volume': '62426991',
        '07. latest trading day': '2024-01-12',
        '08. previous close': '181.9100',
        '09. change': '2.4900',
        '10. change percent': '1.3688%'
    }
}
```

## Extension Points

### Adding New Endpoints

To add a new Alpha Vantage endpoint:

1. Create a new private async method:
```python
async def _get_new_endpoint(self, session: aiohttp.ClientSession, ticker: str) -> Dict[str, Any]:
    params = {
        'function': 'NEW_FUNCTION',
        'symbol': ticker,
        'apikey': self.api_key
    }
    return await self._make_request(session, params, 'NEW_FUNCTION')
```

2. Add to `fetch_all_data()` gather call:
```python
results = await asyncio.gather(
    # ... existing calls
    self._get_new_endpoint(session, ticker),
    return_exceptions=True
)
```

3. Update response structure to include new data

### Implementing Retry Logic

The `max_retries` parameter is reserved for future retry implementation:

```python
async def _make_request_with_retry(self, session, params, endpoint_name):
    for attempt in range(self.config.max_retries):
        try:
            return await self._make_request(session, params, endpoint_name)
        except Exception as e:
            if attempt == self.config.max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
```

## Testing

### Unit Testing

Run the test suite:
```bash
python test_collector.py
```

Tests cover:
- Initialization
- Data structure validation
- Error handling
- API parameter construction

### Integration Testing

Test with real API:
```bash
python example_usage.py
```

Note: Requires valid Alpha Vantage API key in `.env` file

## Security Considerations

1. **API Key Protection**
   - Never hardcode API keys
   - Use environment variables
   - Add `.env` to `.gitignore`

2. **Input Validation**
   - Ticker symbols are passed directly to API
   - Alpha Vantage handles validation
   - Invalid tickers return error messages

3. **HTTPS Only**
   - Base URL uses HTTPS
   - All data transmitted encrypted

## Performance Optimization Tips

1. **Batch Processing**
   - Process multiple tickers with delays between batches
   - Respect API rate limits

2. **Caching**
   - Cache responses to reduce API calls
   - Implement TTL based on data freshness needs

3. **Connection Pooling**
   - aiohttp automatically manages connection pools
   - Reuse session for multiple requests if needed

## Troubleshooting

### Common Issues

1. **"API rate limit exceeded"**
   - Solution: Wait 1 minute between requests
   - Free tier: 5 calls/minute

2. **"Invalid API key"**
   - Solution: Check `.env` file configuration
   - Verify key at alphavantage.co

3. **"Request timeout"**
   - Solution: Increase `timeout` in DCFConfig
   - Check network connectivity

4. **Empty or None data**
   - Check `errors` dictionary for details
   - Verify ticker symbol is valid

## References

- [Alpha Vantage API Documentation](https://www.alphavantage.co/documentation/)
- [aiohttp Documentation](https://docs.aiohttp.org/)
- [Python asyncio Documentation](https://docs.python.org/3/library/asyncio.html)
