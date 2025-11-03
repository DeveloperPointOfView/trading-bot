# EMA Crossover Real-time Trading Bot Instructions

## Project Architecture

This is a real-time algorithmic trading bot implementing an EMA (Exponential Moving Average) crossover strategy using the OpenAlgo platform. The bot operates in **playground/paper trading mode only** - no real money is involved.

### Core Components
- **Single-file architecture**: `ema_crossover_realtime.py` contains the entire trading system
- **Real-time data**: WebSocket connection for live LTP (Last Traded Price) updates
- **Historical analysis**: Periodic refresh of OHLCV bars for EMA calculations
- **Automated execution**: Market orders placed on crossover signals
- **Risk management**: Auto square-off at 15:20 IST and daily P&L reporting

### Data Flow
1. **Bootstrap**: Fetch 3 days of historical bars → compute EMAs → detect initial signal
2. **Live updates**: WebSocket streams LTP updates every second
3. **Periodic refresh**: Re-fetch bars every 30s to update EMA calculations
4. **Signal detection**: Compare last 2 EMA values to detect crossovers
5. **Order execution**: Place MARKET orders via OpenAlgo REST API
6. **Daily cleanup**: Auto square-off and generate CSV trade report

## Configuration & Environment

All configuration is environment-driven via `.env` file:

```bash
# Required OpenAlgo connection
OPENALGO_API_KEY=your-api-key-here
OPENALGO_API_HOST=http://127.0.0.1:5000

# Trading parameters  
SYMBOL=RELIANCE          # Stock symbol
EXCHANGE=NSE             # Exchange (NSE/BSE)
SHORT_EMA=9              # Fast EMA period
LONG_EMA=21              # Slow EMA period
QUANTITY=1               # Order quantity
PRODUCT=MIS              # MIS for intraday

# Strategy timing
REFRESH_SECONDS=30       # Bar refresh interval
HISTORY_DAYS=3           # Historical data lookback
```

## Critical Dependencies & Setup

**Prerequisites**:
- OpenAlgo platform running locally (playground mode)
- Python packages: `openalgo`, `pandas`, `apscheduler`, `pytz`, `python-dotenv`

**Startup sequence**:
1. Load environment variables from `.env`
2. Initialize OpenAlgo client with API key and host
3. Fetch initial historical data and compute EMAs
4. Establish WebSocket connection for live LTP
5. Start APScheduler with 3 jobs: refresh, square-off, reporting

## Trading Logic Patterns

### Signal Detection
- **Bullish crossover**: Short EMA crosses above Long EMA → BUY signal
- **Bearish crossover**: Short EMA crosses below Long EMA → SELL signal
- **State tracking**: `last_signal` prevents duplicate orders on same signal

### Order Management
- **Order type**: Always MARKET orders (immediate execution)
- **Strategy isolation**: All orders tagged with `STRATEGY_NAME` for tracking
- **Error handling**: Failed orders logged but don't stop the bot

### Time-based Operations (IST timezone)
- **15:20 IST**: Auto square-off all positions (`client.closeposition`)
- **15:25 IST**: Generate daily trade report with P&L calculation
- **Every 30s**: Refresh historical bars and evaluate signals

## Key Development Patterns

### Global State Management
```python
# Critical global variables
bar_df = pd.DataFrame()    # Current OHLCV data with EMAs
last_signal = 0            # Track last crossover (1=bullish, -1=bearish, 0=none)
trade_log = []             # Store executed trades for P&L reporting
last_ltp = None            # Latest price for P&L calculations
```

### Error Resilience
- All API calls wrapped in try/except blocks
- WebSocket failures don't crash the main loop
- Scheduler jobs run independently (one failure doesn't affect others)

### Data Handling
- **Timezone aware**: All datetime operations use `Asia/Kolkata` timezone
- **DataFrame operations**: Uses pandas for OHLCV data and TA calculations
- **EMA calculation**: Leverages OpenAlgo's `ta.ema()` function, not custom implementation

## Testing & Debugging

**Local development**:
1. Ensure OpenAlgo app is running in playground mode on port 5000
2. Set valid API key in `.env` file
3. Run: `python ema_crossover_realtime.py`
4. Monitor console logs for LTP updates and signal detection

**Key log patterns**:
- `LTP Update:` - Real-time price feeds
- `Detected BULLISH/BEARISH crossover` - Trading signals
- `Placing BUY/SELL MARKET order` - Order execution
- `Auto square-off triggered` - End-of-day cleanup

**File outputs**:
- `daily_trade_report_YYYYMMDD.csv` - Trade log with P&L calculations

## Common Modifications

When adding features, maintain the single-file architecture and consider:
- **New indicators**: Add to `compute_emas()` function using OpenAlgo's TA library
- **Position sizing**: Modify `QUANTITY` calculation in `place_market_order()`
- **Risk management**: Add stop-loss logic to the signal detection flow
- **Multi-symbol**: Extend the WebSocket subscription pattern for multiple instruments