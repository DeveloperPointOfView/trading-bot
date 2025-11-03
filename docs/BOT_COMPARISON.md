# EMA Bot Comparison: Paper Trading vs Analyzer Mode

## Overview

This project now includes **TWO** different approaches to trading bot development:

1. **Original Paper Trading Bot** (`ema_crossover_realtime.py`) - Local simulation
2. **Analyzer Mode Bot** (`ema_analyzer_mode.py`) - OpenAlgo API integration

Both bots use the same EMA crossover strategy but differ in how they interact with OpenAlgo.

---

## 🔄 Key Differences

### 1. Paper Trading Bot (Original)
**File**: `src/ema_crossover_realtime.py`

#### How It Works:
- ✅ Simulates orders **locally** in Python
- ✅ Manages positions using global variables
- ✅ Calculates P&L internally
- ✅ No API calls for order placement
- ✅ WebSocket for real-time LTP updates

#### Advantages:
- ✅ Fast development and testing
- ✅ No need to configure OpenAlgo
- ✅ Works offline (except for data fetching)
- ✅ Complete control over simulation logic

#### Disadvantages:
- ❌ Orders not logged in OpenAlgo
- ❌ No validation by OpenAlgo
- ❌ Separate from OpenAlgo ecosystem
- ❌ Manual P&L tracking required
- ❌ Cannot see positions in OpenAlgo dashboard
- ❌ Requires code changes to go live

**Use Case**: Quick strategy prototyping and backtesting

---

### 2. Analyzer Mode Bot (New)
**File**: `src/ema_analyzer_mode.py`

#### How It Works:
- ✅ Makes **real API calls** to OpenAlgo
- ✅ Uses `placesmartorder()` API
- ✅ OpenAlgo validates orders
- ✅ When analyzer mode ON: Orders simulated by OpenAlgo
- ✅ When analyzer mode OFF: Orders sent to broker (LIVE!)
- ✅ Full visibility in OpenAlgo dashboard

#### Advantages:
- ✅ Full OpenAlgo integration
- ✅ All activity logged in `/logs`
- ✅ Visible in OpenAlgo dashboard
- ✅ Orders, positions, P&L tracked by OpenAlgo
- ✅ **Seamless transition to live trading** (just toggle analyzer mode)
- ✅ Production-ready architecture

#### Disadvantages:
- ⚠️ Requires OpenAlgo running with analyzer mode enabled
- ⚠️ Slightly slower (API calls vs local simulation)
- ⚠️ Depends on OpenAlgo availability

**Use Case**: Production deployment and serious trading

---

## 📊 Feature Comparison

| Feature | Paper Trading Bot | Analyzer Mode Bot |
|---------|-------------------|-------------------|
| **Order Placement** | Simulated locally | Real API calls to OpenAlgo |
| **Position Tracking** | Global variables | OpenAlgo position book |
| **P&L Calculation** | Manual | Automatic by OpenAlgo |
| **OpenAlgo Dashboard** | ❌ Not visible | ✅ Fully visible |
| **API Logging** | ❌ No logs | ✅ All calls logged in `/logs` |
| **Validation** | Local only | ✅ OpenAlgo validates |
| **Live Trading** | Requires code changes | ✅ Just toggle analyzer mode |
| **Setup Complexity** | Low | Medium (need analyzer mode) |
| **Development Speed** | Fast | Medium |
| **Production Ready** | No | ✅ Yes |

---

## 🚀 Setup Instructions

### Paper Trading Bot (Original)

```bash
# 1. Configure .env (port 5000 or 5050)
OPENALGO_API_HOST=http://127.0.0.1:5000

# 2. Run bot
python src/ema_crossover_realtime.py
```

**That's it!** No analyzer mode needed.

---

### Analyzer Mode Bot (New)

#### Step 1: Enable Analyzer Mode in OpenAlgo

**Option A: Web UI**
```
1. Login to OpenAlgo (http://localhost:5050)
2. Go to Settings → Analyzer
3. Toggle ON analyzer mode
4. UI switches to Garden theme (green) ✅
```

**Option B: API**
```bash
curl -X POST http://localhost:5050/api/v1/analyzer/toggle \
  -H "Content-Type: application/json" \
  -d '{"apikey": "YOUR_API_KEY"}'
```

**Option C: Python Script**
```python
import openalgo
client = openalgo.AccountAPI(api_key="YOUR_KEY", host="http://127.0.0.1:5050")
response = client.toggleanalyzerstatus()
print(response)  # Check if analyze_mode is True
```

#### Step 2: Verify Analyzer Mode

```bash
# Check status
curl -X POST http://localhost:5050/api/v1/analyzer/status \
  -H "Content-Type: application/json" \
  -d '{"apikey": "YOUR_API_KEY"}'

# Response should show:
# {"status": "success", "data": {"analyze_mode": true}}
```

#### Step 3: Configure .env

```bash
# Use port 5050 for analyzer mode
OPENALGO_API_HOST=http://127.0.0.1:5050
INTERVAL=15m           # Longer interval for analyzer mode
QUANTITY=10            # More realistic quantity
REFRESH_SECONDS=120    # Check every 2 minutes
```

#### Step 4: Run Bot

```bash
python src/ema_analyzer_mode.py
```

**Expected Console Output:**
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
💰 Available Cash: ₹100,000.00
================================================================================
🎯 Bot is running. Press Ctrl+C to stop.
```

---

## 🔍 Monitoring

### Paper Trading Bot
- **Console**: Real-time LTP, signals, simulated orders
- **CSV Reports**: `daily_trade_report_YYYYMMDD.csv`
- **Logs**: Console only

### Analyzer Mode Bot
- **Console**: Real-time LTP, signals, API responses
- **OpenAlgo Dashboard**: 
  - `/logs` - All API requests
  - `/orderbook` - Validated orders
  - `/positionbook` - Positions
  - `/tradebook` - Executed trades
- **Reports**: `reports/daily_report_YYYYMMDD.txt`
- **Logs**: `logs/ema_analyzer_mode.log`

---

## 🔄 Switching to Live Trading

### Paper Trading Bot
1. **Not recommended** - bot is designed for paper trading only
2. Would require significant code changes
3. Better to use analyzer mode bot for live trading

### Analyzer Mode Bot ✅
1. **Disable analyzer mode** in OpenAlgo:
   - Web UI: Settings → Analyzer → Toggle OFF
   - UI switches back to Light/Dark theme
   
2. **No bot code changes needed** - same script works!

3. **Verify broker connection** before disabling analyzer mode

4. **Start small** - test with minimal quantity first

---

## ⚙️ Configuration Recommendations

### For Development/Testing (Paper Trading Bot)
```bash
OPENALGO_API_HOST=http://127.0.0.1:5000
INTERVAL=1m
QUANTITY=1
REFRESH_SECONDS=30
```

### For Analyzer Mode Testing (Analyzer Bot)
```bash
OPENALGO_API_HOST=http://127.0.0.1:5050
INTERVAL=15m
QUANTITY=10
REFRESH_SECONDS=120
```

### For Live Trading (Analyzer Bot with mode OFF)
```bash
OPENALGO_API_HOST=http://127.0.0.1:5050
INTERVAL=15m
QUANTITY=10           # Start small!
REFRESH_SECONDS=120
```

---

## 🎯 Which Bot Should You Use?

### Use Paper Trading Bot If:
- ✅ Just learning/experimenting with strategies
- ✅ Want quick prototyping without OpenAlgo setup
- ✅ Testing new EMA parameters
- ✅ Developing new features locally

### Use Analyzer Mode Bot If:
- ✅ Want realistic trading simulation
- ✅ Need OpenAlgo dashboard visibility
- ✅ Planning to go live eventually
- ✅ Want production-ready architecture
- ✅ Need audit trail of all activity

---

## 📝 Integration Notes

Both bots share the same configuration in `.env`:
- `SYMBOL`, `EXCHANGE`, `SHORT_EMA`, `LONG_EMA`, `QUANTITY`
- `OPENALGO_API_KEY` works for both
- `OPENALGO_API_HOST` - use port 5000 or 5050 depending on your OpenAlgo setup

You can run **BOTH** bots simultaneously on different symbols or test different parameters!

---

## 🔧 Troubleshooting

### Paper Trading Bot
**Issue**: WebSocket connection fails
- **Fix**: Check OpenAlgo WebSocket is running on port 8765

**Issue**: Historical data fails
- **Fix**: Verify API key and host are correct

### Analyzer Mode Bot
**Issue**: Orders not showing in OpenAlgo
- **Fix**: Enable analyzer mode in OpenAlgo first

**Issue**: Bot says analyzer mode OFF but I enabled it
- **Fix**: Restart OpenAlgo after enabling analyzer mode

**Issue**: API connection fails
- **Fix**: Verify OpenAlgo is running on port 5050

---

## 📊 Migration Path

**Recommended approach for serious traders:**

1. **Start**: Paper Trading Bot for strategy development
2. **Test**: Analyzer Mode Bot with analyzer mode ON
3. **Verify**: Monitor OpenAlgo dashboard, check logs
4. **Go Live**: Analyzer Mode Bot with analyzer mode OFF

This gives you confidence at each step before risking real money!

---

## 🚨 Safety Warnings

### Paper Trading Bot
- ⚠️ Does NOT place real orders
- ⚠️ Simulation may not match real market conditions
- ⚠️ No slippage or execution delays simulated

### Analyzer Mode Bot (Analyzer ON)
- ✅ Safe - no real broker orders
- ✅ Full validation by OpenAlgo
- ✅ Can test without risk

### Analyzer Mode Bot (Analyzer OFF)
- 🔴 **REAL MONEY AT RISK!**
- 🔴 Orders sent to broker
- 🔴 Test thoroughly before going live!

---

## 📚 Additional Resources

- **OpenAlgo Docs**: https://docs.openalgo.in
- **Analyzer Mode Guide**: https://docs.openalgo.in/analyzer-mode
- **API Reference**: https://docs.openalgo.in/api

---

**Last Updated**: 2025-11-03  
**Both bots tested and working** ✅
