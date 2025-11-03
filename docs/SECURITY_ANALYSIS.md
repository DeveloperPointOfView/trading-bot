# Security Analysis Report
## EMA Crossover Real-time Trading Bot

**Date**: November 3, 2025  
**Severity Levels**: 🔴 CRITICAL | 🟠 HIGH | 🟡 MEDIUM | 🔵 LOW

---

## 🔴 CRITICAL SECURITY ISSUES

### 1. API Key Exposure in Version Control
**Location**: `.env` file  
**Issue**: API key is committed to the repository
```
OPENALGO_API_KEY=d8f1f4fdc63658804ea34ec5a30161327970bd24d76d6e48c4a4ebc8fba5eaf0
```

**Risk**: 
- API key can be used by unauthorized users
- Potential financial loss if used for live trading
- Compromise of OpenAlgo account

**Recommendation**:
- **IMMEDIATELY** rotate the API key in OpenAlgo dashboard
- Add `.env` to `.gitignore`
- Use `.env.example` with placeholder values for documentation
- Consider using environment variables or secret management tools (e.g., AWS Secrets Manager, HashiCorp Vault)

**Fix**:
```bash
# Add to .gitignore
echo ".env" >> .gitignore

# Create example file
cat > .env.example << 'EOF'
OPENALGO_API_KEY=your-api-key-here
OPENALGO_API_HOST=http://127.0.0.1:5050
# ... rest of config
EOF

# Remove .env from git history
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all
```

---

## 🟠 HIGH SECURITY ISSUES

### 2. Insufficient Input Validation
**Location**: Multiple functions  
**Issue**: Environment variables are not validated for type, range, or sanity

**Examples**:
```python
SHORT_EMA = int(os.getenv("SHORT_EMA", "9"))  # No validation if < 1 or > reasonable limit
QUANTITY = int(os.getenv("QUANTITY", "1"))     # Could be negative or zero
PAPER_TRADING_CAPITAL = float(os.getenv("PAPER_TRADING_CAPITAL", "100000"))  # No bounds
```

**Risk**:
- Invalid EMA periods could crash the bot
- Negative quantities could cause unexpected behavior
- Excessive capital values in paper trading could mask real risks

**Recommendation**:
```python
def validate_config():
    """Validate all configuration parameters."""
    errors = []
    
    if SHORT_EMA < 1 or SHORT_EMA > 200:
        errors.append(f"SHORT_EMA must be between 1-200, got {SHORT_EMA}")
    
    if LONG_EMA < 1 or LONG_EMA > 500:
        errors.append(f"LONG_EMA must be between 1-500, got {LONG_EMA}")
    
    if SHORT_EMA >= LONG_EMA:
        errors.append(f"SHORT_EMA ({SHORT_EMA}) must be < LONG_EMA ({LONG_EMA})")
    
    if QUANTITY < 1 or QUANTITY > 10000:
        errors.append(f"QUANTITY must be between 1-10000, got {QUANTITY}")
    
    if PAPER_TRADING_CAPITAL < 1000 or PAPER_TRADING_CAPITAL > 1000000000:
        errors.append(f"PAPER_TRADING_CAPITAL out of range: {PAPER_TRADING_CAPITAL}")
    
    if REFRESH_SECONDS < 30 or REFRESH_SECONDS > 3600:
        errors.append(f"REFRESH_SECONDS must be between 30-3600, got {REFRESH_SECONDS}")
    
    if errors:
        for err in errors:
            logger.error(f"Config Error: {err}")
        raise ValueError("Invalid configuration detected")
    
    logger.info("✅ Configuration validation passed")

# Call at startup
validate_config()
```

### 3. Race Conditions with Global State
**Location**: Throughout codebase  
**Issue**: Multiple global variables modified without thread locks

**Examples**:
```python
# Global mutable state accessed by multiple threads
api_request_count = 0
order_count = 0
request_timestamps = []
paper_position = 0
paper_capital = PAPER_TRADING_CAPITAL
```

**Risk**:
- WebSocket callback, scheduler jobs, and main thread can modify globals simultaneously
- Race conditions could lead to incorrect order counts, API limits, or P&L
- Data corruption in trade logs

**Recommendation**:
```python
import threading

# Add thread locks
api_lock = threading.Lock()
order_lock = threading.Lock()
position_lock = threading.Lock()

def enforce_rate_limit():
    with api_lock:
        # ... existing code ...
        request_timestamps.append(current_time)

def place_market_order(action: str, qty: int = QUANTITY):
    with position_lock:
        global paper_position, paper_capital, paper_entry_price
        # ... existing code ...

def log_api_request(endpoint: str):
    with api_lock:
        global api_request_count, api_request_log
        # ... existing code ...
```

### 4. Unhandled Exception in Critical Paths
**Location**: `ltp_callback`, `refresh_and_evaluate`  
**Issue**: Broad exception handling could hide critical errors

**Example**:
```python
def ltp_callback(data):
    try:
        # ... processing ...
    except Exception:
        logger.exception("Error in ltp_callback")
        # Continues silently - no circuit breaker
```

**Risk**:
- Silent failures could lead to stale data
- Bot continues running with incorrect state
- No alerting mechanism for critical failures

**Recommendation**:
```python
# Add circuit breaker pattern
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                logger.critical(f"Circuit breaker opened after {self.failure_count} failures")
            
            raise

ltp_circuit_breaker = CircuitBreaker(failure_threshold=5, timeout=60)

def ltp_callback(data):
    try:
        ltp_circuit_breaker.call(_process_ltp, data)
    except Exception:
        logger.exception("Error in ltp_callback")
```

---

## 🟡 MEDIUM SECURITY ISSUES

### 5. CSV Injection Vulnerability
**Location**: `generate_daily_report()`  
**Issue**: Trade log data written to CSV without sanitization

**Risk**:
- If symbol names or order IDs contain formulas (e.g., `=cmd|'/c calc'`), they could execute when opened in Excel
- Potential for arbitrary code execution on user's machine

**Recommendation**:
```python
def sanitize_csv_value(value):
    """Prevent CSV injection attacks."""
    if isinstance(value, str):
        # Remove leading special characters that could trigger formula execution
        dangerous_chars = ['=', '+', '-', '@', '\t', '\r']
        if value and value[0] in dangerous_chars:
            return "'" + value  # Prefix with single quote to force text
    return value

def generate_daily_report():
    # ... existing code ...
    
    # Sanitize before saving
    for col in df.columns:
        df[col] = df[col].apply(sanitize_csv_value)
    
    df.to_csv(report_file, index=False)
```

### 6. Path Traversal in File Operations
**Location**: File naming in `generate_daily_report()`  
**Issue**: Filename uses user-controlled date format

**Risk**:
- Although low risk here, datetime formatting could potentially be exploited
- No validation that files are written to expected directory

**Recommendation**:
```python
import os

def safe_filename(base_name: str, extension: str = "csv") -> str:
    """Generate safe filename with validation."""
    # Use secure timestamp
    timestamp = datetime.now(TIMEZONE).strftime('%Y%m%d_%H%M%S')
    
    # Sanitize base name
    safe_base = "".join(c for c in base_name if c.isalnum() or c in ['_', '-'])
    
    # Construct path
    filename = f"{safe_base}_{timestamp}.{extension}"
    
    # Ensure it's in current directory
    full_path = os.path.abspath(filename)
    if not full_path.startswith(os.path.abspath('.')):
        raise ValueError("Path traversal detected")
    
    return filename

# Usage
report_file = safe_filename("daily_trade_report")
api_log_file = safe_filename("api_usage_log")
```

### 7. Missing TLS/HTTPS Verification
**Location**: OpenAlgo client initialization  
**Issue**: API host defaults to HTTP (not HTTPS)

```python
OPENALGO_API_HOST = os.getenv("OPENALGO_API_HOST", "http://127.0.0.1:5000")
```

**Risk**:
- API keys and trade data sent in plain text over network
- Vulnerable to man-in-the-middle attacks if not localhost

**Recommendation**:
```python
def validate_api_host(host: str) -> str:
    """Ensure API host uses secure connection if not localhost."""
    from urllib.parse import urlparse
    
    parsed = urlparse(host)
    
    # Allow HTTP only for localhost
    if parsed.scheme == 'http':
        if parsed.hostname not in ['localhost', '127.0.0.1', '::1']:
            raise ValueError(f"HTTP not allowed for remote hosts. Use HTTPS: {host}")
            
    return host

API_HOST = validate_api_host(os.getenv("OPENALGO_API_HOST", "http://127.0.0.1:5000"))
```

### 8. Insufficient Logging of Security Events
**Location**: Throughout codebase  
**Issue**: No audit trail for critical operations

**Risk**:
- Can't detect unauthorized access or unusual trading patterns
- Difficult to debug security incidents

**Recommendation**:
```python
def audit_log(event_type: str, details: dict):
    """Log security-relevant events."""
    audit_entry = {
        'timestamp': datetime.now(TIMEZONE).isoformat(),
        'event_type': event_type,
        'details': details,
        'trading_mode': TRADING_MODE
    }
    
    logger.warning(f"AUDIT: {event_type} | {details}")
    
    # Also write to separate audit file
    audit_file = f"audit_log_{datetime.now(TIMEZONE).strftime('%Y%m')}.csv"
    pd.DataFrame([audit_entry]).to_csv(audit_file, mode='a', header=not os.path.exists(audit_file), index=False)

# Use for critical events
audit_log("API_LIMIT_REACHED", {"count": api_request_count, "limit": MAX_API_REQUESTS_PER_DAY})
audit_log("ORDER_PLACED", {"symbol": SYMBOL, "action": action, "quantity": qty, "mode": TRADING_MODE})
audit_log("AUTO_SQUARE_OFF", {"position": paper_position, "capital": paper_capital})
```

---

## 🔵 LOW SECURITY ISSUES

### 9. Hardcoded Default Values
**Location**: Configuration loading  
**Issue**: Potentially insecure defaults

```python
API_KEY = os.getenv("OPENALGO_API_KEY", "your-openalgo-apikey")  # Insecure default
```

**Recommendation**:
```python
# Require critical values, don't use defaults
API_KEY = os.getenv("OPENALGO_API_KEY")
if not API_KEY or API_KEY == "your-openalgo-apikey":
    raise ValueError("OPENALGO_API_KEY must be set in .env file")
```

### 10. Missing Rate Limit for WebSocket Reconnection
**Location**: `main()` WebSocket connection  
**Issue**: No backoff strategy for reconnection

**Risk**:
- Could cause API rate limit violations during connection issues
- Potential DoS if reconnects too aggressively

**Recommendation**:
```python
import time
from functools import wraps

def exponential_backoff(max_retries=5, base_delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
                    time.sleep(delay)
        return wrapper
    return decorator

@exponential_backoff(max_retries=5, base_delay=2)
def connect_websocket():
    client.connect()
    client.subscribe_ltp(instruments, on_data_received=ltp_callback)
```

---

## Additional Recommendations

### 11. Implement Secrets Management
Use environment-specific secret management:

```python
# For production
import boto3
from botocore.exceptions import ClientError

def get_secret(secret_name):
    """Retrieve secret from AWS Secrets Manager."""
    session = boto3.session.Session()
    client = session.client(service_name='secretsmanager', region_name='ap-south-1')
    
    try:
        response = client.get_secret_value(SecretId=secret_name)
        return json.loads(response['SecretString'])
    except ClientError as e:
        logger.error(f"Failed to retrieve secret: {e}")
        raise

# Load secrets
if os.getenv("ENVIRONMENT") == "production":
    secrets = get_secret("ema-bot/openalgo")
    API_KEY = secrets['api_key']
else:
    API_KEY = os.getenv("OPENALGO_API_KEY")
```

### 12. Add Health Check Endpoint
Implement monitoring for production deployment:

```python
from flask import Flask, jsonify
import threading

health_app = Flask(__name__)

@health_app.route('/health')
def health_check():
    """Health check endpoint for monitoring."""
    return jsonify({
        'status': 'healthy' if running else 'unhealthy',
        'trading_mode': TRADING_MODE,
        'api_usage': f"{api_request_count}/{MAX_API_REQUESTS_PER_DAY}",
        'websocket_connected': client.is_connected() if hasattr(client, 'is_connected') else None,
        'last_ltp_update': last_ltp,
        'timestamp': datetime.now(TIMEZONE).isoformat()
    })

def run_health_server():
    health_app.run(host='127.0.0.1', port=8080)

# Start in background thread
health_thread = threading.Thread(target=run_health_server, daemon=True)
health_thread.start()
```

### 13. Implement Trade Limits (Circuit Breaker for Losses)
Add financial risk controls:

```python
# Add to configuration
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", "50000"))  # Max loss per day
MAX_POSITION_SIZE = float(os.getenv("MAX_POSITION_SIZE", "100000"))  # Max position value

def check_risk_limits():
    """Ensure trading within risk parameters."""
    global paper_capital
    
    # Check daily loss limit
    daily_loss = PAPER_TRADING_CAPITAL - paper_capital
    if daily_loss > MAX_DAILY_LOSS:
        logger.critical(f"🚨 DAILY LOSS LIMIT EXCEEDED: ₹{daily_loss:.2f} > ₹{MAX_DAILY_LOSS:.2f}")
        auto_square_off()
        raise Exception("Daily loss limit exceeded - trading halted")
    
    # Check position size
    position_value = abs(paper_position) * (last_ltp or 0)
    if position_value > MAX_POSITION_SIZE:
        logger.critical(f"🚨 POSITION SIZE LIMIT EXCEEDED: ₹{position_value:.2f} > ₹{MAX_POSITION_SIZE:.2f}")
        auto_square_off()
        raise Exception("Position size limit exceeded - trading halted")

# Call before each trade
def place_market_order(action: str, qty: int = QUANTITY):
    check_risk_limits()
    # ... rest of function
```

---

## Summary

**Critical Issues**: 1  
**High Issues**: 4  
**Medium Issues**: 4  
**Low Issues**: 2

**Immediate Actions Required**:
1. 🔴 Rotate API key and remove from version control
2. 🟠 Add thread locks for global state
3. 🟠 Implement input validation
4. 🟡 Add CSV sanitization
5. 🔵 Require API key validation on startup

**Estimated Time to Fix**: 4-6 hours

**Testing Requirements**: 
- Unit tests for all validation functions
- Integration tests with mocked API
- Security penetration testing
- Load testing for race conditions
