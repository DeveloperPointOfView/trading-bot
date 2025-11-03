#!/usr/bin/env python3
"""
EMA Crossover Bot with OpenAlgo Analyzer Mode
Integrates the analyzer mode logic from ema_analyzer_bot into the current project

Key Differences from Paper Trading:
- Makes real API calls to OpenAlgo (not simulated)
- Uses OpenAlgo's analyzer mode for safe testing
- Full validation and logging in OpenAlgo
- Seamless transition to live trading (just disable analyzer mode)
"""

import os
import logging
import pandas as pd
import openalgo
from datetime import datetime
from dotenv import load_dotenv
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
import pytz
import signal
import sys

# Load environment variables
load_dotenv()

# Configure logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/ema_analyzer_mode.log'),
        logging.StreamHandler()
    ]
)

class OpenAlgoClient:
    """
    Wrapper for OpenAlgo SDK with proper error handling.
    This replaces the local paper trading simulation with real API calls.
    """
    
    def __init__(self, api_key, host):
        self.api_key = api_key
        self.host = host
        self.account_api = openalgo.AccountAPI(api_key=api_key, host=host)
        self.order_api = openalgo.OrderAPI(api_key=api_key, host=host)
        self.data_api = openalgo.DataAPI(api_key=api_key, host=host)
        
    def check_analyzer_status(self):
        """Check if analyzer mode is enabled in OpenAlgo"""
        try:
            response = self.account_api.analyzerstatus()
            if isinstance(response, dict) and response.get('status') == 'success':
                data = response.get('data', {})
                if isinstance(data, dict):
                    return data.get('analyze_mode', False)
            return False
        except Exception as e:
            logging.error(f"Failed to check analyzer status: {e}")
            return False
    
    def get_funds(self):
        """Get account funds from OpenAlgo"""
        try:
            response = self.account_api.funds()
            if isinstance(response, dict) and response.get('status') == 'success':
                return response.get('data', {})
            return None
        except Exception as e:
            logging.error(f"Failed to get funds: {e}")
            return None
    
    def get_positions(self):
        """Get current positions from OpenAlgo"""
        try:
            response = self.account_api.positionbook()
            if isinstance(response, dict) and response.get('status') == 'success':
                return response.get('data', [])
            return []
        except Exception as e:
            logging.error(f"Failed to get positions: {e}")
            return []
    
    def place_order(self, symbol, exchange, quantity, action, product="MIS"):
        """
        Place order using OpenAlgo API.
        In analyzer mode: OpenAlgo validates but doesn't execute with broker.
        In live mode: Order is sent to broker.
        """
        try:
            response = self.order_api.placesmartorder(
                symbol=symbol,
                action=action,  # BUY or SELL
                exchange=exchange,
                pricetype="MARKET",
                product=product,
                quantity=int(quantity),
                position_size=int(quantity)  # Required parameter for placesmartorder
            )
            logging.info(f"📊 Order Response: {response}")
            return response
        except Exception as e:
            logging.error(f"Failed to place order: {e}")
            return None
    
    def close_position(self, symbol, exchange, product="MIS"):
        """Close all positions for a symbol"""
        try:
            # closeposition uses strategy name, not symbol/exchange/product
            response = self.order_api.closeposition(
                strategy=f"{symbol}_{exchange}"  # Use strategy identifier
            )
            logging.info(f"🔄 Close Position Response: {response}")
            return response
        except Exception as e:
            logging.error(f"Failed to close position: {e}")
            return None
    
    def get_historical_data(self, symbol, exchange, interval="1m", duration=50):
        """Get historical OHLCV data from OpenAlgo"""
        try:
            from datetime import datetime, timedelta
            import pytz
            
            # Calculate date range based on duration (in days)
            ist = pytz.timezone('Asia/Kolkata')
            end_dt = datetime.now(ist)
            start_dt = end_dt - timedelta(days=duration)
            start_date = start_dt.strftime("%Y-%m-%d")
            end_date = end_dt.strftime("%Y-%m-%d")
            
            response = self.data_api.history(
                symbol=symbol,
                exchange=exchange,
                interval=interval,
                start_date=start_date,
                end_date=end_date
            )
            
            # Handle DataFrame response
            if isinstance(response, pd.DataFrame):
                if not response.empty:
                    return response.to_dict('records')
                return []
            elif isinstance(response, dict) and response.get('status') == 'success':
                return response.get('data', [])
            return []
        except Exception as e:
            logging.error(f"Failed to get historical data: {e}")
            return []


class EMAAnalyzerBot:
    """
    EMA Crossover Strategy Bot using OpenAlgo Analyzer Mode
    
    Strategy:
    - Calculates 9/21 EMA crossover (configurable)
    - Generates BUY/SELL signals
    - Places orders via OpenAlgo API
    - OpenAlgo handles position tracking and validation
    """
    
    def __init__(self):
        # Load configuration from .env
        self.api_key = os.getenv('OPENALGO_API_KEY')
        self.host = os.getenv('OPENALGO_API_HOST', 'http://127.0.0.1:5050')
        self.symbol = os.getenv('SYMBOL', 'RELIANCE')
        self.exchange = os.getenv('EXCHANGE', 'NSE')
        self.interval = os.getenv('INTERVAL', '1m')
        self.short_ema = int(os.getenv('SHORT_EMA', '9'))
        self.long_ema = int(os.getenv('LONG_EMA', '21'))
        self.quantity = int(os.getenv('QUANTITY', '1'))
        self.refresh_seconds = int(os.getenv('REFRESH_SECONDS', '120'))
        self.product = os.getenv('PRODUCT', 'MIS')
        self.strategy_name = os.getenv('STRATEGY_NAME', 'EMA_Analyzer_Bot')
        
        # Initialize OpenAlgo client
        self.client = OpenAlgoClient(self.api_key, self.host)
        
        # Strategy state
        self.current_position = None  # None, 'BUY', 'SELL'
        self.last_signal = None
        self.last_ltp = 0.0
        
        # Indian timezone
        self.ist = pytz.timezone('Asia/Kolkata')
        
        # Create necessary directories
        os.makedirs('logs', exist_ok=True)
        os.makedirs('reports', exist_ok=True)
        
    def log_startup_info(self):
        """Log startup information and check analyzer status"""
        logging.info("=" * 80)
        logging.info("🚀 EMA Analyzer Mode Bot Starting")
        logging.info("=" * 80)
        logging.info(f"📍 OpenAlgo Host: {self.host}")
        logging.info(f"📈 Symbol: {self.symbol} ({self.exchange})")
        logging.info(f"📊 Strategy: EMA {self.short_ema}/{self.long_ema} Crossover")
        logging.info(f"🔢 Quantity: {self.quantity}")
        logging.info(f"⏱️  Refresh Interval: {self.refresh_seconds} seconds")
        
        # Check analyzer status
        analyzer_enabled = self.client.check_analyzer_status()
        if analyzer_enabled:
            logging.info("✅ Analyzer Mode is ENABLED - orders will be simulated")
            logging.info("✅ Safe for testing - no real money at risk")
        else:
            logging.warning("🔴 Analyzer Mode is DISABLED - orders will be executed with broker!")
            logging.warning("🔴 REAL MONEY AT RISK!")
            logging.warning("🔴 Enable analyzer mode in OpenAlgo for safe testing")
        
        # Test API connection
        logging.info("🔌 Testing API connection...")
        funds = self.client.get_funds()
        if funds and isinstance(funds, dict):
            available = funds.get('availablecash', 0)
            logging.info(f"💰 Available Cash: ₹{available:,.2f}")
        else:
            logging.warning("⚠️ Could not fetch funds - check API configuration")
        
        logging.info("=" * 80)
    
    def calculate_ema(self, prices, period):
        """Calculate Exponential Moving Average using pandas"""
        if len(prices) < period:
            return None
        
        df = pd.DataFrame({'price': prices})
        ema = df['price'].ewm(span=period, adjust=False).mean()
        return ema.iloc[-1]
    
    def detect_crossover(self, short_emas, long_emas):
        """
        Detect EMA crossover signals
        
        Returns:
        - 'BUY': Bullish crossover (short EMA crosses above long EMA)
        - 'SELL': Bearish crossover (short EMA crosses below long EMA)
        - None: No crossover detected
        """
        if len(short_emas) < 2 or len(long_emas) < 2:
            return None
        
        # Current values
        short_current = short_emas[-1]
        long_current = long_emas[-1]
        
        # Previous values
        short_previous = short_emas[-2]
        long_previous = long_emas[-2]
        
        # Bullish crossover: short EMA crosses above long EMA
        if short_previous <= long_previous and short_current > long_current:
            return 'BUY'
        
        # Bearish crossover: short EMA crosses below long EMA
        if short_previous >= long_previous and short_current < long_current:
            return 'SELL'
        
        return None
    
    def is_market_hours(self):
        """Check if current time is within market hours (9:15 AM - 3:30 PM IST)"""
        now = datetime.now(self.ist)
        market_start = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_end = now.replace(hour=15, minute=30, second=0, microsecond=0)
        
        # Check if it's a weekday (Monday=0, Sunday=6)
        if now.weekday() >= 5:  # Saturday or Sunday
            return False
        
        return market_start <= now <= market_end
    
    def refresh_and_evaluate(self):
        """
        Main strategy evaluation function.
        Called periodically to analyze market and generate signals.
        """
        try:
            now = datetime.now(self.ist)
            logging.info("=" * 80)
            logging.info(f"🔄 Evaluating strategy at {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            
            # Check market hours
            if not self.is_market_hours():
                logging.info("⏰ Outside market hours (9:15 AM - 3:30 PM IST, Mon-Fri)")
                return
            
            # Get historical data from OpenAlgo
            historical_data = self.client.get_historical_data(
                self.symbol, 
                self.exchange, 
                self.interval, 
                duration=50  # Get enough data for EMA calculation
            )
            
            if not historical_data or len(historical_data) < self.long_ema + 1:
                logging.warning("⚠️ Insufficient historical data for EMA calculation")
                return
            
            # Extract close prices - handle both dict and list responses
            close_prices = []
            for candle in historical_data:
                try:
                    if isinstance(candle, dict):
                        close_prices.append(float(candle.get('close', 0)))
                    else:
                        # Try to get close attribute or key
                        close_val = getattr(candle, 'close', None)
                        if close_val is not None:
                            close_prices.append(float(close_val))
                except (AttributeError, TypeError, ValueError) as e:
                    logging.debug(f"⚠️ Could not extract close price from candle: {e}")
                    continue
            
            if not close_prices:
                logging.warning("⚠️ Could not extract close prices from historical data")
                return
                
            self.last_ltp = close_prices[-1]
            
            # Calculate EMAs for all data points
            short_emas = []
            long_emas = []
            
            for i in range(self.long_ema, len(close_prices)):
                price_slice = close_prices[:i+1]
                short_ema = self.calculate_ema(price_slice, self.short_ema)
                long_ema = self.calculate_ema(price_slice, self.long_ema)
                
                if short_ema is not None and long_ema is not None:
                    short_emas.append(short_ema)
                    long_emas.append(long_ema)
            
            if len(short_emas) < 2:
                logging.warning("⚠️ Insufficient EMA data for crossover detection")
                return
            
            # Current EMA values
            short_ema_current = short_emas[-1]
            long_ema_current = long_emas[-1]
            
            logging.info(f"📊 Current Price: ₹{self.last_ltp:.2f}")
            logging.info(f"📈 EMA {self.short_ema}: ₹{short_ema_current:.2f}")
            logging.info(f"📉 EMA {self.long_ema}: ₹{long_ema_current:.2f}")
            
            # Check current positions from OpenAlgo
            positions = self.client.get_positions()
            current_qty = 0
            if isinstance(positions, list):
                for pos in positions:
                    if isinstance(pos, dict):
                        if pos.get('symbol') == self.symbol and pos.get('exchange') == self.exchange:
                            current_qty = int(pos.get('netqty', 0))
                            break
            
            if current_qty > 0:
                self.current_position = 'BUY'
                logging.info(f"📊 Current Position: LONG {current_qty} shares")
            elif current_qty < 0:
                self.current_position = 'SELL'
                logging.info(f"📊 Current Position: SHORT {abs(current_qty)} shares")
            else:
                self.current_position = None
                logging.info("📊 Current Position: FLAT (no position)")
            
            # Detect crossover signal
            signal = self.detect_crossover(short_emas, long_emas)
            
            if signal:
                logging.info(f"🚨 {signal} Signal Detected!")
                
                # Execute trade based on signal
                if signal == 'BUY' and self.current_position != 'BUY':
                    # Close any existing short position first
                    if self.current_position == 'SELL':
                        logging.info("🔄 Closing existing SHORT position...")
                        self.client.close_position(self.symbol, self.exchange, self.product)
                    
                    # Place BUY order via OpenAlgo API
                    logging.info(f"📈 Placing BUY order for {self.quantity} shares")
                    response = self.client.place_order(
                        self.symbol, self.exchange, self.quantity, 'BUY', self.product
                    )
                    if response and isinstance(response, dict) and response.get('status') == 'success':
                        self.current_position = 'BUY'
                        self.last_signal = signal
                        logging.info("✅ BUY order placed successfully")
                    else:
                        logging.error("❌ Failed to place BUY order")
                
                elif signal == 'SELL' and self.current_position != 'SELL':
                    # Close any existing long position first
                    if self.current_position == 'BUY':
                        logging.info("🔄 Closing existing LONG position...")
                        self.client.close_position(self.symbol, self.exchange, self.product)
                    
                    # Place SELL order via OpenAlgo API
                    logging.info(f"📉 Placing SELL order for {self.quantity} shares")
                    response = self.client.place_order(
                        self.symbol, self.exchange, self.quantity, 'SELL', self.product
                    )
                    if response and isinstance(response, dict) and response.get('status') == 'success':
                        self.current_position = 'SELL'
                        self.last_signal = signal
                        logging.info("✅ SELL order placed successfully")
                    else:
                        logging.error("❌ Failed to place SELL order")
            else:
                logging.info("➡️ No crossover signal - holding current position")
            
        except Exception as e:
            logging.error(f"❌ Error in strategy evaluation: {e}", exc_info=True)
    
    def auto_square_off(self):
        """
        Automatically square off all positions at end of day (3:20 PM IST).
        Uses OpenAlgo's closeposition API.
        """
        try:
            logging.info("=" * 80)
            logging.info("🔄 Auto square-off: Closing all positions")
            if self.current_position:
                response = self.client.close_position(self.symbol, self.exchange, self.product)
                if response and isinstance(response, dict) and response.get('status') == 'success':
                    logging.info("✅ All positions closed successfully")
                    self.current_position = None
                else:
                    logging.error("❌ Failed to close positions")
            else:
                logging.info("ℹ️ No open positions to close")
        except Exception as e:
            logging.error(f"❌ Error in auto square-off: {e}", exc_info=True)
    
    def generate_daily_report(self):
        """Generate daily trading report with P&L summary"""
        try:
            now = datetime.now(self.ist)
            report_file = f"reports/daily_report_{now.strftime('%Y%m%d')}.txt"
            
            # Get final positions and PnL from OpenAlgo
            positions = self.client.get_positions()
            funds = self.client.get_funds()
            
            with open(report_file, 'w') as f:
                f.write(f"EMA Analyzer Mode Bot - Daily Report\n")
                f.write(f"Date: {now.strftime('%Y-%m-%d')}\n")
                f.write(f"Strategy: EMA {self.short_ema}/{self.long_ema} Crossover\n")
                f.write(f"Symbol: {self.symbol} ({self.exchange})\n")
                f.write("=" * 50 + "\n\n")
                
                if funds and isinstance(funds, dict):
                    total_pnl = funds.get('totalpnl', 0)
                    f.write(f"Total P&L: ₹{total_pnl:.2f}\n")
                    f.write(f"Available Cash: ₹{funds.get('availablecash', 0):.2f}\n\n")
                
                f.write("Final Positions:\n")
                if positions and isinstance(positions, list):
                    for pos in positions:
                        if isinstance(pos, dict) and pos.get('symbol') == self.symbol:
                            f.write(f"  {pos.get('symbol')}: {pos.get('netqty', 0)} shares\n")
                            f.write(f"  P&L: ₹{pos.get('pnl', 0):.2f}\n")
                else:
                    f.write("  No open positions\n")
                
                f.write(f"\nLast Signal: {self.last_signal or 'None'}\n")
                f.write(f"Last Price: ₹{self.last_ltp:.2f}\n")
                f.write(f"Report Generated: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}\n")
            
            logging.info(f"📊 Daily report saved: {report_file}")
        except Exception as e:
            logging.error(f"❌ Error generating daily report: {e}", exc_info=True)
    
    def run(self):
        """
        Start the bot with scheduled jobs.
        Uses APScheduler for periodic strategy evaluation and end-of-day tasks.
        """
        self.log_startup_info()
        
        # Create scheduler
        scheduler = BlockingScheduler(timezone=self.ist)
        
        # Schedule periodic strategy evaluation
        scheduler.add_job(
            self.refresh_and_evaluate,
            trigger=IntervalTrigger(seconds=self.refresh_seconds),
            id='refresh_evaluate',
            name='Refresh and Evaluate Strategy',
            replace_existing=True
        )
        
        # Schedule auto square-off at 3:20 PM IST
        scheduler.add_job(
            self.auto_square_off,
            trigger=CronTrigger(hour=15, minute=20, timezone=self.ist),
            id='auto_square_off',
            name='Auto Square-off Positions',
            replace_existing=True
        )
        
        # Schedule daily report generation at 3:25 PM IST
        scheduler.add_job(
            self.generate_daily_report,
            trigger=CronTrigger(hour=15, minute=25, timezone=self.ist),
            id='daily_report',
            name='Generate Daily Report',
            replace_existing=True
        )
        
        # Handle graceful shutdown
        def signal_handler(sig, frame):
            logging.info("\n🛑 Shutdown signal received. Stopping bot...")
            scheduler.shutdown()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        logging.info("🎯 Bot is running. Press Ctrl+C to stop.")
        logging.info("=" * 80)
        
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logging.info("🛑 Bot stopped by user")


if __name__ == '__main__':
    bot = EMAAnalyzerBot()
    bot.run()
