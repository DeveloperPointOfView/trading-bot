# Kite Connect Historical Data Guide

## 📊 Historical Data Limits per API Request

Kite Connect allows fetching different amounts of historical data based on the candle interval:

| Interval | Max Days/Request | Candles/Trading Day (NSE) | Total Candles (Max) |
|----------|------------------|---------------------------|---------------------|
| **1m (minute)** | 30 days | ~375 | ~11,250 |
| **3m** | 90 days | ~125 | ~11,250 |
| **5m** | 90 days | ~75 | ~6,750 |
| **10m** | 90 days | ~37 | ~3,330 |
| **15m** | 90 days | ~25 | ~2,250 |
| **30m** | 90 days | ~12 | ~1,080 |
| **60m (hour)** | 365 days | ~6 | ~2,190 |
| **day** | 2000 days | 1 | 2,000 |

## 🎯 Current Bot Configuration

### Our Strategy: EMA Crossover (9/21)
```bash
SHORT_EMA=9   # Fast EMA period
LONG_EMA=21   # Slow EMA period
```

**Minimum Data Needed:**
- We need at least **21 candles** to calculate the 21-period EMA
- Recommended: **30-50 candles** for accuracy
- This translates to different time periods based on interval:

| Interval | Candles Needed | Actual Time Period |
|----------|---------------|-------------------|
| 1m | 30 candles | ~30 minutes (same day) |
| 5m | 30 candles | ~2.5 hours (same day) |
| 15m | 30 candles | ~7.5 hours (1-2 days) |
| 1 hour | 30 candles | ~5 trading days |
| 1 day | 30 candles | ~30 trading days |

### Optimized Settings for 1-Minute Candles

**Current `.env` Configuration:**
```bash
INTERVAL=1m          # 1-minute candles
HISTORY_DAYS=1       # Fetch 1 day of data
REFRESH_SECONDS=180  # Refresh every 3 minutes
```

**Why This is Optimal:**
1. **1 day** gives us ~375 candles (more than enough for EMA 21)
2. **Single API call** per refresh (efficient)
3. **Recent data** ensures accurate signals
4. **3-minute refresh** balances freshness vs API usage

## 📈 API Usage Calculations

### Scenario 1: Current Setup (1m interval, 1 day, 180s refresh)
```
Fetches per hour: 60 ÷ 3 = 20 requests
Daily usage (6.5 hour trading): 20 × 6.5 = 130 API calls
Percentage of 500 limit: 26%

✅ Excellent - leaves plenty of quota
✅ Fresh data every 3 minutes
✅ ~375 candles per fetch (ideal for EMA calculation)
```

### Scenario 2: Faster Refresh (1m interval, 1 day, 120s refresh)
```
Fetches per hour: 60 ÷ 2 = 30 requests
Daily usage: 30 × 6.5 = 195 API calls
Percentage: 39%

✅ Still good - acceptable usage
✅ Fresher data every 2 minutes
```

### Scenario 3: Very Fast (1m interval, 1 day, 60s refresh)
```
Fetches per hour: 60 requests
Daily usage: 60 × 6.5 = 390 API calls
Percentage: 78%

⚠️  High usage but within limit
⚠️  Consider only if you need very fresh data
```

### Scenario 4: Conservative (5m interval, 2 days, 300s refresh)
```
Fetches per hour: 12 requests
Daily usage: 12 × 6.5 = 78 API calls
Percentage: 16%

✅ Very low usage
✅ Good for multiple symbols
⚠️  Less granular signals (5m candles)
```

## 🎛️ Optimization Strategies

### For Single Symbol Trading (Current Setup)
**Best Configuration:**
```bash
INTERVAL=1m
HISTORY_DAYS=1
REFRESH_SECONDS=180
```
- **Usage**: 130 calls/day (26%)
- **Data quality**: Excellent
- **Signal freshness**: Very good

### For Multi-Symbol Trading
If you want to trade multiple symbols:

**Option A: 5-Minute Candles**
```bash
INTERVAL=5m
HISTORY_DAYS=1
REFRESH_SECONDS=300  # 5 minutes
```
- **Per symbol**: 78 calls/day
- **Max symbols with 500 limit**: ~6 symbols
- **Signal quality**: Good (slightly less granular)

**Option B: Staggered Refresh**
Implement logic to refresh different symbols at different times:
- Symbol 1: refresh at 0, 3, 6, 9... minutes
- Symbol 2: refresh at 1, 4, 7, 10... minutes
- Symbol 3: refresh at 2, 5, 8, 11... minutes

### For Maximum Data Collection
If you want to collect historical data:

**Full 30-Day Minute Data:**
```bash
INTERVAL=1m
HISTORY_DAYS=30  # Maximum for minute candles
```
- **Single call** returns ~11,250 candles
- Use this for:
  - Initial backtesting
  - Building historical dataset
  - Long-term analysis
- **Don't use** for frequent refreshes (waste of data)

## 💡 Key Insights

### 1. Data Retention
**The bot doesn't need to fetch the maximum every time:**
- For EMA(21), we only need ~30 recent candles
- Fetching 1 day (375 candles) gives us plenty of buffer
- No need to fetch 30 days every 3 minutes!

### 2. Refresh Strategy
**Current approach is optimal:**
```
Every 180 seconds:
  1. Fetch last 1 day of 1m candles (~375 candles)
  2. Calculate EMA(9) and EMA(21)
  3. Check for crossover
  4. Take action if signal detected
```

### 3. WebSocket for LTP
**Real-time price updates don't use API quota:**
- WebSocket provides tick-by-tick LTP
- No API calls for price monitoring
- API only used for historical OHLCV data

### 4. Paper Trading Efficiency
**Your setup is perfect for paper trading:**
```
API Usage Breakdown:
- Historical data: 130 calls/day
- Order placement: 0 calls (simulated)
- Position management: 0 calls (simulated)
- LTP updates: 0 calls (WebSocket)

Total: 130/500 API calls (26% usage)
```

## 🔧 Recommended Configurations by Use Case

### Day Trading (Current)
```bash
INTERVAL=1m
HISTORY_DAYS=1
REFRESH_SECONDS=180
# Usage: 26% | Quality: Excellent | Signals: Fresh
```

### Swing Trading
```bash
INTERVAL=15m
HISTORY_DAYS=2
REFRESH_SECONDS=900  # 15 minutes
# Usage: 5% | Quality: Good | Signals: Hourly
```

### Multi-Symbol Scalping
```bash
INTERVAL=5m
HISTORY_DAYS=1
REFRESH_SECONDS=300
# Usage per symbol: 16% | Up to 6 symbols possible
```

### Long-term Analysis
```bash
INTERVAL=day
HISTORY_DAYS=100
REFRESH_SECONDS=3600  # 1 hour
# Usage: 1% | Quality: Daily | Signals: Long-term
```

## 📊 Data Point Examples

### 1-Minute Candles (Current)
```
Request: 1 day of RELIANCE 1m data
Response: ~375 candles
Data: Open, High, Low, Close, Volume for each minute
Size: Enough for EMA(21) with 354 candles buffer
API Cost: 1 request
```

### 5-Minute Candles
```
Request: 1 day of RELIANCE 5m data
Response: ~75 candles
Data: Open, High, Low, Close, Volume for each 5-min
Size: Enough for EMA(21) with 54 candles buffer
API Cost: 1 request
```

## ✅ Current Bot Optimization

Your bot is already optimized:

1. ✅ **Uses 1m interval** for granular signals
2. ✅ **Fetches 1 day** (optimal for EMA calculation)
3. ✅ **Refreshes every 3 min** (balances freshness & API)
4. ✅ **Paper trading** (no API quota for orders)
5. ✅ **WebSocket LTP** (no API quota for prices)
6. ✅ **Single symbol** (well within limits)

**Result**: Using only 26% of daily API quota while maintaining excellent signal quality! 🎯
