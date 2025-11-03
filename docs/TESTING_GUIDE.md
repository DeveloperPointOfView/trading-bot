# Testing Guide
## EMA Crossover Real-time Trading Bot

This document provides comprehensive testing instructions and security validation procedures.

---

## Quick Start

### 1. Install Test Dependencies

```bash
# Activate your virtual environment
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate     # On Windows

# Install test dependencies
pip install -r requirements-test.txt
```

### 2. Run All Tests

```bash
# Run all tests with verbose output
python -m pytest test_ema_bot.py -v

# Run with coverage report
python -m pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=html --cov-report=term

# Run specific test class
python -m pytest test_ema_bot.py::TestPaperTrading -v

# Run specific test
python -m pytest test_ema_bot.py::TestPaperTrading::test_open_long_position -v
```

### 3. View Coverage Report

```bash
# Generate HTML coverage report
python -m pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=html

# Open in browser
open htmlcov/index.html  # macOS
# or
xdg-open htmlcov/index.html  # Linux
# or
start htmlcov/index.html  # Windows
```

---

## Test Categories

### Configuration Tests (`TestConfigurationValidation`)
Tests configuration loading and validation logic.

**What it tests:**
- Default configuration values
- EMA period constraints (SHORT < LONG)
- Quantity validation (positive integer)
- Paper trading capital validation
- Rate limiting configuration

**Run:**
```bash
pytest test_ema_bot.py::TestConfigurationValidation -v
```

**Expected Results:**
- All configuration parameters within valid ranges
- SHORT_EMA < LONG_EMA enforced
- Capital and quantity values reasonable

---

### Rate Limiting Tests (`TestRateLimiting`)
Tests API rate limiting and quota management.

**What it tests:**
- 3 requests/second enforcement
- Daily API limit (500 requests)
- Daily order limit (2000 orders)
- Daily counter reset at midnight
- Request timestamp cleanup

**Run:**
```bash
pytest test_ema_bot.py::TestRateLimiting -v
```

**Expected Results:**
- Rate limiter sleeps when threshold reached
- Old timestamps removed correctly
- Daily counters reset on new day
- API calls blocked when limit reached

**Known Issues:**
⚠️ **Thread safety**: Without locks, concurrent requests may cause race conditions

---

### Historical Data Tests (`TestHistoricalDataFetching`)
Tests data fetching and error handling.

**What it tests:**
- Successful data fetch with valid DataFrame
- API error response handling (dict with 'error' key)
- Exception handling during fetch
- API limit enforcement before fetch
- Empty DataFrame handling

**Run:**
```bash
pytest test_ema_bot.py::TestHistoricalDataFetching -v
```

**Expected Results:**
- Valid DataFrame with DatetimeIndex
- Empty DataFrame on errors
- No API calls when limit reached

---

### EMA Calculation Tests (`TestEMACalculations`)
Tests technical indicator calculations.

**What it tests:**
- EMA computation using ta.ema()
- Short EMA responds faster than long EMA
- Handling of insufficient data
- Column creation and naming

**Run:**
```bash
pytest test_ema_bot.py::TestEMACalculations -v
```

**Expected Results:**
- EMA columns created correctly
- Short EMA > Long EMA in uptrend
- No crashes with insufficient data

---

### Signal Detection Tests (`TestSignalDetection`)
Tests trading signal generation logic.

**What it tests:**
- Bullish crossover detection (signal = 1)
- Bearish crossover detection (signal = -1)
- No crossover scenarios (signal = 0)
- Insufficient data handling

**Run:**
```bash
pytest test_ema_bot.py::TestSignalDetection -v
```

**Expected Results:**
- Correct signal when short EMA crosses above long EMA (BUY)
- Correct signal when short EMA crosses below long EMA (SELL)
- Signal = 0 when no crossover
- Signal = 0 with insufficient data

---

### Paper Trading Tests (`TestPaperTrading`)
Tests simulated trading without real money.

**What it tests:**
- Opening long positions (BUY)
- Opening short positions (SELL)
- Closing positions with profit
- Closing positions with loss
- Capital management
- Insufficient capital handling
- Missing LTP handling

**Run:**
```bash
pytest test_ema_bot.py::TestPaperTrading -v
```

**Expected Results:**
- Correct position tracking
- Accurate P&L calculation
- Capital deducted/added correctly
- Orders rejected when capital insufficient
- Error when LTP not available

**Test Example:**
```python
# Open long at 1500, close at 1600, qty=10
# Expected P&L = (1600 - 1500) * 10 = ₹1000 profit
```

---

### Auto Square-Off Tests (`TestAutoSquareOff`)
Tests end-of-day position closure.

**What it tests:**
- Square-off of long positions
- Square-off of short positions
- No-op when no positions open
- P&L calculation on square-off

**Run:**
```bash
pytest test_ema_bot.py::TestAutoSquareOff -v
```

**Expected Results:**
- All positions closed
- Position set to 0
- Entry price reset to 0
- Capital updated with P&L

---

### Security Tests (`TestSecurityFeatures`)
Tests security-related validations.

**What it tests:**
- CSV injection prevention
- API key not hardcoded
- Trading mode validation

**Run:**
```bash
pytest test_ema_bot.py::TestSecurityFeatures -v
```

**Expected Results:**
- Dangerous CSV characters detected
- API key loaded from environment
- Trading mode is 'paper' or 'live'

**Known Issues:**
🔴 **CSV sanitization not implemented** - Test documents the issue but doesn't fix it

---

### Thread Safety Tests (`TestThreadSafety`)
Tests concurrent access to shared state.

**What it tests:**
- Concurrent API request logging
- Concurrent rate limiting
- Race condition detection

**Run:**
```bash
pytest test_ema_bot.py::TestThreadSafety -v
```

**Expected Results:**
- API request count accurate under concurrency
- Rate limiting enforces delays with multiple threads

**Known Issues:**
🔴 **No thread locks implemented** - These tests WILL FAIL and document race conditions

---

### Error Handling Tests (`TestErrorHandling`)
Tests resilience to various error conditions.

**What it tests:**
- WebSocket connection failures
- Invalid LTP callback data
- API order placement failures

**Run:**
```bash
pytest test_ema_bot.py::TestErrorHandling -v
```

**Expected Results:**
- No crashes on invalid data
- Graceful error handling
- Proper error status returned

---

## Security Testing

### 1. Static Security Analysis

```bash
# Run Bandit security linter
bandit -r ema_crossover_realtime.py -f screen

# Expected issues:
# - Hardcoded API key in .env (B105)
# - Possible SQL injection if using DB (not applicable)
# - Use of exec/eval (not applicable)
```

### 2. Dependency Vulnerability Scan

```bash
# Check for known vulnerabilities in dependencies
safety check --json

# Alternative: use pip-audit
pip install pip-audit
pip-audit
```

### 3. Code Quality Check

```bash
# Run linting
flake8 ema_crossover_realtime.py --max-line-length=120

# Run type checking
mypy ema_crossover_realtime.py --ignore-missing-imports

# Run code formatting check
black ema_crossover_realtime.py --check
```

### 4. API Key Exposure Check

```bash
# Check git history for exposed secrets
git log --all --full-history --source -- .env

# Use gitleaks for automated scanning
docker run -v $(pwd):/path zricethezav/gitleaks:latest detect --source="/path" -v
```

---

## Performance Testing

### Run Benchmarks

```bash
# Install pytest-benchmark
pip install pytest-benchmark

# Run with benchmarking
pytest test_ema_bot.py --benchmark-only
```

### Profile the Bot

```bash
# Run with profiling
python -m cProfile -o profile.stats ema_crossover_realtime.py

# Analyze results
python -m pstats profile.stats
```

---

## Continuous Integration

### GitHub Actions Example

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'
          
      - name: Install dependencies
        run: |
          pip install -r requirements-test.txt
          pip install openalgo pandas apscheduler python-dotenv pytz
          
      - name: Run tests
        run: |
          pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=xml
          
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml
          
      - name: Security scan
        run: |
          bandit -r ema_crossover_realtime.py
          safety check
```

---

## Test Coverage Goals

**Current Coverage:** TBD (run tests to generate)  
**Target Coverage:** 80%+

**Coverage by Module:**
- Configuration: 100%
- Rate Limiting: 90%+
- Data Fetching: 80%+
- Signal Detection: 100%
- Paper Trading: 95%+
- Error Handling: 70%+

---

## Known Test Failures

### 1. Thread Safety Tests
**Status:** ❌ Expected to fail  
**Reason:** No thread locks implemented for global state  
**Impact:** Race conditions in production with concurrent WebSocket + scheduler  
**Fix Required:** Add `threading.Lock()` for all global state mutations

### 2. CSV Injection Tests
**Status:** ⚠️ Documents issue, doesn't validate fix  
**Reason:** No sanitization function implemented  
**Impact:** CSV files could execute formulas in Excel  
**Fix Required:** Implement `sanitize_csv_value()` function

### 3. API Limit Tests (under load)
**Status:** ⚠️ May fail under high concurrency  
**Reason:** Race conditions in counter updates  
**Impact:** API limits may be exceeded  
**Fix Required:** Thread-safe counter with locks

---

## Manual Testing Checklist

Before deploying to production:

- [ ] Test with real OpenAlgo instance (playground mode)
- [ ] Verify WebSocket connection and LTP updates
- [ ] Test all signal scenarios (bullish/bearish crossover)
- [ ] Validate paper trading P&L calculations
- [ ] Test auto square-off at 15:20 IST
- [ ] Verify daily report generation at 15:25 IST
- [ ] Test API rate limiting under load
- [ ] Validate daily counter resets at midnight
- [ ] Test graceful shutdown (Ctrl+C)
- [ ] Verify all CSV files generated correctly
- [ ] Check no sensitive data in logs
- [ ] Validate .env not committed to git

---

## Troubleshooting Tests

### ImportError: No module named 'ema_crossover_realtime'

**Fix:**
```bash
# Add current directory to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)
pytest test_ema_bot.py -v
```

### Tests hanging or timing out

**Fix:**
```bash
# Add timeout to tests
pytest test_ema_bot.py --timeout=30 -v
```

### Mock failures with OpenAlgo client

**Fix:**
Ensure all client methods are properly mocked:
```python
@patch('ema_crossover_realtime.client')
def test_something(self, mock_client):
    mock_client.history.return_value = pd.DataFrame()
    # ... test code
```

---

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [Coverage.py](https://coverage.readthedocs.io/)
- [Bandit security linter](https://bandit.readthedocs.io/)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

---

## Contributing Tests

When adding new features:

1. Write tests FIRST (TDD approach)
2. Ensure coverage for happy path + error cases
3. Add security tests for any user input
4. Document known issues/limitations
5. Update this guide with new test categories

**Test Naming Convention:**
```python
def test_<feature>_<scenario>_<expected_result>(self):
    """Brief description of what this tests."""
```

**Example:**
```python
def test_place_order_insufficient_capital_returns_error(self):
    """Test that order is rejected when capital is insufficient."""
```
