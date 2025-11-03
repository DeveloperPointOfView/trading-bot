# Quick Reference: Testing & Security

## 🎯 Test Execution (Quick Commands)

```bash
# Activate virtual environment
source .venv/bin/activate

# Run all tests
pytest test_ema_bot.py -v

# Run with coverage
pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=html

# Run specific category
pytest test_ema_bot.py::TestSignalDetection -v

# View coverage report
open htmlcov/index.html
```

## ✅ Current Status

- **Tests**: 45/45 passing (100%)
- **Coverage**: 63%
- **Security Issues**: 11 identified

## 🔴 CRITICAL: Security Action Required

**IMMEDIATE ACTION NEEDED** - API key exposed in `.env` file!

```bash
# 1. Rotate API key in OpenAlgo platform
#    Login → Settings → API Keys → Regenerate

# 2. Update .env with new key
# Edit .env file and replace old key

# 3. Remove .env from git (if committed)
git rm --cached .env

# 4. Verify .gitignore is working
git status  # Should NOT show .env file
```

## 📊 Test Categories

| Category | Count | Purpose |
|----------|-------|---------|
| Configuration | 5 | Validate env vars, periods, quantities |
| Rate Limiting | 8 | API throttling, daily limits |
| Data Fetching | 4 | Historical OHLCV data |
| EMA Calculations | 3 | Technical indicator computation |
| Signal Detection | 4 | Crossover strategy logic |
| Paper Trading | 7 | Position management, P&L |
| Auto Square-Off | 3 | End-of-day closing |
| P&L Calculations | 2 | Profit/loss tracking |
| Security | 3 | CSV injection, API keys, mode validation |
| Thread Safety | 2 | Concurrent operations |
| Error Handling | 3 | API failures, WebSocket issues |
| Integration | 1 | Full trading cycle |

## 🛡️ Security Issues Summary

| # | Severity | Issue | Fix Available |
|---|----------|-------|---------------|
| 1 | 🔴 CRITICAL | API key exposed in `.env` | Rotate key + `.gitignore` |
| 2 | 🟠 HIGH | Race conditions (no thread locks) | `ThreadSafeCounter/List` |
| 3 | 🟠 HIGH | No input validation | `validate_config()` |
| 4 | 🟠 HIGH | No API error handling backoff | `exponential_backoff()` decorator |
| 5 | 🟠 HIGH | No audit logging | `audit_log()` function |
| 6 | 🟡 MEDIUM | CSV injection vulnerability | `sanitize_csv_value()` |
| 7 | 🟡 MEDIUM | No circuit breaker | `CircuitBreaker` class |
| 8 | 🟡 MEDIUM | No daily loss limits | `RiskManager` class |
| 9 | 🟡 MEDIUM | Hardcoded rate limits | Move to `.env` |
| 10 | 🟢 LOW | No request timeout | Add timeout param |
| 11 | 🟢 LOW | Plain text logging | Mask sensitive data |

All fixes are available in `security_fixes.py` - ready to integrate!

## 📁 Documentation Files

| File | Purpose |
|------|---------|
| `TEST_RESULTS.md` | Detailed test execution results |
| `SECURITY_ANALYSIS.md` | Complete security audit |
| `TESTING_GUIDE.md` | How to write and run tests |
| `security_fixes.py` | Production-ready security utilities |
| `ACTION_CHECKLIST.md` | Step-by-step implementation guide |
| `SECURITY_AND_TESTING_SUMMARY.md` | Executive summary |
| `QUICK_REFERENCE.md` | This file - quick commands |

## 🔧 Common Test Scenarios

### Run Tests After Code Changes
```bash
pytest test_ema_bot.py -v --tb=short
```

### Debug a Failing Test
```bash
pytest test_ema_bot.py::TestSignalDetection::test_detect_bullish_crossover -vv --tb=long
```

### Check Code Coverage
```bash
pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=term-missing
```

### Run Tests in Parallel (faster)
```bash
pytest test_ema_bot.py -n auto
```

### Generate HTML Coverage Report
```bash
pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=html
open htmlcov/index.html
```

## 🚀 Integration Workflow

### Option 1: Quick Security Patches (Recommended)
1. ✅ Rotate API key (CRITICAL)
2. ✅ Add thread locks from `security_fixes.py`
3. ✅ Add config validation
4. ✅ Add CSV sanitization

### Option 2: Full Security Hardening
Follow `ACTION_CHECKLIST.md` for complete implementation (all 11 fixes)

### Option 3: Continue with Paper Trading
If you understand the risks (see `SECURITY_ANALYSIS.md`), you can:
1. ✅ Rotate API key (MUST DO)
2. ⏩ Skip other fixes (paper trading has no financial risk)
3. 📊 Monitor bot behavior
4. 🔄 Apply fixes before live trading

## 📚 Additional Resources

- **OpenAlgo Docs**: https://docs.openalgo.in
- **pytest Docs**: https://docs.pytest.org
- **Python Security**: https://owasp.org/www-project-python-security/

## 🆘 Troubleshooting

### Test Failures
- Check if virtual environment is activated: `which python`
- Verify dependencies: `pip install -r requirements-test.txt`
- Reset global state: Tests should clean up, but restart pytest if needed

### Coverage Not Generated
- Install coverage: `pip install pytest-cov`
- Ensure module name matches: `pytest --cov=ema_crossover_realtime`

### Import Errors
- Ensure bot file is in same directory: `ls ema_crossover_realtime.py`
- Check Python path: `echo $PYTHONPATH`

## 📞 Getting Help

1. Check `TESTING_GUIDE.md` for detailed testing instructions
2. Review `SECURITY_ANALYSIS.md` for security explanations
3. Follow `ACTION_CHECKLIST.md` for step-by-step fixes
4. Inspect `security_fixes.py` for example implementations

---

**Remember**: This is paper trading with no real money, but security best practices still apply for learning and future deployment! 🎓
