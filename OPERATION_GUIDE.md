# EMA Crossover Trading Bot - Operation Guide

## 🎯 Overview

This project contains two trading bot implementations:
1. **Real-time Bot** (`ema_crossover_realtime.py`) - WebSocket-based with paper trading
2. **Analyzer Mode Bot** (`ema_analyzer_mode.py`) - API-based with OpenAlgo analyzer mode

Both bots implement the same EMA (9/21) crossover strategy but use different approaches.

---

## 🔧 Prerequisites

### 1. System Requirements
- Python 3.8 or higher
- OpenAlgo platform installed and running
- Internet connection for live data

### 2. Install Dependencies
```bash
cd /Users/tripti/Documents/ema_crossover_realtime_bot
pip install -r requirements.txt
```

Required packages:
- `openalgo` - OpenAlgo SDK
- `pandas` - Data analysis
- `apscheduler` - Job scheduling
- `pytz` - Timezone handling
- `python-dotenv` - Environment variable management

### 3. OpenAlgo Setup
- Download and install OpenAlgo from https://openalgo.in
- Start OpenAlgo application
- Enable **Playground Mode** (for paper trading) or **Analyzer Mode** (for API testing)
- Get your API key from OpenAlgo settings

---

## ⚙️ Configuration

### Environment Variables (`.env` file)

Create or edit the `.env` file in the project root:

```bash
# OpenAlgo Connection
OPENALGO_API_KEY=your-api-key-here
OPENALGO_API_HOST=http://127.0.0.1:5050

# Trading Symbol
SYMBOL=RELIANCE
EXCHANGE=NSE
INTERVAL=15m

# EMA Strategy Parameters
SHORT_EMA=9
LONG_EMA=21

# Order Size
QUANTITY=10
PRODUCT=MIS

# Strategy Name (for tracking)
STRATEGY_NAME=EMA_Crossover_Test

# Timing
REFRESH_SECONDS=120
HISTORY_DAYS=1

# Trading Mode (for real-time bot)
TRADING_MODE=paper
PAPER_TRADING_ENABLED=true
PAPER_TRADING_CAPITAL=10000000

# API Rate Limits
MAX_REQUESTS_PER_SECOND=3
MAX_ORDERS_PER_DAY=2000
MAX_API_REQUESTS_PER_DAY=500
API_WARNING_THRESHOLD=450
```

### Key Parameters Explained

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `SHORT_EMA` | Fast EMA period | 9 | 5-20 |
| `LONG_EMA` | Slow EMA period | 21 | 20-50 |
| `QUANTITY` | Shares per order | 10 | 1-1000+ |
| `INTERVAL` | Candle interval | 15m | 1m, 5m, 15m, 1h, 1d |
| `REFRESH_SECONDS` | Update frequency | 120 | 30-300 |
| `HISTORY_DAYS` | Historical data lookback | 1 | 1-10 |

---

## 🚀 How to Run

### Option 1: Real-time Bot (Recommended for Testing)

This bot uses WebSocket for live price updates and includes paper trading mode.

```bash
# Using the start script
./start_bot.sh

# Or run directly with Python
python src/ema_crossover_realtime.py
```

**Features:**
- ✅ Real-time LTP updates via WebSocket
- ✅ Paper trading mode (no real money)
- ✅ Auto square-off at 15:20 IST
- ✅ Daily trade reports with P&L
- ✅ API rate limiting protection

**When to use:**
- Testing the strategy without risk
- Learning how the bot works
- Backtesting with live data
- Development and debugging

### Option 2: Analyzer Mode Bot (For OpenAlgo Integration)

This bot uses OpenAlgo's analyzer mode for safe API testing.

```bash
python src/ema_analyzer_mode.py
```

**Features:**
- ✅ Real OpenAlgo API calls
- ✅ Analyzer mode validation (no broker execution)
- ✅ Full OpenAlgo integration
- ✅ Easy transition to live trading
- ✅ Position tracking via OpenAlgo

**When to use:**
- Testing OpenAlgo integration
- Validating API calls before going live
- Checking order flow and logic
- Preparing for live trading

---

## 📊 Monitoring the Bot

### Console Output

The bot logs all important events:

```
================================================================================
🚀 EMA Analyzer Mode Bot Starting
================================================================================
📍 OpenAlgo Host: http://127.0.0.1:5050
📈 Symbol: RELIANCE (NSE)
📊 Strategy: EMA 9/21 Crossover
🔢 Quantity: 10
⏱️  Refresh Interval: 120 seconds
✅ Analyzer Mode is ENABLED - orders will be simulated
✅ Safe for testing - no real money at risk
🔌 Testing API connection...
💰 Available Cash: ₹10,000,000.00
================================================================================
```

### Key Log Messages

| Emoji | Message Type | Description |
|-------|-------------|-------------|
| 🔄 | Strategy Evaluation | Bot is analyzing current market data |
| 📊 | Current Price | Latest price and EMA values |
| 🚨 | Signal Detected | BUY or SELL signal triggered |
| 📈 | BUY Order | Placing long order |
| 📉 | SELL Order | Placing short order |
| ✅ | Success | Order placed successfully |
| ❌ | Error | Something went wrong |
| ⏰ | Market Hours | Outside trading hours |
| ⚠️ | Warning | Non-critical issue |

### Log Files

Logs are saved in the `logs/` directory:
- `ema_crossover_realtime.log` - Real-time bot logs
- `ema_analyzer_mode.log` - Analyzer mode bot logs

```bash
# View logs in real-time
tail -f logs/ema_analyzer_mode.log

# View last 50 lines
tail -n 50 logs/ema_analyzer_mode.log

# Search for errors
grep "ERROR" logs/*.log
```

### Reports

Daily trading reports are saved in `reports/`:
- `daily_report_YYYYMMDD.txt` - Text format report with P&L
- `daily_trade_report_YYYYMMDD.csv` - CSV format for analysis

---

## 🎮 Operating the Bot

### Starting the Bot

1. **Check OpenAlgo is running**
   ```bash
   # OpenAlgo should be accessible at http://127.0.0.1:5050
   curl http://127.0.0.1:5050
   ```

2. **Verify configuration**
   ```bash
   # Check .env file has correct settings
   cat .env
   ```

3. **Start the bot**
   ```bash
   ./start_bot.sh
   # or
   python src/ema_analyzer_mode.py
   ```

### Stopping the Bot

Press `Ctrl+C` to gracefully stop the bot.

```
^C
🛑 Shutdown signal received. Stopping bot...
🛑 Bot stopped by user
```

### Market Hours

The bot automatically:
- ✅ **Operates**: Monday-Friday, 9:15 AM - 3:30 PM IST
- 🛑 **Pauses**: Weekends and outside market hours
- 🔄 **Auto Square-off**: 3:20 PM IST (closes all positions)
- 📊 **Daily Report**: 3:25 PM IST (generates P&L report)

---

## 🔍 Understanding the Strategy

### EMA Crossover Logic

```
SHORT EMA (9) crosses ABOVE LONG EMA (21) → BUY Signal
SHORT EMA (9) crosses BELOW LONG EMA (21) → SELL Signal
```

### Example Trade Flow

1. **Initial State**: Bot starts, calculates EMAs from historical data
2. **Signal Detection**: Short EMA crosses above Long EMA
3. **Order Placement**: Bot places BUY MARKET order for QUANTITY shares
4. **Position Held**: Bot monitors for opposite signal
5. **Exit Signal**: Short EMA crosses below Long EMA
6. **Position Closed**: Bot closes LONG position
7. **Reverse Position**: Bot places SELL MARKET order (if configured)
8. **Auto Square-off**: At 3:20 PM, all positions closed automatically

---

## 🛡️ Safety Features

### Built-in Protections

1. **Paper Trading Mode** (Real-time Bot)
   - Simulates trades without real money
   - Tracks virtual P&L
   - Safe for testing

2. **Analyzer Mode** (Analyzer Mode Bot)
   - OpenAlgo validates orders but doesn't execute
   - Tests API integration
   - Logs all would-be orders

3. **API Rate Limiting**
   - Enforces 3 requests/second limit (Kite Connect)
   - Daily request cap: 500 requests
   - Warns at 90% usage

4. **Auto Square-off**
   - Closes all positions at 3:20 PM IST
   - Prevents overnight positions (MIS product)
   - Generates end-of-day report

5. **Market Hours Check**
   - Only trades during market hours
   - Automatically pauses on weekends
   - Skips holidays

### Emergency Stop

If something goes wrong:

1. **Stop the bot**: Press `Ctrl+C`
2. **Check positions in OpenAlgo**: Review open positions
3. **Manual square-off**: Use OpenAlgo UI to close positions
4. **Review logs**: Check `logs/` directory for errors

---

## 📈 Performance Monitoring

### Check P&L

View daily reports:
```bash
cat reports/daily_report_20251103.txt
```

Example report:
```
EMA Analyzer Mode Bot - Daily Report
Date: 2025-11-03
Strategy: EMA 9/21 Crossover
Symbol: RELIANCE (NSE)
==================================================

Total P&L: ₹15,234.50
Available Cash: ₹10,015,234.50

Final Positions:
  RELIANCE: 0 shares
  P&L: ₹0.00

Last Signal: SELL
Last Price: ₹2,456.75
Report Generated: 2025-11-03 15:25:00 IST
```

### API Usage Tracking

The real-time bot logs API usage:
```bash
cat api_usage_log_*.csv
```

Track:
- Request counts per endpoint
- Daily usage percentage
- Rate limit warnings

---

## 🔧 Troubleshooting

### Common Issues

#### 1. "Failed to connect to OpenAlgo"
**Solution:**
- Check OpenAlgo is running: `http://127.0.0.1:5050`
- Verify API key in `.env` file
- Check firewall settings

#### 2. "Insufficient historical data"
**Solution:**
- Increase `HISTORY_DAYS` in `.env`
- Check symbol and exchange are correct
- Verify market data availability

#### 3. "API limit reached"
**Solution:**
- Wait for next day (limits reset daily)
- Increase `REFRESH_SECONDS` to reduce requests
- Check `MAX_API_REQUESTS_PER_DAY` setting

#### 4. "No signal detected"
**Solution:**
- Market may not have crossover conditions
- Check EMA periods are appropriate
- Review historical data quality

#### 5. "Order placement failed"
**Solution:**
- Check OpenAlgo analyzer mode is enabled
- Verify symbol is tradable
- Check quantity and product settings

### Debug Mode

For detailed debugging:

```bash
# Edit the bot file to change logging level
# Change: logging.basicConfig(level=logging.INFO, ...)
# To: logging.basicConfig(level=logging.DEBUG, ...)

python src/ema_analyzer_mode.py
```

---

## 🎓 Best Practices

### For Testing

1. ✅ Always start with paper trading mode
2. ✅ Use small quantities (1-10 shares)
3. ✅ Monitor logs actively during first runs
4. ✅ Test during low-volatility periods
5. ✅ Keep REFRESH_SECONDS at 120+ to save API calls

### For Live Trading (When Ready)

1. ⚠️ Disable analyzer mode in OpenAlgo
2. ⚠️ Start with small capital
3. ⚠️ Monitor closely for first few days
4. ⚠️ Keep stop-loss discipline
5. ⚠️ Review daily reports
6. ⚠️ Track cumulative P&L

### Optimization Tips

1. **Tune EMA periods**: Test different SHORT_EMA/LONG_EMA combinations
2. **Adjust intervals**: Try 5m, 15m, 1h intervals
3. **Position sizing**: Start small, scale gradually
4. **Review trades**: Analyze daily reports for patterns
5. **API efficiency**: Increase REFRESH_SECONDS if hitting limits

---

## 📚 Additional Resources

### Documentation
- Main README: `README.md`
- Quick Start: `QUICK_START.md`
- API Usage Guide: `docs/API_USAGE_GUIDE.md`
- Testing Guide: `docs/TESTING_GUIDE.md`
- Security Analysis: `docs/SECURITY_ANALYSIS.md`

### Files Structure
```
ema_crossover_realtime_bot/
├── src/
│   ├── ema_crossover_realtime.py   # Real-time bot
│   ├── ema_analyzer_mode.py        # Analyzer mode bot
│   └── __init__.py
├── tests/
│   ├── test_ema_bot.py
│   └── test_ema_analyzer_mode.py
├── logs/                            # Bot logs
├── reports/                         # Daily reports
├── docs/                            # Documentation
├── .env                             # Configuration
└── start_bot.sh                     # Start script
```

### Support

For issues or questions:
1. Check this guide
2. Review `docs/` directory
3. Check OpenAlgo documentation: https://docs.openalgo.in
4. Review logs for error details

---

## ⚖️ Disclaimer

**IMPORTANT:**
- This bot is for educational and testing purposes
- Paper trading mode does NOT guarantee live trading performance
- Past performance does NOT indicate future results
- Trading involves risk of loss
- Only trade with money you can afford to lose
- The developers are NOT responsible for any trading losses
- Always test thoroughly before live trading

---

## 🚦 Quick Reference

### Start Bot
```bash
./start_bot.sh
# or
python src/ema_analyzer_mode.py
```

### Stop Bot
```
Press Ctrl+C
```

### View Logs
```bash
tail -f logs/ema_analyzer_mode.log
```

### Check Reports
```bash
ls -l reports/
cat reports/daily_report_*.txt
```

### Test Connection
```bash
curl http://127.0.0.1:5050
```

---

**Last Updated**: November 3, 2025
**Version**: 1.0
**Maintainer**: Trading Bot Team
