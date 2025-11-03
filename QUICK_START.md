# Quick Start Guide: Choose Your Bot

## 🎯 Which Bot Should I Use?

```
┌─────────────────────────────────────────────────────────────┐
│                     DECISION TREE                           │
└─────────────────────────────────────────────────────────────┘

                    START
                      │
                      ▼
         ┌─────────────────────────┐
         │ What's your goal?       │
         └─────────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        │                           │
        ▼                           ▼
  Learning &                   Serious Testing
  Prototyping?                 or Live Trading?
        │                           │
        ▼                           ▼
  PAPER TRADING BOT          ANALYZER MODE BOT
  ─────────────────          ──────────────────
  ✅ Fast iteration         ✅ Production ready
  ✅ No setup needed        ✅ OpenAlgo integrated
  ✅ Local simulation       ✅ Easy to go live
  
  Run:                       Run:
  python src/               python src/
  ema_crossover_           ema_analyzer_mode.py
  realtime.py
```

## 📊 Feature Comparison at a Glance

| Feature | Paper Trading | Analyzer Mode |
|---------|--------------|---------------|
| **Setup Complexity** | 🟢 Easy | 🟡 Medium |
| **Development Speed** | 🟢 Fast | 🟡 Moderate |
| **OpenAlgo Integration** | 🟡 Partial | 🟢 Full |
| **Dashboard Visibility** | ❌ No | ✅ Yes |
| **Production Ready** | ❌ No | ✅ Yes |
| **Live Trading** | ❌ No | ✅ Yes |
| **API Calls** | Minimal | Every order |
| **Learning Curve** | 🟢 Low | 🟡 Medium |

## 🚀 Quick Start Commands

### Method 1: Interactive Launcher (Recommended)
```bash
./start_bot.sh
```
This will show you a menu to choose the bot and check analyzer status.

### Method 2: Direct Execution

#### Paper Trading Bot
```bash
# 1. Configure
export OPENALGO_API_HOST=http://127.0.0.1:5000
export SYMBOL=RELIANCE
export QUANTITY=1

# 2. Run
source .venv/bin/activate
python src/ema_crossover_realtime.py
```

#### Analyzer Mode Bot
```bash
# 1. Enable Analyzer Mode in OpenAlgo
#    Web UI: http://localhost:5050 → Settings → Analyzer → ON

# 2. Configure
export OPENALGO_API_HOST=http://127.0.0.1:5050
export SYMBOL=RELIANCE
export QUANTITY=10
export INTERVAL=15m

# 3. Run
source .venv/bin/activate
python src/ema_analyzer_mode.py
```

## 📈 Common Use Cases

### Use Case 1: Learning EMA Strategy
**Recommended**: Paper Trading Bot
```bash
# Quick iterations, instant feedback
python src/ema_crossover_realtime.py
```
**Why**: No analyzer mode setup needed, fast testing

### Use Case 2: Testing Before Going Live
**Recommended**: Analyzer Mode Bot (Analyzer ON)
```bash
# Enable analyzer in OpenAlgo first
python src/ema_analyzer_mode.py
```
**Why**: Realistic simulation, OpenAlgo dashboard visibility

### Use Case 3: Live Trading
**Recommended**: Analyzer Mode Bot (Analyzer OFF)
```bash
# Disable analyzer in OpenAlgo
python src/ema_analyzer_mode.py
```
**Why**: Same code works, just toggle analyzer mode

### Use Case 4: Testing Different Parameters
**Recommended**: Paper Trading Bot
```bash
# Quickly test SHORT_EMA=5, LONG_EMA=15
python src/ema_crossover_realtime.py
```
**Why**: Fast development cycle

### Use Case 5: Multi-Symbol Testing
**Recommended**: Run BOTH bots simultaneously
```bash
# Terminal 1: Paper bot on RELIANCE
SYMBOL=RELIANCE python src/ema_crossover_realtime.py

# Terminal 2: Analyzer bot on TCS
SYMBOL=TCS python src/ema_analyzer_mode.py
```
**Why**: Test different approaches in parallel

## ⚙️ Configuration Quick Reference

### Shared Settings (Both Bots)
```bash
# In .env file:
OPENALGO_API_KEY=your_key_here
SYMBOL=RELIANCE
EXCHANGE=NSE
SHORT_EMA=9
LONG_EMA=21
PRODUCT=MIS
```

### Paper Trading Bot Specific
```bash
OPENALGO_API_HOST=http://127.0.0.1:5000  # Or 5050
INTERVAL=1m                               # Fast updates
QUANTITY=1                                # Small for testing
REFRESH_SECONDS=30                        # Frequent checks
```

### Analyzer Mode Bot Specific
```bash
OPENALGO_API_HOST=http://127.0.0.1:5050  # Analyzer port
INTERVAL=15m                              # Longer timeframe
QUANTITY=10                               # Realistic size
REFRESH_SECONDS=120                       # Every 2 minutes
```

## 🔍 Monitoring

### Paper Trading Bot
**Console Output**:
```
LTP Update: RELIANCE @ ₹2,450.75
Detected BULLISH crossover!
Placing BUY MARKET order for 1 shares
```

**Files**:
- Console logs only
- `daily_trade_report_YYYYMMDD.csv`

### Analyzer Mode Bot
**Console Output**:
```
🔄 Evaluating strategy at 2025-11-03 10:30:00 IST
📊 Current Price: ₹2,450.75
📈 EMA 9: ₹2,448.30
📉 EMA 21: ₹2,442.10
🚨 BUY Signal Detected!
📈 Placing BUY order for 10 shares
✅ BUY order placed successfully
```

**OpenAlgo Dashboard**:
- `/logs` - All API requests
- `/orderbook` - All orders
- `/positionbook` - Current positions
- `/tradebook` - Executed trades

**Files**:
- `logs/ema_analyzer_mode.log`
- `reports/daily_report_YYYYMMDD.txt`

## 🎯 Strategy Performance Comparison

### Expected Behavior (Same for Both)
```
Market Condition: Uptrend
─────────────────────────
Short EMA crosses above Long EMA
→ BUY signal generated
→ Order placed
→ Position opened

Market Condition: Downtrend
───────────────────────────
Short EMA crosses below Long EMA
→ SELL signal generated
→ Order placed (if long position exists, it's closed first)
→ Position opened

End of Day (3:20 PM IST)
────────────────────────
→ All positions auto-closed
→ Report generated at 3:25 PM
```

### Differences in Execution
- **Paper Bot**: Simulated locally, instant execution
- **Analyzer Bot**: API call to OpenAlgo, validation, then execution

## 🔐 Safety Checklist

### Before Running Paper Trading Bot
- [x] No real money at risk (local simulation)
- [x] API key in .env file
- [x] OpenAlgo running (for data only)

### Before Running Analyzer Mode Bot
- [ ] Check analyzer mode status: `./start_bot.sh` → Option 3
- [ ] If analyzer ON: ✅ Safe (simulated)
- [ ] If analyzer OFF: 🔴 REAL MONEY! Double-check!
- [ ] Test with small QUANTITY first
- [ ] Monitor OpenAlgo dashboard

## 📚 Documentation Links

| Document | Purpose |
|----------|---------|
| [`README.md`](README.md) | Project overview |
| [`docs/BOT_COMPARISON.md`](docs/BOT_COMPARISON.md) | Detailed comparison |
| [`docs/QUICK_REFERENCE.md`](docs/QUICK_REFERENCE.md) | Quick commands |
| [`INTEGRATION_SUMMARY.md`](INTEGRATION_SUMMARY.md) | Integration details |

## 🆘 Troubleshooting

### Paper Trading Bot Not Starting
```bash
# Check OpenAlgo is running
curl http://127.0.0.1:5000/api/v1/status

# Check .env exists
cat .env

# Activate venv
source .venv/bin/activate
```

### Analyzer Mode Bot - Orders Not in Dashboard
```bash
# Check analyzer mode
./start_bot.sh → Option 3

# Enable analyzer mode
# Web UI: http://localhost:5050 → Settings → Analyzer → ON
```

### Both Bots - No Historical Data
```bash
# Check API key is valid
curl -X POST http://localhost:5050/api/v1/funds \
  -H "Content-Type: application/json" \
  -d '{"apikey": "YOUR_KEY"}'
```

## 🎓 Learning Path

```
Week 1: Paper Trading Bot
├── Learn basic EMA strategy
├── Test different parameters
├── Understand signals
└── Review CSV reports

Week 2: Analyzer Mode Bot (Analyzer ON)
├── Enable analyzer mode
├── Run same strategy
├── Monitor OpenAlgo dashboard
└── Compare with paper bot results

Week 3: Advanced Testing
├── Multi-symbol testing
├── Different timeframes
├── Position sizing
└── Risk management

Week 4: Live Trading Preparation
├── Small quantity tests
├── Verify broker connection
├── Final checklist
└── Go live (analyzer OFF)
```

## 📞 Getting Help

- **Quick Reference**: `cat docs/QUICK_REFERENCE.md`
- **Bot Comparison**: `less docs/BOT_COMPARISON.md`
- **Integration Details**: `cat INTEGRATION_SUMMARY.md`
- **Test Results**: `cat docs/TEST_RESULTS.md`

---

**Status**: ✅ Both bots operational  
**Last Updated**: 2025-11-03  
**Ready to trade**: Paper simulation ✅ | Analyzer mode ✅
