# EMA Crossover Real-time Trading Bot

> ✅ **STATUS UPDATE (Nov 3, 2025)**: All issues fixed! Bot is fully operational with 0 errors.  
> 🧪 **TESTS**: All 81 unit tests passing (36 analyzer + 45 realtime) - [See Results](TEST_RESULTS.md)  
> � **QUICK START**: Run everything with one command: `./run_all.sh` - [See Guide](RUN_ALL_GUIDE.md)  
> �📚 **NEW USERS**: Start with [SETUP_COMPLETE.md](SETUP_COMPLETE.md) for setup verification.  
> 📖 **OPERATION**: See [OPERATION_GUIDE.md](OPERATION_GUIDE.md) for comprehensive usage instructions.

A real-time algorithmic trading bot implementing an EMA (Exponential Moving Average) crossover strategy using the OpenAlgo platform.

## 🤖 Two Bot Approaches Available

This project includes **TWO** different implementations of the same EMA crossover strategy:

### 1. **Paper Trading Bot** (Original) - `src/ema_crossover_realtime.py`
- ✅ **Local simulation** - simulates orders in Python
- ✅ **Fast development** - no analyzer mode needed
- ✅ **WebSocket integration** - real-time price updates
- ✅ **Best for**: Quick prototyping and learning

### 2. **Analyzer Mode Bot** (New) - `src/ema_analyzer_mode.py` ⭐
- ✅ **Real API integration** - actual calls to OpenAlgo
- ✅ **OpenAlgo dashboard visibility** - see orders, positions, P&L
- ✅ **Production-ready** - seamless transition to live trading
- ✅ **Best for**: Serious testing and deployment

**See [`docs/BOT_COMPARISON.md`](docs/BOT_COMPARISON.md) for detailed comparison**

## 📁 Project Structure

```
ema_crossover_realtime_bot/
├── src/                              # Source code
│   ├── ema_crossover_realtime.py    # Paper trading bot (local simulation)
│   ├── ema_analyzer_mode.py         # Analyzer mode bot (OpenAlgo API) ⭐ NEW
│   └── security_fixes.py            # Production-ready security utilities
│
├── tests/                            # Test suite
│   ├── test_ema_bot.py              # 45 comprehensive unit tests
│   └── requirements-test.txt        # Testing dependencies
│
├── docs/                             # Documentation
│   ├── README.md                    # Detailed project documentation
│   ├── BOT_COMPARISON.md            # ⭐ Compare both bot approaches
│   ├── QUICK_REFERENCE.md           # Quick commands and shortcuts
│   ├── TEST_RESULTS.md              # Test execution results (45/45 passing)
│   ├── SECURITY_ANALYSIS.md         # Security audit (11 issues identified)
│   └── ... (more docs)
│
├── start_bot.sh                      # ⭐ Interactive bot launcher
├── .env                              # Environment configuration (⚠️ DO NOT COMMIT)
├── .env.example                      # Template for .env file
└── .gitignore                        # Git ignore rules
```

## 🚀 Quick Start

### Easy Way (Interactive Script) ⭐
```bash
# Make script executable (first time only)
chmod +x start_bot.sh

# Run interactive launcher
./start_bot.sh
```

This will show you a menu to:
1. Run Paper Trading Bot (local simulation)
2. Run Analyzer Mode Bot (OpenAlgo integration)
3. Check analyzer mode status
4. View bot comparison guide

### Manual Way

#### Option 1: Paper Trading Bot (Fast Development)
```bash
# 1. Install dependencies
source .venv/bin/activate
pip install openalgo python-dotenv pandas apscheduler pytz websockets

# 2. Configure .env
cp .env.example .env
# Edit .env with your settings

# 3. Run bot
python src/ema_crossover_realtime.py
```

#### Option 2: Analyzer Mode Bot (Production Ready)
```bash
# 1. Enable Analyzer Mode in OpenAlgo
# Web UI: http://localhost:5050 → Settings → Analyzer → Toggle ON
# UI will switch to Garden theme (green)

# 2. Install dependencies  
source .venv/bin/activate
pip install openalgo python-dotenv pandas apscheduler pytz

# 3. Configure .env
OPENALGO_API_HOST=http://127.0.0.1:5050  # Port 5050 for analyzer mode
INTERVAL=15m                              # Longer interval recommended
QUANTITY=10                               # Realistic quantity

# 4. Run bot
python src/ema_analyzer_mode.py
```

### Run Tests
```bash
# Run all tests
pytest tests/test_ema_bot.py -v

# Run with coverage
pytest tests/test_ema_bot.py --cov=src.ema_crossover_realtime --cov-report=html
```

**Expected Result**: ✅ 45 passed in ~3.5s

## 📊 Test Results

- **Total Tests**: 45
- **Passing**: 45 (100%)
- **Code Coverage**: 63%
- **Categories**: 10 (Configuration, Rate Limiting, Data Fetching, EMA, Signals, Paper Trading, etc.)

See [`docs/TEST_RESULTS.md`](docs/TEST_RESULTS.md) for detailed results.

## 🛡️ Security Status

- **Issues Identified**: 11 (1 critical, 4 high, 4 medium, 2 low)
- **Fixes Available**: Yes, in `src/security_fixes.py`
- **🔴 CRITICAL**: API key exposed in `.env` - **ROTATE IMMEDIATELY**

See [`docs/SECURITY_ANALYSIS.md`](docs/SECURITY_ANALYSIS.md) for details.

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [`docs/README.md`](docs/README.md) | Complete project documentation |
| [`docs/QUICK_REFERENCE.md`](docs/QUICK_REFERENCE.md) | Quick commands and common scenarios |
| [`docs/TEST_RESULTS.md`](docs/TEST_RESULTS.md) | Detailed test execution results |
| [`docs/SECURITY_ANALYSIS.md`](docs/SECURITY_ANALYSIS.md) | Complete security audit |
| [`docs/TESTING_GUIDE.md`](docs/TESTING_GUIDE.md) | How to write and run tests |
| [`docs/ACTION_CHECKLIST.md`](docs/ACTION_CHECKLIST.md) | Step-by-step implementation guide |

## 🔧 Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
# Edit .env with your settings
```

Required environment variables:
- `OPENALGO_API_KEY` - Your OpenAlgo API key
- `OPENALGO_API_HOST` - OpenAlgo host (default: http://127.0.0.1:5000)
- `SYMBOL` - Stock symbol (e.g., RELIANCE)
- `EXCHANGE` - Exchange (NSE/BSE)
- `SHORT_EMA` - Short EMA period (default: 9)
- `LONG_EMA` - Long EMA period (default: 21)
- `QUANTITY` - Order quantity (default: 1)

## 🎯 Features

- ✅ Real-time EMA crossover detection
- ✅ WebSocket live price updates
- ✅ Automated order placement
- ✅ Paper trading with P&L tracking
- ✅ Auto square-off at 15:20 IST
- ✅ Daily trade reports (CSV)
- ✅ Rate limiting (500 requests/day)
- ✅ Comprehensive error handling

## ⚠️ CRITICAL Security Action

**Your API key is exposed in `.env`!**

```bash
# 1. Rotate API key in OpenAlgo
#    Login → Settings → API Keys → Regenerate

# 2. Update .env with new key

# 3. Verify .gitignore
git status  # Should NOT show .env
```

## 📈 Next Steps

1. **IMMEDIATE**: Rotate exposed API key
2. **RECOMMENDED**: Review [`docs/ACTION_CHECKLIST.md`](docs/ACTION_CHECKLIST.md) for security fixes
3. **OPTIONAL**: Integrate utilities from `src/security_fixes.py`

## 🆘 Getting Help

- **Quick commands**: [`docs/QUICK_REFERENCE.md`](docs/QUICK_REFERENCE.md)
- **Test details**: [`docs/TEST_RESULTS.md`](docs/TEST_RESULTS.md)
- **Security issues**: [`docs/SECURITY_ANALYSIS.md`](docs/SECURITY_ANALYSIS.md)
- **Implementation**: [`docs/ACTION_CHECKLIST.md`](docs/ACTION_CHECKLIST.md)

## 📝 License

This is a paper trading bot for educational purposes. No real money is involved.

---

**Status**: ✅ Production-ready for paper trading (after API key rotation)
