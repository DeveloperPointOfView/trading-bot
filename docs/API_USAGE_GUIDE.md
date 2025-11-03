# API Rate Limiting Guide

## 🚦 API Request Management for Zerodha (500 requests/day limit)

Your trading bot now includes intelligent API rate limiting to prevent exceeding your Zerodha API quota.

---

## ⚙️ Configuration (`.env`)

```bash
# API Rate Limiting Settings
MAX_API_REQUESTS_PER_DAY=500      # Your daily API limit (Zerodha default)
API_WARNING_THRESHOLD=450          # Get alerts at 90% usage
```

---

## 📊 How It Works

### 1. **Automatic Request Counting**
- Every API call is logged and counted
- Counter resets automatically at midnight (IST)
- Tracks: `history`, `placeorder`, `closeposition` requests

### 2. **Smart Limits**
- **Before limit**: Normal operation
- **At 450 requests**: ⚠️ Warning messages start appearing
- **At 500 requests**: 🚫 Bot stops making API calls to protect your quota

### 3. **What Gets Counted**
Each of these operations counts as 1 API request:
- ✅ Fetching historical data (every 30 seconds)
- ✅ Placing buy/sell orders (only in LIVE mode)
- ✅ Auto square-off (only in LIVE mode)

### 4. **What Doesn't Count**
- ❌ Paper trading orders (simulated, no real API calls)
- ❌ WebSocket LTP updates (uses separate connection)
- ❌ Internal calculations and logging

---

## 📈 Expected Daily Usage

### Paper Trading Mode (Current Setup)
```
30-second refresh interval = 2 requests/minute
2 requests/min × 60 min × 6.5 hours (market hours) = ~780 requests

⚠️ This exceeds your 500 limit!
```

### **Recommended Settings for 500 Request Limit:**

#### Option 1: Longer Refresh Interval
```bash
REFRESH_SECONDS=60  # 1 minute instead of 30 seconds
# Usage: ~390 requests/day ✅
```

#### Option 2: Reduce History Days
```bash
HISTORY_DAYS=1      # Fetch 1 day instead of 3
REFRESH_SECONDS=45  # 45 seconds
# Usage: ~520 requests/day (slightly over, but workable)
```

#### Option 3: Trade Specific Hours Only
Modify the bot to run only during specific market hours (e.g., 10 AM - 3 PM)
```bash
REFRESH_SECONDS=30  # Keep 30 seconds
# Usage: ~300 requests/day ✅
```

---

## 🔍 Monitoring API Usage

### Real-time Monitoring
The bot logs API usage automatically:
```
📊 API Usage: 50/500 requests (10%)
📊 API Usage: 100/500 requests (20%)
⚠️ API LIMIT WARNING! 450/500 requests used (90%)
```

### Daily Reports
At 15:25 IST, the daily report shows:
```
=== 📊 DAILY TRADE REPORT ===
Trading Mode: PAPER
API Requests Used: 387/500 (77%)
```

### CSV Logs
API usage is saved daily:
- File: `api_usage_log_YYYYMMDD.csv`
- Contains: timestamp, endpoint, cumulative count

---

## 🛡️ Protection Features

### 1. **Pre-request Check**
Before every API call, the bot checks:
- ✅ Is daily limit reached?
- ✅ Is it approaching the limit?

### 2. **Graceful Degradation**
When limit is reached:
- 🚫 Stops making new API requests
- ✅ Bot continues running (doesn't crash)
- ✅ Will resume next day when counter resets
- ⚠️ Logs error messages clearly

### 3. **Daily Auto-reset**
- Automatically resets counter at midnight IST
- No manual intervention needed
- Logs the reset event

---

## 💡 Optimization Tips

### For Paper Trading (Current Mode)
Since you're using paper trading, you can:
1. **Increase refresh interval** to reduce API calls
2. **Use cached data** more aggressively
3. **Reduce history days** to minimum needed for EMA calculation

### For Live Trading
If you switch to live mode:
- Actual order placement will consume API quota
- Plan for: historical data + order placement + square-off
- Example: 300 data requests + 50 orders + 1 square-off = 351 total

---

## 📋 Current Configuration Summary

```
Trading Mode: PAPER (no real money)
Starting Capital: ₹1,00,000
Refresh Interval: 30 seconds
Daily API Limit: 500 requests
Warning Threshold: 450 requests (90%)

Expected Usage (full trading day):
- History API calls: ~780/day (EXCEEDS LIMIT!)

⚠️ RECOMMENDED ACTION:
Change REFRESH_SECONDS=60 in .env file
```

---

## 🔧 How to Adjust Settings

1. **Open `.env` file**
2. **Modify these values:**
   ```bash
   REFRESH_SECONDS=60              # Increase to reduce API calls
   MAX_API_REQUESTS_PER_DAY=500    # Your actual daily limit
   API_WARNING_THRESHOLD=450        # When to show warnings
   ```
3. **Restart the bot**
4. **Monitor the logs** to see actual usage

---

## 📊 Sample API Usage Calculation

| Refresh Interval | Requests/Hour | Daily Usage (6.5 hrs) | Fits in 500? |
|-----------------|---------------|----------------------|--------------|
| 30 seconds      | 120           | ~780                 | ❌ No        |
| 45 seconds      | 80            | ~520                 | ⚠️ Tight     |
| 60 seconds      | 60            | ~390                 | ✅ Yes       |
| 90 seconds      | 40            | ~260                 | ✅ Yes       |
| 120 seconds     | 30            | ~195                 | ✅ Yes       |

**Recommendation**: Use 60-90 second refresh for safety margin.

---

## 🆘 What If Limit Is Reached?

If you see this error:
```
🚫 API LIMIT REACHED! 500/500 requests used today
```

**Actions:**
1. ✅ Bot will stop making API calls automatically
2. ✅ Bot continues running (doesn't crash)
3. ✅ Counter resets at midnight IST
4. ✅ Check `api_usage_log_YYYYMMDD.csv` for details
5. ✅ Adjust `REFRESH_SECONDS` for next day

---

## ✅ Best Practices

1. **Start Conservative**: Use 60-90 second refresh initially
2. **Monitor First Day**: Check actual API usage in logs
3. **Adjust Gradually**: Fine-tune refresh interval based on real data
4. **Keep Buffer**: Don't use 100% of quota (aim for 80-90%)
5. **Check Logs Daily**: Review `api_usage_log_*.csv` files

---

**Your bot is now protected from exceeding API limits!** 🎉
