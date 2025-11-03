# Security & Testing Action Checklist
## EMA Crossover Real-time Trading Bot

**Date**: November 3, 2025  
**Priority**: CRITICAL - Complete before ANY real trading

---

## ⚠️ IMMEDIATE ACTIONS (Do These NOW)

### 🔴 1. Secure Your API Key (5 minutes)

- [ ] **Rotate API key in OpenAlgo dashboard**
  - Go to OpenAlgo → Settings → API Keys
  - Click "Regenerate" or create new key
  - Copy new key to secure location
  - Delete old key

- [ ] **Update .env with new key**
  ```bash
  # Edit .env file
  nano .env
  # Replace OPENALGO_API_KEY value with new key
  ```

- [ ] **Verify .env is gitignored**
  ```bash
  # Check if .env is in .gitignore
  grep "^\.env$" .gitignore
  
  # If not found, add it
  echo ".env" >> .gitignore
  ```

- [ ] **Remove .env from git (if already committed)**
  ```bash
  # Stop tracking .env
  git rm --cached .env
  git commit -m "Remove .env from version control"
  
  # Verify .env.example exists
  ls -la .env.example
  ```

- [ ] **Purge .env from git history (if needed)**
  ```bash
  # WARNING: This rewrites history
  git filter-branch --force --index-filter \
    "git rm --cached --ignore-unmatch .env" \
    --prune-empty --tag-name-filter cat -- --all
  
  # Force push if using remote
  # git push origin --force --all
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

## 🟠 HIGH PRIORITY (Complete Before Testing)

### 2. Install Testing Dependencies (2 minutes)

- [ ] **Install pytest and dependencies**
  ```bash
  source .venv/bin/activate
  pip install -r requirements-test.txt
  ```

- [ ] **Verify installation**
  ```bash
  pytest --version
  python -c "import pytest; print('✓ pytest installed')"
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

### 3. Run Unit Tests (5 minutes)

- [ ] **Run all tests**
  ```bash
  pytest test_ema_bot.py -v
  ```

- [ ] **Check test results**
  - Total tests run: _______
  - Tests passed: _______
  - Tests failed: _______
  - Tests skipped: _______

- [ ] **Run with coverage**
  ```bash
  pytest test_ema_bot.py --cov=ema_crossover_realtime --cov-report=html
  open htmlcov/index.html  # View coverage report
  ```

- [ ] **Coverage percentage**: _______%

**Expected Failures** (these are OK):
- `TestThreadSafety` tests (documents race conditions)
- `TestSecurityFeatures::test_csv_injection_prevention` (documents issue)

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

### 4. Run Security Scans (5 minutes)

- [ ] **Install security tools**
  ```bash
  pip install bandit safety
  ```

- [ ] **Run Bandit security scan**
  ```bash
  bandit -r ema_crossover_realtime.py -f screen
  ```
  - Issues found: _______
  - Critical: _______
  - High: _______

- [ ] **Run dependency vulnerability scan**
  ```bash
  safety check
  ```
  - Vulnerabilities found: _______

- [ ] **Review findings and create action items**

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

## 🟡 MEDIUM PRIORITY (Fix Before Production)

### 5. Integrate Security Fixes (2-3 hours)

#### Thread Safety (1 hour)

- [ ] **Import thread-safe utilities**
  ```python
  from security_fixes import ThreadSafeCounter, ThreadSafeList
  ```

- [ ] **Replace api_request_count**
  ```python
  # OLD: api_request_count = 0
  # NEW:
  api_request_count = ThreadSafeCounter(0)
  
  # Update all usages:
  # OLD: api_request_count += 1
  # NEW: api_request_count.increment()
  
  # OLD: if api_request_count >= limit:
  # NEW: if api_request_count.value >= limit:
  ```

- [ ] **Replace order_count**
  ```python
  order_count = ThreadSafeCounter(0)
  # Update all usages similarly
  ```

- [ ] **Replace request_timestamps**
  ```python
  # OLD: request_timestamps = []
  # NEW:
  request_timestamps = ThreadSafeList()
  
  # Update all usages:
  # OLD: request_timestamps.append(time.time())
  # NEW: request_timestamps.append(time.time())  # Same!
  
  # OLD: request_timestamps = [ts for ts in request_timestamps if ...]
  # NEW: request_timestamps.filter(lambda ts: ...)
  ```

- [ ] **Test thread safety**
  ```bash
  pytest test_ema_bot.py::TestThreadSafety -v
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

#### Configuration Validation (30 minutes)

- [ ] **Import validator**
  ```python
  from security_fixes import validate_config
  ```

- [ ] **Add validation on startup**
  ```python
  # After loading environment variables, before main()
  config = {
      'API_KEY': API_KEY,
      'SHORT_EMA': SHORT_EMA,
      'LONG_EMA': LONG_EMA,
      'QUANTITY': QUANTITY,
      'PAPER_TRADING_CAPITAL': PAPER_TRADING_CAPITAL,
      'REFRESH_SECONDS': REFRESH_SECONDS,
      'MAX_REQUESTS_PER_SECOND': MAX_REQUESTS_PER_SECOND,
      'TRADING_MODE': TRADING_MODE,
      'SYMBOL': SYMBOL,
      'EXCHANGE': EXCHANGE
  }
  
  try:
      validate_config(config)
  except ValueError as e:
      logger.critical(f"Configuration error: {e}")
      sys.exit(1)
  ```

- [ ] **Test with invalid config**
  - Set SHORT_EMA > LONG_EMA in .env
  - Run bot, should exit with error
  - Restore valid config

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

#### CSV Sanitization (15 minutes)

- [ ] **Import sanitizer**
  ```python
  from security_fixes import sanitize_dataframe_for_csv
  ```

- [ ] **Update generate_daily_report()**
  ```python
  def generate_daily_report():
      # ... existing code ...
      df = pd.DataFrame(trade_log)
      
      # ADD THIS BEFORE to_csv():
      df_safe = sanitize_dataframe_for_csv(df)
      df_safe.to_csv(report_file, index=False)
  ```

- [ ] **Test CSV safety**
  - Manually add dangerous value to trade log
  - Generate report
  - Open in Excel, verify no formula execution

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

#### Audit Logging (1 hour)

- [ ] **Import audit logger**
  ```python
  from security_fixes import audit_log
  ```

- [ ] **Add audit logs to critical functions**
  
  **In place_market_order():**
  ```python
  def place_market_order(action: str, qty: int):
      audit_log("ORDER_PLACED", {
          "symbol": SYMBOL,
          "action": action,
          "quantity": qty,
          "mode": TRADING_MODE,
          "price": last_ltp
      }, trading_mode=TRADING_MODE)
      # ... rest of function
  ```
  
  **In check_api_limit():**
  ```python
  if api_request_count >= MAX_API_REQUESTS_PER_DAY:
      audit_log("API_LIMIT_REACHED", {
          "count": api_request_count,
          "limit": MAX_API_REQUESTS_PER_DAY
      }, trading_mode=TRADING_MODE)
  ```
  
  **In auto_square_off():**
  ```python
  def auto_square_off():
      audit_log("AUTO_SQUARE_OFF", {
          "position": paper_position,
          "capital": paper_capital
      }, trading_mode=TRADING_MODE)
      # ... rest of function
  ```

- [ ] **Verify audit log file created**
  ```bash
  ls -la audit_log_*.csv
  cat audit_log_*.csv  # View contents
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

#### Circuit Breaker (1 hour)

- [ ] **Import circuit breaker**
  ```python
  from security_fixes import CircuitBreaker, exponential_backoff
  ```

- [ ] **Add WebSocket circuit breaker**
  ```python
  # At top level
  ltp_circuit_breaker = CircuitBreaker(failure_threshold=5, timeout=60)
  
  def ltp_callback(data):
      try:
          ltp_circuit_breaker.call(_process_ltp, data)
      except Exception as e:
          logger.exception("LTP callback failed")
  
  def _process_ltp(data):
      # Move existing ltp_callback logic here
      # ... existing code ...
  ```

- [ ] **Add WebSocket reconnection with backoff**
  ```python
  @exponential_backoff(max_retries=5, base_delay=2)
  def connect_websocket():
      client.connect()
      client.subscribe_ltp(instruments, on_data_received=ltp_callback)
  
  # In main():
  try:
      connect_websocket()
  except Exception:
      logger.exception("WebSocket connection failed after retries")
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

#### Risk Management (30 minutes)

- [ ] **Add risk limits to .env**
  ```bash
  # Edit .env
  echo "MAX_DAILY_LOSS=50000" >> .env
  echo "MAX_POSITION_SIZE=100000" >> .env
  ```

- [ ] **Import risk manager**
  ```python
  from security_fixes import RiskManager
  ```

- [ ] **Initialize risk manager**
  ```python
  # After loading config
  risk_mgr = RiskManager(
      max_daily_loss=float(os.getenv("MAX_DAILY_LOSS", "50000")),
      max_position_size=float(os.getenv("MAX_POSITION_SIZE", "100000")),
      initial_capital=PAPER_TRADING_CAPITAL
  )
  ```

- [ ] **Add risk checks before trades**
  ```python
  def place_market_order(action: str, qty: int):
      # ADD THIS AT START:
      try:
          position_value = abs(paper_position) * (last_ltp or 0)
          risk_mgr.check_limits(
              current_capital=paper_capital,
              position_value=position_value,
              current_ltp=last_ltp or 0
          )
      except Exception as e:
          logger.critical(f"Risk limit breach: {e}")
          auto_square_off()
          raise
      
      # ... rest of function
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

### 6. Manual Testing (1 hour)

- [ ] **Test with paper trading mode**
  ```bash
  # Ensure TRADING_MODE=paper in .env
  python ema_crossover_realtime.py
  ```

- [ ] **Verify startup logs**
  - [ ] Configuration validation passed
  - [ ] WebSocket connected
  - [ ] Scheduler started
  - [ ] Paper trading mode active

- [ ] **Monitor for 15 minutes**
  - [ ] LTP updates received
  - [ ] Historical data refreshed
  - [ ] No errors/crashes
  - [ ] API usage logged

- [ ] **Test Ctrl+C shutdown**
  - [ ] Graceful shutdown
  - [ ] Scheduler stopped
  - [ ] WebSocket disconnected

- [ ] **Check generated files**
  ```bash
  ls -la *.csv
  # Should see audit_log_*.csv if any events occurred
  ```

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

## 🔵 OPTIONAL ENHANCEMENTS

### 7. Additional Security Hardening

- [ ] **Use environment-specific secrets**
  - Consider AWS Secrets Manager
  - Consider HashiCorp Vault
  - Consider Azure Key Vault

- [ ] **Set up monitoring/alerting**
  - Health check endpoint
  - Prometheus metrics
  - Grafana dashboards

- [ ] **Enable 2FA on OpenAlgo account**

- [ ] **Regular security audits**
  - Schedule monthly scans
  - Review audit logs weekly

**Status**: ⬜ NOT STARTED | ⏳ IN PROGRESS | ✅ COMPLETED

---

## 📋 Final Pre-Production Checklist

### Before LIVE Trading

- [ ] All CRITICAL issues resolved
- [ ] All HIGH priority issues resolved
- [ ] Unit tests passing (except known thread safety tests)
- [ ] Security scan shows no critical vulnerabilities
- [ ] API key rotated and secured
- [ ] .env removed from git history
- [ ] .gitignore includes .env
- [ ] Manual testing completed (1 full day)
- [ ] Risk limits configured and tested
- [ ] Audit logging verified
- [ ] Thread safety fixes implemented
- [ ] CSV sanitization active
- [ ] Circuit breakers in place
- [ ] Documentation reviewed
- [ ] Backup plan in place
- [ ] Emergency stop procedure defined

### Live Trading Readiness Score

**Score**: _____ / 15 items completed

**Minimum Required**: 12/15 (80%)  
**Recommended**: 15/15 (100%)

---

## 📝 Notes & Issues

### Issues Encountered

| Date | Issue | Resolution | Status |
|------|-------|------------|--------|
|      |       |            |        |
|      |       |            |        |

### Questions

| Question | Answer | Date Resolved |
|----------|--------|---------------|
|          |        |               |
|          |        |               |

---

## ✅ Sign-Off

**Security Review Completed By**: ________________  
**Date**: ________________  
**Signature**: ________________  

**Testing Completed By**: ________________  
**Date**: ________________  
**Signature**: ________________  

**Production Approval By**: ________________  
**Date**: ________________  
**Signature**: ________________  

---

**Remember**: NEVER use live trading mode until ALL security issues are resolved and thorough testing is complete. Paper trading helps identify issues without financial risk.

**Emergency Contact**: If you discover a security issue, immediately:
1. Stop the bot
2. Rotate API keys
3. Document the issue
4. Review audit logs
5. Contact security team

---

**Last Updated**: November 3, 2025  
**Version**: 1.0
