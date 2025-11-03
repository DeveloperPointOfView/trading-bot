# 🚀 Quick Start - Single Command Execution

## One Command to Rule Them All!

The `run_all.sh` script provides a **single command** to test, verify, and run the EMA Crossover Trading Bot.

---

## 📋 Quick Usage

### Run Everything (Recommended for First Time)
```bash
./run_all.sh
```

This will:
1. ✅ Run all 81 unit tests
2. ✅ Verify complete setup
3. ✅ Ask which bot to start

### Other Commands

```bash
# Just run tests (81 tests total)
./run_all.sh test

# Just verify setup
./run_all.sh verify

# Start analyzer mode bot directly
./run_all.sh bot

# Start real-time bot directly
./run_all.sh realtime

# Show help
./run_all.sh help
```

---

## 📊 What Happens When You Run It

### With `./run_all.sh` (default)

```
============================================================
EMA Crossover Trading Bot - Automated Test & Run
============================================================

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ Running Unit Tests
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ℹ Testing Analyzer Mode Bot...
✓ Analyzer Mode: 36 tests passed

ℹ Testing Real-time Bot...
✓ Real-time Bot: 45 tests passed

✓ All unit tests passed! ✨

╔══════════════════════════════════════╗
║       Test Summary                   ║
╠══════════════════════════════════════╣
║  Analyzer Mode:  36 tests passed    ║
║  Real-time Bot:  45 tests passed    ║
╠══════════════════════════════════════╣
║  Total:          81 tests passed    ║
╚══════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ Verifying Setup
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ Python 3.12 detected
✓ All dependencies installed
✓ OpenAlgo running
✓ Configuration valid
✓ Bot files syntax OK

============================================================
All Checks Passed! Ready to Run Bot
============================================================

Which bot would you like to run?

  1) Analyzer Mode Bot (Recommended for testing)
  2) Real-time Bot (Paper trading with WebSocket)
  3) Skip - Don't run any bot

Enter choice [1-3]: _
```

---

## 🎯 Use Cases

### For First-Time Setup
```bash
./run_all.sh
```
- Runs complete verification
- Ensures everything works
- Starts bot after confirmation

### For Daily Testing
```bash
./run_all.sh test
```
- Quick test run (takes ~5 seconds)
- Verifies code changes
- No bot startup

### For Quick Verification
```bash
./run_all.sh verify
```
- Checks dependencies
- Tests OpenAlgo connection
- Validates configuration

### For Direct Bot Launch
```bash
# Analyzer mode
./run_all.sh bot

# Real-time mode
./run_all.sh realtime
```
- Skips tests/verification
- Starts bot immediately
- Fastest startup

---

## 📈 Test Coverage

The script runs **81 comprehensive tests**:

### Analyzer Mode Tests (36 tests)
- ✅ API integration (OpenAlgo SDK)
- ✅ EMA calculations
- ✅ Crossover detection
- ✅ Market hours validation
- ✅ Error handling
- ✅ Configuration validation

### Real-time Bot Tests (45 tests)
- ✅ Configuration validation
- ✅ Rate limiting (API protection)
- ✅ Historical data fetching
- ✅ EMA calculations
- ✅ Signal detection
- ✅ Paper trading logic
- ✅ Auto square-off
- ✅ P&L calculations
- ✅ Security features
- ✅ Thread safety
- ✅ Error handling
- ✅ Complete trading cycle

---

## 🛡️ Safety Features

The script includes:
- ✅ **Exit on error** - Stops if tests fail
- ✅ **Automatic dependency installation** - Installs pytest if missing
- ✅ **Colored output** - Easy to spot issues
- ✅ **Test summary** - Shows pass/fail counts
- ✅ **User confirmation** - Asks before starting bot

---

## 🎨 Output Colors

- 🟢 **Green** - Success messages
- 🔴 **Red** - Error messages
- 🟡 **Yellow** - Warnings
- 🔵 **Blue** - Section headers
- 🔷 **Cyan** - Information

---

## 📝 Examples

### Example 1: First Time Setup
```bash
# Run complete verification and tests
./run_all.sh

# Choose option 1 (Analyzer Mode)
# Bot starts after all checks pass
```

### Example 2: After Code Changes
```bash
# Quick test to verify changes work
./run_all.sh test

# If all pass, run the bot
./run_all.sh bot
```

### Example 3: Troubleshooting
```bash
# Verify setup to find issues
./run_all.sh verify

# Fix any issues shown
# Then run tests
./run_all.sh test
```

### Example 4: Production Workflow
```bash
# Morning: Run all checks
./run_all.sh

# Choose option 1 to start analyzer mode
# Bot runs during market hours

# Evening: Check reports
cat reports/daily_report_*.txt
```

---

## 🔧 Customization

The script is designed to be modified. You can:

1. **Add more tests**: Edit the test section
2. **Change colors**: Modify color code variables
3. **Add validations**: Insert custom checks
4. **Modify prompts**: Change user interaction

---

## ⚡ Performance

- **Test execution**: ~5-7 seconds
- **Setup verification**: ~2 seconds
- **Total time**: ~10 seconds (before bot starts)

---

## 🆘 Troubleshooting

### Script won't run
```bash
# Make it executable
chmod +x run_all.sh

# Then run
./run_all.sh
```

### Tests fail
```bash
# See detailed error output
./run_all.sh test

# Fix issues shown in red
# Re-run tests
```

### Setup verification fails
```bash
# Run verification alone
./run_all.sh verify

# Fix issues (usually dependencies or config)
# Re-run verification
```

---

## 📚 Related Files

- **verify_setup.sh** - Detailed setup checker (called by run_all.sh)
- **start_bot.sh** - Original bot launcher
- **requirements.txt** - Python dependencies
- **tests/** - All unit test files

---

## 🎓 Best Practices

1. **Always run tests** before deploying changes
2. **Use verify** after system updates
3. **Run all** for daily startup routine
4. **Check logs** after bot starts

---

## ✨ Summary

| Command | Purpose | Time | Use When |
|---------|---------|------|----------|
| `./run_all.sh` | Full verification + bot | ~10s | First run, daily start |
| `./run_all.sh test` | Tests only | ~5s | After code changes |
| `./run_all.sh verify` | Setup check | ~2s | Troubleshooting |
| `./run_all.sh bot` | Start bot | <1s | Quick restart |

---

**One script to test, verify, and run everything! 🚀**

*For detailed operation guide, see [OPERATION_GUIDE.md](OPERATION_GUIDE.md)*
