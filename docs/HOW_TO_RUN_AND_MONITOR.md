# How to Run and Monitor Your EMA Crossover Bot

## ✅ Your Setup is Ready!

Your bot is **properly configured** and the API key is **valid**. Here's what's working:

- ✅ API Key: Valid and authenticated
- ✅ Paper Trading Mode: Active (10,000,000 virtual cash)
- ✅ OpenAlgo API: Accessible at http://127.0.0.1:5050
- ✅ WebSocket: Connected for real-time price updates
- ✅ Symbol: RELIANCE on NSE
- ✅ Strategy: EMA 9/21 crossover, 1-minute interval

---

## 🚀 How to Run Your Bot

### Step 1: Open Terminal and Navigate to Bot Directory
```bash
cd /Users/tripti/Documents/ema_crossover_realtime_bot
```

### Step 2: Activate Python Environment (if you have one)
```bash
# If you created a virtual environment:
source venv/bin/activate  # or .venv/bin/activate

# Otherwise, ensure required packages are installed:
pip install openalgo pandas apscheduler pytz python-dotenv
```

### Step 3: Run the Bot
```bash
python ema_crossover_realtime.py
```

You should see output like:
```
2025-11-03 15:30:00,123 - INFO - 🚀 Starting EMA Crossover Bot (Paper Trading Mode)
2025-11-03 15:30:00,456 - INFO - Connected to OpenAlgo API
2025-11-03 15:30:00,789 - INFO - Symbol: RELIANCE | Interval: 1m | EMA: 9/21
2025-11-03 15:30:01,012 - INFO - WebSocket connected for real-time LTP
2025-11-03 15:30:05,234 - INFO - EMA values calculated: fast=2456.78, slow=2458.45
```

---

## 📊 Where to Monitor Your Bot Activity

### ❌ **NOT in Analyzer Dashboard**
The **Analyzer Dashboard** (`http://127.0.0.1:5050/analyzer`) shows only **internal sandbox positions**, not your external bot's activity.

### ✅ **Monitor Your Bot Here:**

#### 1. **API Logs** - See All Bot API Calls
URL: http://127.0.0.1:5050/logs

This shows:
- Every API call your bot makes
- Order placement requests
- Position queries
- Timestamps and response codes

#### 2. **Order Book** - See All Orders Placed
URL: http://127.0.0.1:5050/orderbook

This shows:
- All orders placed by your bot
- Order status (pending, executed, rejected)
- Order details (symbol, quantity, price, action)

#### 3. **Trade Book** - See All Executed Trades
URL: http://127.0.0.1:5050/tradebook

This shows:
- All filled orders
- Entry/exit prices
- Timestamps
- P&L details

#### 4. **Positions** - See Current Open Positions
URL: http://127.0.0.1:5050/positions

This shows:
- Currently open positions from your bot
- Unrealized P&L
- Quantity held

---

## 🔍 Testing Your Bot (Before Market Hours)

Since your bot uses **WebSocket for real-time LTP** and EMA calculations, you can test it even outside market hours:

### Option 1: Run with Mock Data (Recommended for Testing)
The bot will connect and wait for real-time data. During non-market hours, it won't get LTP updates.

### Option 2: Test API Connection
```bash
# Test if bot can connect and authenticate:
python -c "
from openalgo import api
import os
from dotenv import load_dotenv

load_dotenv()
client = api(
    api_key=os.getenv('OPENALGO_API_KEY'),
    host=os.getenv('API_HOST')
)

# Test funds endpoint
print('Testing API connection...')
funds = client.funds()
print(f'✅ API Connected! Available cash: {funds}')
"
```

---

## 🛠️ Troubleshooting

### Bot Shows "Connection Error"
- Check OpenAlgo is running: `docker ps` (should see `openalgo-web`)
- Test API manually: `curl -X POST http://127.0.0.1:5050/api/v1/funds -H "Content-Type: application/json" -d '{"apikey":"YOUR_API_KEY"}'`

### WebSocket Not Connected
- Check WebSocket proxy: `curl http://127.0.0.1:8765/` (should respond)
- Restart OpenAlgo container: `docker restart openalgo-web`

### No Orders Showing in Order Book
- Verify bot is running and showing "Order placed" in console
- Check `/logs` to see if API calls are being made
- Ensure market hours for RELIANCE (NSE: 9:15 AM - 3:30 PM IST)

### Bot Not Placing Orders Despite Crossover
- Check logs for "ORDER LIMIT" or "API LIMIT" messages
- Verify `MAX_ORDERS_PER_DAY` setting in bot
- Check if `TRADING_MODE=paper` in .env

---

## 📈 Expected Behavior

### During Market Hours:
1. Bot connects to WebSocket and receives real-time LTP for RELIANCE
2. Calculates EMA 9 and EMA 21 every minute
3. On bullish crossover (EMA 9 crosses above EMA 21): Places BUY order
4. On bearish crossover (EMA 9 crosses below EMA 21): Places SELL order
5. At 3:20 PM IST: Automatically squares off all positions

### You'll See:
- **Console**: Real-time logs with EMA values, crossover signals, order confirmations
- **http://127.0.0.1:5050/logs**: API request logs
- **http://127.0.0.1:5050/orderbook**: Orders placed by bot
- **http://127.0.0.1:5050/tradebook**: Executed trades
- **http://127.0.0.1:5050/positions**: Current positions

---

## 🎯 Next Steps

1. **Run the bot**: `cd /Users/tripti/Documents/ema_crossover_realtime_bot && python ema_crossover_realtime.py`
2. **Open OpenAlgo web UI**: http://127.0.0.1:5050
3. **Login** with your credentials (VikrantAdmin)
4. **Navigate to `/logs`** to see bot activity
5. **Monitor `/orderbook`** and `/positions`** for trades

---

## 💡 Pro Tips

- **Keep bot running in a separate terminal** so you can see real-time logs
- **Use `screen` or `tmux`** for long-running bot sessions:
  ```bash
  screen -S ema_bot
  cd /Users/tripti/Documents/ema_crossover_realtime_bot
  python ema_crossover_realtime.py
  # Press Ctrl+A then D to detach
  # Reattach with: screen -r ema_bot
  ```
- **Check health endpoint** before running bot: http://127.0.0.1:5050/health
- **Paper trading is safe** - no real money involved, perfect for testing

---

## 📞 Need Help?

- **OpenAlgo Docs**: https://docs.openalgo.in
- **Discord Community**: https://openalgo.in/discord
- **Check logs**: `docker logs openalgo-web`

Happy Trading! 📊🚀
