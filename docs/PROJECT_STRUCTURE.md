# Project Structure

## Directory Layout

```
ema_crossover_realtime_bot/
│
├── src/                                  # Source Code
│   ├── __init__.py                      # Package initializer
│   ├── ema_crossover_realtime.py        # Main trading bot (641 lines)
│   └── security_fixes.py                # Security utilities (10 functions/classes)
│
├── tests/                                # Test Suite
│   ├── __init__.py                      # Test package initializer
│   ├── test_ema_bot.py                  # 45 unit tests (100% passing)
│   └── requirements-test.txt            # Testing dependencies (pytest, coverage, etc.)
│
├── docs/                                 # Documentation
│   ├── README.md                        # Detailed project documentation
│   ├── QUICK_REFERENCE.md               # Quick commands and shortcuts
│   ├── TEST_RESULTS.md                  # Test execution results
│   ├── SECURITY_ANALYSIS.md             # Security audit (11 issues)
│   ├── TESTING_GUIDE.md                 # Testing guidelines
│   ├── ACTION_CHECKLIST.md              # Implementation checklist
│   ├── SECURITY_AND_TESTING_SUMMARY.md  # Executive summary
│   ├── API_USAGE_GUIDE.md               # API usage documentation
│   ├── HOW_TO_RUN_AND_MONITOR.md        # Deployment guide
│   ├── KITE_CONNECT_DATA_GUIDE.md       # Data integration guide
│   └── PROJECT_STRUCTURE.md             # This file
│
├── .github/                              # GitHub Configuration
│   └── copilot-instructions.md          # GitHub Copilot instructions
│
├── .venv/                                # Virtual Environment (Python 3.13.7)
│   └── ...                              # Installed packages
│
├── htmlcov/                              # Test Coverage Reports
│   └── index.html                       # Coverage HTML report (63% coverage)
│
├── .env                                  # Environment Variables (⚠️ NEVER COMMIT)
├── .env.example                          # Template for .env
├── .gitignore                            # Git ignore rules
├── README.md                             # Root README (project overview)
└── api_usage_log_20251103.csv           # API usage log (historical)
```

## File Descriptions

### Source Code (`src/`)

#### `ema_crossover_realtime.py` (641 lines)
**Purpose**: Main trading bot implementing EMA crossover strategy

**Key Components**:
- Configuration loading from `.env`
- OpenAlgo client initialization
- Historical data fetching (OHLCV bars)
- EMA calculation using OpenAlgo TA library
- Signal detection (bullish/bearish crossovers)
- Paper trading position management
- WebSocket live price updates
- Auto square-off scheduler (15:20 IST)
- Daily P&L reporting (15:25 IST)
- Rate limiting (500 requests/day, 1 req/sec)

**Global State Variables**:
```python
bar_df              # Historical OHLCV data with EMAs
last_signal         # Last crossover signal (1=bullish, -1=bearish, 0=none)
trade_log           # List of executed trades
last_ltp            # Latest traded price
paper_position      # Current position (1=long, -1=short, 0=flat)
paper_capital       # Available capital for paper trading
paper_entry_price   # Entry price of current position
api_request_count   # Daily API request counter
api_request_timestamps  # Request timestamps for rate limiting
```

**Functions**:
- `enforce_rate_limit()` - Throttle API requests to 1/second
- `check_api_limit()` - Validate daily limit (500 requests)
- `log_api_request()` - Track API usage
- `log_order()` - Log order details
- `fetch_history()` - Fetch historical OHLCV data
- `compute_emas()` - Calculate EMA indicators
- `detect_signal()` - Detect crossover signals
- `place_market_order()` - Execute paper trading orders
- `ltp_callback()` - WebSocket callback for live prices
- `refresh_data()` - Periodic data refresh (every 30s)
- `auto_square_off()` - End-of-day position closing
- `generate_daily_report()` - Create CSV trade report

#### `security_fixes.py` (10 utilities)
**Purpose**: Production-ready security utilities

**Available Utilities**:
1. `validate_config()` - Validate environment variables (15+ checks)
2. `ThreadSafeCounter` - Thread-safe API request counter
3. `ThreadSafeList` - Thread-safe trade log
4. `CircuitBreaker` - Prevent cascading API failures (3 states)
5. `sanitize_csv_value()` - Prevent CSV formula injection
6. `RiskManager` - Daily loss limits and position size controls
7. `audit_log()` - Security event logging to CSV
8. `exponential_backoff` - Retry decorator with backoff
9. `mask_sensitive_data()` - Redact API keys in logs
10. `validate_trading_hours()` - Ensure trading only during market hours

**Integration Status**: ⚠️ Not yet integrated (fixes available, not applied)

### Tests (`tests/`)

#### `test_ema_bot.py` (45 tests, 741 lines)
**Purpose**: Comprehensive unit test suite

**Test Categories** (10 classes):
1. **TestConfigurationValidation** (5 tests)
   - Default configuration, EMA periods, quantity, capital, rate limits

2. **TestRateLimiting** (8 tests)
   - Rate enforcement, API limits, timestamp cleanup, request logging

3. **TestHistoricalDataFetching** (4 tests)
   - Successful fetch, API errors, exceptions, API limit respect

4. **TestEMACalculations** (3 tests)
   - Basic EMA, short vs long comparison, insufficient data

5. **TestSignalDetection** (4 tests)
   - Bullish crossover, bearish crossover, no crossover, insufficient data

6. **TestPaperTrading** (7 tests)
   - Long/short positions, profit/loss, capital validation, LTP handling

7. **TestAutoSquareOff** (3 tests)
   - Square-off long, square-off short, no position

8. **TestPnLCalculations** (2 tests)
   - Profit calculations, loss calculations

9. **TestSecurityFeatures** (3 tests)
   - CSV injection prevention, API key validation, trading mode validation

10. **TestThreadSafety** (2 tests)
    - Concurrent API logging, concurrent rate limiting

11. **TestErrorHandling** (3 tests)
    - WebSocket failures, invalid LTP data, API order failures

12. **TestIntegration** (1 test)
    - Complete trading cycle (data → signals → orders)

**Test Results**:
- Total: 45 tests
- Passing: 45 (100%)
- Duration: ~3.4 seconds
- Coverage: 63% (366 statements, 137 missed)

#### `requirements-test.txt`
**Purpose**: Testing dependencies

**Packages**:
```
pytest>=8.0.0           # Test framework
pytest-cov>=4.1.0       # Coverage plugin
pytest-mock>=3.12.0     # Mocking utilities
freezegun>=1.4.0        # Time mocking
bandit>=1.7.5           # Security linter
safety>=2.3.5           # Dependency vulnerability scanner
```

### Documentation (`docs/`)

#### Quick Reference Files

**`QUICK_REFERENCE.md`**
- Quick commands for testing, coverage, security
- Common scenarios and troubleshooting
- Security issue summary table
- Integration workflow options

**`README.md`** (in docs/)
- Complete project documentation
- Architecture details
- Detailed component descriptions
- Development patterns

#### Test & Security Documentation

**`TEST_RESULTS.md`**
- Detailed test execution results
- Coverage analysis with breakdown
- Test fixes applied during development
- Lessons learned
- Next steps recommendations

**`SECURITY_ANALYSIS.md`**
- Complete security audit
- 11 issues with severity ratings
- Detailed explanations and impacts
- Remediation steps for each issue
- Code examples for fixes

**`TESTING_GUIDE.md`**
- How to write unit tests
- Coverage goals and strategies
- Test organization patterns
- Mocking best practices
- CI/CD integration

**`ACTION_CHECKLIST.md`**
- Step-by-step implementation guide
- Checkboxes for each security fix
- Code snippets for integration
- Verification steps

**`SECURITY_AND_TESTING_SUMMARY.md`**
- Executive summary
- High-level overview
- Key findings and recommendations

#### User Guides

**`API_USAGE_GUIDE.md`**
- OpenAlgo API documentation
- Rate limiting details
- Request/response examples

**`HOW_TO_RUN_AND_MONITOR.md`**
- Bot deployment instructions
- Monitoring strategies
- Troubleshooting common issues

**`KITE_CONNECT_DATA_GUIDE.md`**
- Kite Connect integration
- Data fetching patterns
- Historical data access

### Configuration Files

#### `.env` ⚠️ CRITICAL
**Purpose**: Environment configuration (NEVER COMMIT)

**Contents**:
```bash
# OpenAlgo Connection
OPENALGO_API_KEY=d8f1f4fdc6365880...   # ⚠️ EXPOSED - ROTATE IMMEDIATELY
OPENALGO_API_HOST=http://127.0.0.1:5000

# Trading Parameters
SYMBOL=RELIANCE
EXCHANGE=NSE
SHORT_EMA=9
LONG_EMA=21
QUANTITY=1
PRODUCT=MIS

# Strategy Timing
REFRESH_SECONDS=30
HISTORY_DAYS=3
```

**Security Status**: 🔴 CRITICAL - API key exposed, must rotate

#### `.env.example`
**Purpose**: Template for environment configuration

**Contents**: Same structure as `.env` but with placeholder values

#### `.gitignore`
**Purpose**: Prevent committing sensitive files

**Ignores**:
```
.env                    # Environment variables (API keys)
*.csv                   # Trade logs (may contain sensitive data)
__pycache__/            # Python bytecode
.pytest_cache/          # pytest cache
.coverage               # Coverage data
htmlcov/                # Coverage HTML reports
*.log                   # Log files
```

### GitHub Configuration (`.github/`)

#### `copilot-instructions.md`
**Purpose**: GitHub Copilot development guidelines

**Contains**:
- Project architecture overview
- Core component descriptions
- Data flow patterns
- Configuration details
- Critical dependencies
- Trading logic patterns
- Key development patterns
- Testing & debugging guidelines
- Common modification patterns

## Import Structure

### Running Tests
```python
# From root directory
pytest tests/test_ema_bot.py -v

# Tests import bot as:
from src import ema_crossover_realtime as bot
```

### Running Bot
```python
# From root directory
python src/ema_crossover_realtime.py

# Bot imports:
from openalgo import api           # OpenAlgo client
from dotenv import load_dotenv     # Environment variables
import pandas as pd                # Data manipulation
from apscheduler...               # Job scheduling
```

### Using Security Utilities
```python
# Example integration:
from src.security_fixes import (
    validate_config,
    ThreadSafeCounter,
    CircuitBreaker,
    sanitize_csv_value
)
```

## File Statistics

| Directory | Files | Lines of Code | Purpose |
|-----------|-------|---------------|---------|
| `src/` | 3 | ~1,500 | Trading bot + security utilities |
| `tests/` | 3 | ~750 | Test suite + dependencies |
| `docs/` | 11 | ~5,000 | Documentation |
| Root | 4 | ~300 | README, config templates |
| **Total** | **21** | **~7,550** | Complete project |

## Coverage Map

### Well-Covered (>80%)
- Configuration validation
- Rate limiting logic
- Historical data fetching
- EMA calculation wrappers
- Signal detection
- Paper trading position management
- P&L calculations

### Under-Covered (<50%)
- WebSocket connection handling (lines 389-423)
- Scheduler job setup (lines 456-470, 478-534)
- Auto square-off scheduler (lines 548-566)
- Daily report generation (lines 594-623)
- Main execution loop (lines 627-640)

**Reason**: Integration components require live connections, better tested manually

## Code Quality

### Linting
- Python 3.13.7 compatible
- Type hints: Partial (some functions)
- Docstrings: Minimal (needs improvement)

### Security
- 11 issues identified
- 1 critical (exposed API key)
- 4 high severity
- 4 medium severity
- 2 low severity

### Testing
- 45 unit tests (100% passing)
- 63% code coverage
- All core logic validated
- Integration testing manual

## Development Workflow

### 1. Make Code Changes
```bash
# Edit files in src/
vim src/ema_crossover_realtime.py
```

### 2. Run Tests
```bash
# Quick test
pytest tests/test_ema_bot.py -v

# With coverage
pytest tests/test_ema_bot.py --cov=src.ema_crossover_realtime --cov-report=html
```

### 3. Run Bot
```bash
# Ensure OpenAlgo is running
python src/ema_crossover_realtime.py
```

### 4. Review Documentation
```bash
# Open coverage report
open htmlcov/index.html

# Read relevant docs
cat docs/QUICK_REFERENCE.md
```

## Next Steps

1. ✅ **DONE**: Organized project structure
2. ✅ **DONE**: All tests passing with new structure
3. ⏳ **TODO**: Rotate exposed API key
4. ⏳ **TODO**: Integrate security fixes from `src/security_fixes.py`
5. ⏳ **TODO**: Add integration tests for WebSocket and scheduler

---

**Last Updated**: 2025-11-03  
**Status**: ✅ Project reorganization complete, all tests passing
