#!/usr/bin/env python3
"""
EMA Crossover Bot with OpenAlgo Analyzer Mode - Flask API
"""

import os
import logging
import pandas as pd
import openalgo
from datetime import datetime
from dotenv import load_dotenv, set_key
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
import pytz
import signal
import sys
from flask import Flask, jsonify, request
from flask_cors import CORS
from threading import Lock

# Load environment variables
dotenv_path = '.env'
load_dotenv(dotenv_path=dotenv_path)

# Configure logging
os.makedirs('backend/logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backend/logs/ema_analyzer_mode.log'),
        logging.StreamHandler()
    ]
)

# --- Bot Logic (from original script) ---

class OpenAlgoClient:
    """
    Wrapper for OpenAlgo SDK with proper error handling.
    """

    def __init__(self, api_key, host):
        self.api_key = api_key
        self.host = host
        self.account_api = openalgo.AccountAPI(api_key=api_key, host=host)
        self.order_api = openalgo.OrderAPI(api_key=api_key, host=host)
        self.data_api = openalgo.DataAPI(api_key=api_key, host=host)

    def check_analyzer_status(self):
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
        try:
            response = self.account_api.funds()
            if isinstance(response, dict) and response.get('status') == 'success':
                return response.get('data', {})
            return None
        except Exception as e:
            logging.error(f"Failed to get funds: {e}")
            return None

    def get_positions(self):
        try:
            response = self.account_api.positionbook()
            if isinstance(response, dict) and response.get('status') == 'success':
                return response.get('data', [])
            return []
        except Exception as e:
            logging.error(f"Failed to get positions: {e}")
            return []

    def place_order(self, symbol, exchange, quantity, action, product="MIS"):
        try:
            response = self.order_api.placesmartorder(
                symbol=symbol, action=action, exchange=exchange, pricetype="MARKET",
                product=product, quantity=int(quantity), position_size=int(quantity)
            )
            logging.info(f"📊 Order Response: {response}")
            return response
        except Exception as e:
            logging.error(f"Failed to place order: {e}")
            return None

    def close_position(self, symbol, exchange, product="MIS"):
        try:
            response = self.order_api.closeposition(strategy=f"{symbol}_{exchange}")
            logging.info(f"🔄 Close Position Response: {response}")
            return response
        except Exception as e:
            logging.error(f"Failed to close position: {e}")
            return None

    def get_historical_data(self, symbol, exchange, interval="1m", duration=50):
        try:
            from datetime import datetime, timedelta
            ist = pytz.timezone('Asia/Kolkata')
            end_dt = datetime.now(ist)
            start_dt = end_dt - timedelta(days=duration)
            start_date = start_dt.strftime("%Y-%m-%d")
            end_date = end_dt.strftime("%Y-%m-%d")

            response = self.data_api.history(
                symbol=symbol, exchange=exchange, interval=interval,
                start_date=start_date, end_date=end_date
            )

            if isinstance(response, pd.DataFrame):
                return response.to_dict('records') if not response.empty else []
            elif isinstance(response, dict) and response.get('status') == 'success':
                return response.get('data', [])
            return []
        except Exception as e:
            logging.error(f"Failed to get historical data: {e}")
            return []


class EMAAnalyzerBot:
    """
    EMA Crossover Strategy Bot using OpenAlgo Analyzer Mode.
    Modified to be controlled by a Flask API.
    """

    def __init__(self, config=None):
        if config:
            self.load_config_from_dict(config)
        else:
            self.load_config()
        self.client = OpenAlgoClient(self.api_key, self.host)
        self.current_position = None
        self.last_signal = None
        self.last_ltp = 0.0
        self.ist = pytz.timezone('Asia/Kolkata')
        self.scheduler = BackgroundScheduler(timezone=self.ist)
        self.lock = Lock()
        os.makedirs('reports', exist_ok=True)

    def load_config(self):
        dotenv_path = '.env'
        load_dotenv(dotenv_path=dotenv_path, override=True)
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

    def load_config_from_dict(self, config):
        self.api_key = config.get('OPENALGO_API_KEY')
        self.host = config.get('OPENALGO_API_HOST', 'http://127.0.0.1:5050')
        self.symbol = config.get('SYMBOL', 'RELIANCE')
        self.exchange = config.get('EXCHANGE', 'NSE')
        self.interval = config.get('INTERVAL', '1m')
        self.short_ema = int(config.get('SHORT_EMA', '9'))
        self.long_ema = int(config.get('LONG_EMA', '21'))
        self.quantity = int(config.get('QUANTITY', '1'))
        self.refresh_seconds = int(config.get('REFRESH_SECONDS', '120'))
        self.product = config.get('PRODUCT', 'MIS')

    def log_startup_info(self):
        logging.info("=" * 80)
        logging.info("🚀 EMA Analyzer Mode Bot Starting")
        # ... (rest of the logging is omitted for brevity but happens in background)

    def calculate_ema(self, prices, period):
        if len(prices) < period: return None
        df = pd.DataFrame({'price': prices})
        return df['price'].ewm(span=period, adjust=False).mean().iloc[-1]

    def detect_crossover(self, short_emas, long_emas):
        if len(short_emas) < 2 or len(long_emas) < 2: return None
        if short_emas[-2] <= long_emas[-2] and short_emas[-1] > long_emas[-1]: return 'BUY'
        if short_emas[-2] >= long_emas[-2] and short_emas[-1] < long_emas[-1]: return 'SELL'
        return None

    def is_market_hours(self):
        now = datetime.now(self.ist)
        market_start = now.replace(hour=9, minute=15, second=0)
        market_end = now.replace(hour=15, minute=30, second=0)
        return market_start <= now <= market_end and now.weekday() < 5

    def refresh_and_evaluate(self):
        with self.lock:
            try:
                now = datetime.now(self.ist)
                logging.info("=" * 80)
                logging.info(f"🔄 Evaluating strategy at {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")

                if not self.is_market_hours():
                    logging.info("⏰ Outside market hours (9:15 AM - 3:30 PM IST, Mon-Fri)")
                    return

                historical_data = self.client.get_historical_data(
                    self.symbol,
                    self.exchange,
                    self.interval,
                    duration=50
                )

                if not historical_data or len(historical_data) < self.long_ema + 1:
                    logging.warning("⚠️ Insufficient historical data for EMA calculation")
                    return

                close_prices = []
                for candle in historical_data:
                    try:
                        if isinstance(candle, dict):
                            close_prices.append(float(candle.get('close', 0)))
                        else:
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

                short_ema_current = short_emas[-1]
                long_ema_current = long_emas[-1]

                logging.info(f"📊 Current Price: ₹{self.last_ltp:.2f}")
                logging.info(f"📈 EMA {self.short_ema}: ₹{short_ema_current:.2f}")
                logging.info(f"📉 EMA {self.long_ema}: ₹{long_ema_current:.2f}")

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

                signal = self.detect_crossover(short_emas, long_emas)

                if signal:
                    logging.info(f"🚨 {signal} Signal Detected!")

                    if signal == 'BUY' and self.current_position != 'BUY':
                        if self.current_position == 'SELL':
                            logging.info("🔄 Closing existing SHORT position...")
                            self.client.close_position(self.symbol, self.exchange, self.product)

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
                        if self.current_position == 'BUY':
                            logging.info("🔄 Closing existing LONG position...")
                            self.client.close_position(self.symbol, self.exchange, self.product)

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
        with self.lock:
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
        with self.lock:
            try:
                now = datetime.now(self.ist)
                report_file = f"reports/daily_report_{now.strftime('%Y%m%d')}.txt"

                positions = self.client.get_positions()
                funds = self.client.get_funds()

                with open(report_.file, 'w') as f:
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

    def start(self):
        if self.scheduler.running:
            logging.warning("Scheduler is already running.")
            return

        self.log_startup_info()

        self.scheduler.add_job(self.refresh_and_evaluate, 'interval', seconds=self.refresh_seconds, id='refresh_evaluate')
        self.scheduler.add_job(self.auto_square_off, 'cron', hour=15, minute=20, id='auto_square_off')
        self.scheduler.add_job(self.generate_daily_report, 'cron', hour=15, minute=25, id='daily_report')

        self.scheduler.start()
        logging.info("🎯 Bot scheduler started.")

    def stop(self):
        if self.scheduler.running:
            self.scheduler.shutdown()
            logging.info("🛑 Bot scheduler stopped.")

# --- Flask API ---

app = Flask(__name__)
CORS(app)
bot = EMAAnalyzerBot()

@app.route('/start', methods=['POST'])
def start_bot():
    if bot.scheduler.running:
        return jsonify({"status": "error", "message": "Bot is already running."}), 400
    bot.start()
    return jsonify({"status": "success", "message": "Bot started."})

@app.route('/stop', methods=['POST'])
def stop_bot():
    global bot
    if not bot.scheduler.running:
        return jsonify({"status": "error", "message": "Bot is not running."}), 400
    bot.stop()
    # Re-initialize the bot to get a fresh scheduler instance
    bot = EMAAnalyzerBot()
    return jsonify({"status": "success", "message": "Bot stopped."})

@app.route('/status', methods=['GET'])
def get_status():
    return jsonify({
        "running": bot.scheduler.running,
        "current_position": bot.current_position,
        "last_signal": bot.last_signal,
        "last_ltp": bot.last_ltp,
        "server_time": datetime.now(bot.ist).strftime('%Y-%m-%d %H:%M:%S %Z')
    })

@app.route('/config', methods=['GET'])
def get_config():
    bot.load_config() # Ensure we have the latest from .env
    return jsonify({
        "symbol": bot.symbol,
        "exchange": bot.exchange,
        "interval": bot.interval,
        "short_ema": bot.short_ema,
        "long_ema": bot.long_ema,
        "quantity": bot.quantity,
        "refresh_seconds": bot.refresh_seconds
    })

@app.route('/config', methods=['POST'])
def update_config():
    if bot.scheduler.running:
        return jsonify({"status": "error", "message": "Cannot update config while bot is running."}), 400

    data = request.json
    dotenv_path = '.env'

    for key, value in data.items():
        if value is not None:
            # Update .env file
            set_key(dotenv_path, key.upper(), str(value))

    # Reload config into the bot instance
    bot.load_config()

    return jsonify({"status": "success", "message": "Configuration updated."})

@app.route('/report', methods=['GET'])
def get_report():
    try:
        today_str = datetime.now(bot.ist).strftime('%Y%m%d')
        report_file = f"reports/daily_report_{today_str}.txt"

        if not os.path.exists(report_file):
            # Find the latest report if today's doesn't exist
            reports = sorted([f for f in os.listdir('reports') if f.startswith('daily_report_')], reverse=True)
            if not reports:
                return jsonify({"status": "error", "message": "No reports found."}), 404
            report_file = f"reports/{reports[0]}"

        with open(report_file, 'r') as f:
            content = f.read()

        return jsonify({"status": "success", "report": content})

    except Exception as e:
        logging.error(f"Error reading report: {e}")
        return jsonify({"status": "error", "message": "Could not read report."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001, use_reloader=False)
