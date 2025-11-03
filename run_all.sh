#!/bin/bash

# ==============================================================================
# EMA Crossover Trading Bot - Complete Test & Run Script
# ==============================================================================
# This script performs complete verification, testing, and bot execution
# Run with: ./run_all.sh [option]
#
# Options:
#   test     - Run unit tests only
#   verify   - Run setup verification only
#   bot      - Run the bot (analyzer mode)
#   realtime - Run the real-time bot
#   all      - Run tests, verify, then ask to start bot (default)
# ==============================================================================

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Banner function
print_banner() {
    echo ""
    echo -e "${CYAN}============================================================${NC}"
    echo -e "${CYAN}$1${NC}"
    echo -e "${CYAN}============================================================${NC}"
    echo ""
}

# Section header function
print_section() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}▶ $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

# Success message
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

# Error message
print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Warning message
print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Info message
print_info() {
    echo -e "${CYAN}ℹ $1${NC}"
}

# Default option
OPTION="${1:-all}"

# Change to script directory
cd "$(dirname "$0")"

print_banner "EMA Crossover Trading Bot - Automated Test & Run"

# ==============================================================================
# FUNCTION: Run Unit Tests
# ==============================================================================
run_tests() {
    print_section "Running Unit Tests"
    
    # Check if pytest is installed
    if ! python3 -c "import pytest" 2>/dev/null; then
        print_warning "pytest not installed. Installing..."
        pip3 install -q pytest pytest-mock
    fi
    
    # Run analyzer mode tests
    print_info "Testing Analyzer Mode Bot..."
    if python3 -m pytest tests/test_ema_analyzer_mode.py -v --tb=short; then
        ANALYZER_TESTS=$(python3 -m pytest tests/test_ema_analyzer_mode.py -q 2>&1 | grep "passed" | awk '{print $1}')
        print_success "Analyzer Mode: $ANALYZER_TESTS tests passed"
    else
        print_error "Analyzer mode tests failed"
        return 1
    fi
    
    echo ""
    
    # Run real-time bot tests
    print_info "Testing Real-time Bot..."
    if python3 -m pytest tests/test_ema_bot.py -v --tb=short; then
        REALTIME_TESTS=$(python3 -m pytest tests/test_ema_bot.py -q 2>&1 | grep "passed" | awk '{print $1}')
        print_success "Real-time Bot: $REALTIME_TESTS tests passed"
    else
        print_error "Real-time bot tests failed"
        return 1
    fi
    
    echo ""
    print_success "All unit tests passed! ✨"
    
    # Generate test summary
    TOTAL_TESTS=$((ANALYZER_TESTS + REALTIME_TESTS))
    echo ""
    echo -e "${GREEN}╔══════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║       Test Summary                   ║${NC}"
    echo -e "${GREEN}╠══════════════════════════════════════╣${NC}"
    echo -e "${GREEN}║  Analyzer Mode:  ${ANALYZER_TESTS} tests passed    ║${NC}"
    echo -e "${GREEN}║  Real-time Bot:  ${REALTIME_TESTS} tests passed    ║${NC}"
    echo -e "${GREEN}╠══════════════════════════════════════╣${NC}"
    echo -e "${GREEN}║  Total:          ${TOTAL_TESTS} tests passed    ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════╝${NC}"
    echo ""
}

# ==============================================================================
# FUNCTION: Verify Setup
# ==============================================================================
verify_setup() {
    print_section "Verifying Setup"
    
    if [ -x "./verify_setup.sh" ]; then
        ./verify_setup.sh
        return $?
    else
        print_error "verify_setup.sh not found or not executable"
        return 1
    fi
}

# ==============================================================================
# FUNCTION: Run Analyzer Mode Bot
# ==============================================================================
run_analyzer_bot() {
    print_section "Starting Analyzer Mode Bot"
    
    print_info "Press Ctrl+C to stop the bot"
    print_info "Logs: tail -f logs/ema_analyzer_mode.log"
    echo ""
    
    sleep 2
    python3 src/ema_analyzer_mode.py
}

# ==============================================================================
# FUNCTION: Run Real-time Bot
# ==============================================================================
run_realtime_bot() {
    print_section "Starting Real-time Bot (Paper Trading)"
    
    print_info "Press Ctrl+C to stop the bot"
    print_info "Logs: tail -f logs/ema_crossover_realtime.log"
    echo ""
    
    sleep 2
    python3 src/ema_crossover_realtime.py
}

# ==============================================================================
# FUNCTION: Show Usage
# ==============================================================================
show_usage() {
    echo "Usage: ./run_all.sh [option]"
    echo ""
    echo "Options:"
    echo "  test     - Run unit tests only"
    echo "  verify   - Run setup verification only"
    echo "  bot      - Run the analyzer mode bot directly"
    echo "  realtime - Run the real-time bot directly"
    echo "  all      - Run tests, verify, then ask to start bot (default)"
    echo "  help     - Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./run_all.sh           # Run everything and start bot"
    echo "  ./run_all.sh test      # Just run tests"
    echo "  ./run_all.sh verify    # Just verify setup"
    echo "  ./run_all.sh bot       # Start analyzer bot directly"
}

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

case "$OPTION" in
    test)
        run_tests
        ;;
    
    verify)
        verify_setup
        ;;
    
    bot)
        run_analyzer_bot
        ;;
    
    realtime)
        run_realtime_bot
        ;;
    
    all)
        # Run tests
        if run_tests; then
            print_success "Tests completed successfully"
        else
            print_error "Tests failed. Please fix errors before running the bot."
            exit 1
        fi
        
        echo ""
        
        # Verify setup
        if verify_setup; then
            print_success "Setup verification passed"
        else
            print_error "Setup verification failed. Please fix issues before running the bot."
            exit 1
        fi
        
        echo ""
        print_banner "All Checks Passed! Ready to Run Bot"
        
        # Ask user which bot to run
        echo -e "${YELLOW}Which bot would you like to run?${NC}"
        echo ""
        echo "  1) Analyzer Mode Bot (Recommended for testing)"
        echo "  2) Real-time Bot (Paper trading with WebSocket)"
        echo "  3) Skip - Don't run any bot"
        echo ""
        read -p "Enter choice [1-3]: " choice
        
        case "$choice" in
            1)
                run_analyzer_bot
                ;;
            2)
                run_realtime_bot
                ;;
            3)
                print_info "Skipping bot execution"
                echo ""
                echo "To run manually:"
                echo "  Analyzer Mode: python3 src/ema_analyzer_mode.py"
                echo "  Real-time:     python3 src/ema_crossover_realtime.py"
                ;;
            *)
                print_warning "Invalid choice. Exiting."
                exit 0
                ;;
        esac
        ;;
    
    help|--help|-h)
        show_usage
        ;;
    
    *)
        print_error "Unknown option: $OPTION"
        echo ""
        show_usage
        exit 1
        ;;
esac

print_info "Done!"
