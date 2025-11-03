#!/bin/bash
# Quick Start Script for EMA Trading Bots
# This script helps you choose and run the appropriate bot

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to check if virtual environment exists
check_venv() {
    if [ ! -d ".venv" ]; then
        print_warning "Virtual environment not found. Creating..."
        python3 -m venv .venv
        source .venv/bin/activate
        pip install --upgrade pip
        pip install openalgo python-dotenv pandas apscheduler pytz websockets
        print_success "Virtual environment created and dependencies installed"
    fi
}

# Function to check if .env exists
check_env() {
    if [ ! -f ".env" ]; then
        print_error ".env file not found!"
        print_info "Please create .env from .env.example:"
        print_info "  cp .env.example .env"
        print_info "  # Edit .env with your API key"
        exit 1
    fi
}

# Function to check OpenAlgo analyzer status
check_analyzer_mode() {
    source .env
    python3 << EOF
import openalgo
try:
    client = openalgo.AccountAPI(api_key="$OPENALGO_API_KEY", host="$OPENALGO_API_HOST")
    response = client.analyzerstatus()
    if response.get('status') == 'success':
        analyzer_on = response.get('data', {}).get('analyze_mode', False)
        if analyzer_on:
            print("✅ Analyzer mode is ENABLED - Safe for testing")
        else:
            print("🔴 Analyzer mode is DISABLED - Orders will be REAL!")
    else:
        print("⚠️ Could not check analyzer status")
except Exception as e:
    print(f"⚠️ Error: {e}")
EOF
}

# Main menu
show_menu() {
    clear
    echo "========================================"
    echo "    EMA Crossover Trading Bots"
    echo "========================================"
    echo ""
    echo "Choose which bot to run:"
    echo ""
    echo "1) Paper Trading Bot (Original)"
    echo "   - Local simulation"
    echo "   - Fast development"
    echo "   - No OpenAlgo analyzer needed"
    echo ""
    echo "2) Analyzer Mode Bot (Production)"
    echo "   - Real API integration"
    echo "   - OpenAlgo dashboard visibility"
    echo "   - Easy transition to live trading"
    echo ""
    echo "3) Check Analyzer Mode Status"
    echo "4) View Bot Comparison Guide"
    echo "5) Exit"
    echo ""
    read -p "Enter your choice [1-5]: " choice
}

# Run paper trading bot
run_paper_trading() {
    print_info "Starting Paper Trading Bot..."
    print_info "Using local simulation (no analyzer mode needed)"
    echo ""
    source .venv/bin/activate
    python src/ema_crossover_realtime.py
}

# Run analyzer mode bot
run_analyzer_mode() {
    print_info "Starting Analyzer Mode Bot..."
    echo ""
    
    # Check analyzer status
    print_info "Checking analyzer mode status..."
    check_analyzer_mode
    echo ""
    
    print_warning "Press Enter to continue or Ctrl+C to cancel..."
    read
    
    source .venv/bin/activate
    python src/ema_analyzer_mode.py
}

# View comparison guide
view_comparison() {
    clear
    if [ -f "docs/BOT_COMPARISON.md" ]; then
        less docs/BOT_COMPARISON.md
    else
        print_error "Comparison guide not found!"
    fi
}

# Main script
main() {
    # Check prerequisites
    check_venv
    check_env
    
    # Show menu and handle choice
    show_menu
    
    case $choice in
        1)
            run_paper_trading
            ;;
        2)
            run_analyzer_mode
            ;;
        3)
            print_info "Checking analyzer mode status..."
            check_analyzer_mode
            echo ""
            read -p "Press Enter to return to menu..."
            main
            ;;
        4)
            view_comparison
            main
            ;;
        5)
            print_success "Goodbye!"
            exit 0
            ;;
        *)
            print_error "Invalid choice. Please try again."
            sleep 2
            main
            ;;
    esac
}

# Run main function
main
