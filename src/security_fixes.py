"""
Security Fixes for EMA Crossover Bot

This module contains security enhancements and fixes for identified vulnerabilities.
Import and integrate these functions into your main bot file.

Usage:
    from security_fixes import (
        validate_config,
        sanitize_csv_value,
        safe_filename,
        validate_api_host,
        audit_log,
        ThreadSafeCounter,
        CircuitBreaker
    )
"""

import os
import re
import threading
import time
import logging
from datetime import datetime
from typing import Any, Dict, List, Callable
from functools import wraps
import pandas as pd
import pytz

logger = logging.getLogger(__name__)


# ==========================================
# 1. Configuration Validation
# ==========================================

def validate_config(config: Dict[str, Any]) -> None:
    """
    Validate all configuration parameters.
    
    Args:
        config: Dictionary with configuration keys
        
    Raises:
        ValueError: If any configuration is invalid
    """
    errors = []
    
    # Validate API credentials
    if not config.get('API_KEY') or config['API_KEY'] == 'your-openalgo-apikey':
        errors.append("OPENALGO_API_KEY must be set in .env file")
    
    if len(config.get('API_KEY', '')) < 32:
        errors.append("OPENALGO_API_KEY appears to be invalid (too short)")
    
    # Validate EMA periods
    short_ema = config.get('SHORT_EMA', 0)
    long_ema = config.get('LONG_EMA', 0)
    
    if short_ema < 1 or short_ema > 200:
        errors.append(f"SHORT_EMA must be between 1-200, got {short_ema}")
    
    if long_ema < 1 or long_ema > 500:
        errors.append(f"LONG_EMA must be between 1-500, got {long_ema}")
    
    if short_ema >= long_ema:
        errors.append(f"SHORT_EMA ({short_ema}) must be < LONG_EMA ({long_ema})")
    
    # Validate trading parameters
    quantity = config.get('QUANTITY', 0)
    if quantity < 1 or quantity > 10000:
        errors.append(f"QUANTITY must be between 1-10000, got {quantity}")
    
    # Validate paper trading capital
    capital = config.get('PAPER_TRADING_CAPITAL', 0)
    if capital < 1000 or capital > 1000000000:
        errors.append(f"PAPER_TRADING_CAPITAL out of range: {capital}")
    
    # Validate refresh interval
    refresh = config.get('REFRESH_SECONDS', 0)
    if refresh < 30 or refresh > 3600:
        errors.append(f"REFRESH_SECONDS must be between 30-3600, got {refresh}")
    
    # Validate rate limits
    rate_limit = config.get('MAX_REQUESTS_PER_SECOND', 0)
    if rate_limit < 1 or rate_limit > 10:
        errors.append(f"MAX_REQUESTS_PER_SECOND must be between 1-10, got {rate_limit}")
    
    # Validate trading mode
    mode = config.get('TRADING_MODE', '').lower()
    if mode not in ['paper', 'live']:
        errors.append(f"TRADING_MODE must be 'paper' or 'live', got '{mode}'")
    
    # Validate symbol and exchange
    symbol = config.get('SYMBOL', '')
    if not re.match(r'^[A-Z0-9]+$', symbol):
        errors.append(f"SYMBOL must contain only uppercase letters and numbers, got '{symbol}'")
    
    exchange = config.get('EXCHANGE', '')
    if exchange not in ['NSE', 'BSE', 'NFO', 'MCX']:
        errors.append(f"EXCHANGE must be one of NSE/BSE/NFO/MCX, got '{exchange}'")
    
    if errors:
        for err in errors:
            logger.error(f"❌ Config Error: {err}")
        raise ValueError(f"Invalid configuration: {len(errors)} error(s) detected")
    
    logger.info("✅ Configuration validation passed")


# ==========================================
# 2. CSV Injection Prevention
# ==========================================

def sanitize_csv_value(value: Any) -> Any:
    """
    Prevent CSV injection attacks by sanitizing cell values.
    
    CSV injection occurs when values starting with =, +, -, @, tab, or carriage return
    are interpreted as formulas by spreadsheet applications.
    
    Args:
        value: Cell value to sanitize
        
    Returns:
        Sanitized value safe for CSV export
    """
    if not isinstance(value, str):
        return value
    
    if not value:
        return value
    
    # Characters that can trigger formula execution
    dangerous_chars = ['=', '+', '-', '@', '\t', '\r', '\n']
    
    # Check if value starts with dangerous character
    if value[0] in dangerous_chars:
        # Prefix with single quote to force text interpretation
        return "'" + value
    
    # Also check for pipe character (command execution)
    if '|' in value:
        return value.replace('|', '_')
    
    return value


def sanitize_dataframe_for_csv(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sanitize all string columns in DataFrame before CSV export.
    
    Args:
        df: DataFrame to sanitize
        
    Returns:
        Sanitized DataFrame
    """
    df_copy = df.copy()
    
    for col in df_copy.columns:
        if df_copy[col].dtype == 'object':  # String columns
            df_copy[col] = df_copy[col].apply(sanitize_csv_value)
    
    return df_copy


# ==========================================
# 3. Safe File Operations
# ==========================================

def safe_filename(base_name: str, extension: str = "csv", 
                  directory: str = ".") -> str:
    """
    Generate safe filename with validation to prevent path traversal.
    
    Args:
        base_name: Base name for the file
        extension: File extension (without dot)
        directory: Directory to save file (default: current)
        
    Returns:
        Safe absolute file path
        
    Raises:
        ValueError: If path traversal is detected
    """
    # Use secure timestamp
    timestamp = datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%Y%m%d_%H%M%S')
    
    # Sanitize base name - only allow alphanumeric, underscore, hyphen
    safe_base = re.sub(r'[^a-zA-Z0-9_-]', '', base_name)
    
    if not safe_base:
        safe_base = "file"
    
    # Construct filename
    filename = f"{safe_base}_{timestamp}.{extension}"
    
    # Resolve full path
    full_path = os.path.abspath(os.path.join(directory, filename))
    expected_dir = os.path.abspath(directory)
    
    # Ensure path is within expected directory (prevent path traversal)
    if not full_path.startswith(expected_dir):
        raise ValueError(f"Path traversal detected: {full_path} not in {expected_dir}")
    
    return full_path


# ==========================================
# 4. API Host Validation
# ==========================================

def validate_api_host(host: str) -> str:
    """
    Ensure API host uses secure connection if not localhost.
    
    Args:
        host: API host URL
        
    Returns:
        Validated host URL
        
    Raises:
        ValueError: If HTTP is used for non-localhost
    """
    from urllib.parse import urlparse
    
    parsed = urlparse(host)
    
    # Allow HTTP only for localhost
    if parsed.scheme == 'http':
        if parsed.hostname not in ['localhost', '127.0.0.1', '::1']:
            raise ValueError(
                f"HTTP not allowed for remote hosts. Use HTTPS: {host}\n"
                f"Security risk: API keys and trade data sent in plain text"
            )
    
    # Ensure scheme is present
    if not parsed.scheme:
        raise ValueError(f"Invalid host URL (missing scheme): {host}")
    
    logger.info(f"✅ API host validated: {host}")
    return host


# ==========================================
# 5. Audit Logging
# ==========================================

def audit_log(event_type: str, details: Dict[str, Any], 
              trading_mode: str = "paper") -> None:
    """
    Log security-relevant events for audit trail.
    
    Args:
        event_type: Type of event (e.g., "ORDER_PLACED", "API_LIMIT_REACHED")
        details: Event details dictionary
        trading_mode: Current trading mode
    """
    import json
    
    audit_entry = {
        'timestamp': datetime.now(pytz.timezone('Asia/Kolkata')).isoformat(),
        'event_type': event_type,
        'details': details,
        'trading_mode': trading_mode
    }
    
    # Log to console with WARNING level for visibility
    logger.warning(f"🔍 AUDIT: {event_type} | {json.dumps(details)}")
    
    # Also write to separate audit file (append mode)
    audit_file = f"audit_log_{datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%Y%m')}.csv"
    
    try:
        # Check if file exists to determine if header is needed
        file_exists = os.path.exists(audit_file)
        
        df = pd.DataFrame([audit_entry])
        df.to_csv(audit_file, mode='a', header=not file_exists, index=False)
    except Exception as e:
        logger.error(f"Failed to write audit log: {e}")


# ==========================================
# 6. Thread-Safe Counter
# ==========================================

class ThreadSafeCounter:
    """
    Thread-safe counter for tracking API requests and orders.
    
    Usage:
        counter = ThreadSafeCounter()
        counter.increment()
        count = counter.value
        counter.reset()
    """
    
    def __init__(self, initial_value: int = 0):
        self._value = initial_value
        self._lock = threading.Lock()
    
    def increment(self, amount: int = 1) -> int:
        """Increment counter and return new value."""
        with self._lock:
            self._value += amount
            return self._value
    
    def decrement(self, amount: int = 1) -> int:
        """Decrement counter and return new value."""
        with self._lock:
            self._value = max(0, self._value - amount)
            return self._value
    
    @property
    def value(self) -> int:
        """Get current value."""
        with self._lock:
            return self._value
    
    def reset(self, new_value: int = 0) -> None:
        """Reset counter to specified value."""
        with self._lock:
            self._value = new_value
    
    def __repr__(self) -> str:
        return f"ThreadSafeCounter({self.value})"


# ==========================================
# 7. Thread-Safe List (for timestamps)
# ==========================================

class ThreadSafeList:
    """
    Thread-safe list for tracking request timestamps.
    
    Usage:
        timestamps = ThreadSafeList()
        timestamps.append(time.time())
        timestamps.filter(lambda t: time.time() - t < 1.0)
    """
    
    def __init__(self, initial_list: List[Any] = None):
        self._list = initial_list if initial_list is not None else []
        self._lock = threading.Lock()
    
    def append(self, item: Any) -> None:
        """Append item to list."""
        with self._lock:
            self._list.append(item)
    
    def filter(self, predicate: Callable[[Any], bool]) -> None:
        """Filter list by predicate, modifying in place."""
        with self._lock:
            self._list = [item for item in self._list if predicate(item)]
    
    def __len__(self) -> int:
        with self._lock:
            return len(self._list)
    
    def copy(self) -> List[Any]:
        """Return a copy of the list."""
        with self._lock:
            return self._list.copy()
    
    def clear(self) -> None:
        """Clear the list."""
        with self._lock:
            self._list.clear()


# ==========================================
# 8. Circuit Breaker Pattern
# ==========================================

class CircuitBreaker:
    """
    Circuit breaker to prevent cascading failures.
    
    States:
    - CLOSED: Normal operation
    - OPEN: Too many failures, reject all calls
    - HALF_OPEN: Testing if service recovered
    
    Usage:
        breaker = CircuitBreaker(failure_threshold=5, timeout=60)
        
        try:
            result = breaker.call(risky_function, arg1, arg2)
        except Exception as e:
            logger.error(f"Circuit breaker prevented call: {e}")
    """
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"
        self._lock = threading.Lock()
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Call function through circuit breaker.
        
        Args:
            func: Function to call
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
            
        Raises:
            Exception: If circuit is open or function fails
        """
        with self._lock:
            # Check if circuit is open
            if self.state == "OPEN":
                # Check if timeout has elapsed
                if self.last_failure_time and time.time() - self.last_failure_time > self.timeout:
                    self.state = "HALF_OPEN"
                    logger.info("Circuit breaker entering HALF_OPEN state")
                else:
                    time_remaining = self.timeout - (time.time() - self.last_failure_time) if self.last_failure_time else self.timeout
                    raise Exception(
                        f"Circuit breaker is OPEN. "
                        f"Retry in {time_remaining:.0f}s"
                    )
        
        try:
            result = func(*args, **kwargs)
            
            # Success - reset if in half-open state
            with self._lock:
                if self.state == "HALF_OPEN":
                    self.state = "CLOSED"
                    self.failure_count = 0
                    logger.info("Circuit breaker CLOSED - service recovered")
            
            return result
            
        except Exception as e:
            with self._lock:
                self.failure_count += 1
                self.last_failure_time = time.time()
                
                # Trip circuit if threshold reached
                if self.failure_count >= self.failure_threshold:
                    self.state = "OPEN"
                    logger.critical(
                        f"🚨 Circuit breaker OPENED after {self.failure_count} failures. "
                        f"Will retry in {self.timeout}s"
                    )
            
            raise


# ==========================================
# 9. Exponential Backoff Decorator
# ==========================================

def exponential_backoff(max_retries: int = 5, base_delay: float = 1.0):
    """
    Decorator to retry function with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds (doubles each retry)
    
    Usage:
        @exponential_backoff(max_retries=5, base_delay=2)
        def connect_websocket():
            client.connect()
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        logger.error(f"Failed after {max_retries} attempts: {e}")
                        raise
                    
                    delay = base_delay * (2 ** attempt)
                    logger.warning(
                        f"Attempt {attempt + 1}/{max_retries} failed: {e}. "
                        f"Retrying in {delay}s..."
                    )
                    time.sleep(delay)
            
        return wrapper
    return decorator


# ==========================================
# 10. Risk Management / Circuit Breaker
# ==========================================

class RiskManager:
    """
    Risk management to prevent excessive losses.
    
    Usage:
        risk_mgr = RiskManager(
            max_daily_loss=50000,
            max_position_size=100000,
            initial_capital=1000000
        )
        
        # Before each trade
        risk_mgr.check_limits(
            current_capital=950000,
            position_value=50000,
            current_ltp=1500
        )
    """
    
    def __init__(self, max_daily_loss: float, max_position_size: float, 
                 initial_capital: float):
        self.max_daily_loss = max_daily_loss
        self.max_position_size = max_position_size
        self.initial_capital = initial_capital
        self._lock = threading.Lock()
        self.halted = False
    
    def check_limits(self, current_capital: float, position_value: float, 
                    current_ltp: float) -> None:
        """
        Check if trading is within risk limits.
        
        Args:
            current_capital: Current available capital
            position_value: Value of current position
            current_ltp: Current market price
            
        Raises:
            Exception: If risk limits exceeded
        """
        with self._lock:
            if self.halted:
                raise Exception("Trading halted due to risk limit breach")
            
            # Check daily loss limit
            daily_loss = self.initial_capital - current_capital
            if daily_loss > self.max_daily_loss:
                self.halted = True
                audit_log("RISK_LIMIT_BREACH", {
                    "type": "daily_loss",
                    "loss": daily_loss,
                    "limit": self.max_daily_loss
                })
                raise Exception(
                    f"🚨 DAILY LOSS LIMIT EXCEEDED: ₹{daily_loss:.2f} > ₹{self.max_daily_loss:.2f}\n"
                    f"Trading halted for today"
                )
            
            # Check position size limit
            if position_value > self.max_position_size:
                self.halted = True
                audit_log("RISK_LIMIT_BREACH", {
                    "type": "position_size",
                    "value": position_value,
                    "limit": self.max_position_size
                })
                raise Exception(
                    f"🚨 POSITION SIZE LIMIT EXCEEDED: ₹{position_value:.2f} > ₹{self.max_position_size:.2f}\n"
                    f"Trading halted"
                )
    
    def reset(self) -> None:
        """Reset risk manager (e.g., at start of new day)."""
        with self._lock:
            self.halted = False
            logger.info("Risk manager reset")


# ==========================================
# Example Integration
# ==========================================

if __name__ == "__main__":
    # Example: Validate configuration
    config = {
        'API_KEY': 'valid-api-key-at-least-32-chars-long',
        'SHORT_EMA': 9,
        'LONG_EMA': 21,
        'QUANTITY': 10,
        'PAPER_TRADING_CAPITAL': 100000,
        'REFRESH_SECONDS': 180,
        'MAX_REQUESTS_PER_SECOND': 3,
        'TRADING_MODE': 'paper',
        'SYMBOL': 'RELIANCE',
        'EXCHANGE': 'NSE'
    }
    
    try:
        validate_config(config)
        print("✅ Configuration valid")
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
    
    # Example: CSV sanitization
    dangerous_values = ['=cmd|"/c calc"', '+2+2', 'normal_value']
    print("\nCSV Sanitization:")
    for val in dangerous_values:
        sanitized = sanitize_csv_value(val)
        print(f"  {val:20s} -> {sanitized}")
    
    # Example: Thread-safe counter
    print("\nThread-safe counter:")
    counter = ThreadSafeCounter()
    counter.increment(5)
    print(f"  Counter value: {counter.value}")
    
    # Example: Circuit breaker
    print("\nCircuit breaker:")
    breaker = CircuitBreaker(failure_threshold=3, timeout=5)
    
    def failing_function():
        raise Exception("Simulated failure")
    
    for i in range(5):
        try:
            breaker.call(failing_function)
        except Exception as e:
            print(f"  Attempt {i+1}: {e}")
