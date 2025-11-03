#!/bin/bash

# EMA Crossover Bot - Quick Start Checklist
# Run this script to verify your setup before running the bot

echo "=========================================="
echo "EMA Crossover Bot - Setup Verification"
echo "=========================================="
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Track overall status
ALL_GOOD=true

# 1. Check Python version
echo "1. Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
if [ -n "$PYTHON_VERSION" ]; then
    MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 8 ]; then
        echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION detected (requirement: 3.8+)"
    else
        echo -e "${RED}✗${NC} Python $PYTHON_VERSION is too old (requirement: 3.8+)"
        ALL_GOOD=false
    fi
else
    echo -e "${RED}✗${NC} Python 3 not found"
    ALL_GOOD=false
fi
echo ""

# 2. Check if .env file exists
echo "2. Checking configuration file..."
if [ -f ".env" ]; then
    echo -e "${GREEN}✓${NC} .env file found"
    
    # Check for required variables
    REQUIRED_VARS=("OPENALGO_API_KEY" "OPENALGO_API_HOST" "SYMBOL" "EXCHANGE")
    for var in "${REQUIRED_VARS[@]}"; do
        if grep -q "^$var=" .env; then
            VALUE=$(grep "^$var=" .env | cut -d= -f2)
            if [ -z "$VALUE" ] || [ "$VALUE" == "your-api-key-here" ]; then
                echo -e "  ${YELLOW}⚠${NC} $var is not set or using default value"
                ALL_GOOD=false
            else
                echo -e "  ${GREEN}✓${NC} $var is configured"
            fi
        else
            echo -e "  ${RED}✗${NC} $var is missing"
            ALL_GOOD=false
        fi
    done
else
    echo -e "${RED}✗${NC} .env file not found"
    echo "  Please copy .env.example to .env and configure it"
    ALL_GOOD=false
fi
echo ""

# 3. Check Python dependencies
echo "3. Checking Python dependencies..."
REQUIRED_PACKAGES=("openalgo" "pandas" "apscheduler" "pytz" "dotenv")
for package in "${REQUIRED_PACKAGES[@]}"; do
    if python3 -c "import $package" 2>/dev/null; then
        echo -e "  ${GREEN}✓${NC} $package installed"
    else
        echo -e "  ${RED}✗${NC} $package not installed"
        ALL_GOOD=false
    fi
done
echo ""

# 4. Check OpenAlgo connection
echo "4. Checking OpenAlgo connection..."
if [ -f ".env" ]; then
    API_HOST=$(grep "^OPENALGO_API_HOST=" .env | cut -d= -f2)
    if [ -n "$API_HOST" ]; then
        if curl -s -f -o /dev/null "$API_HOST" 2>/dev/null; then
            echo -e "${GREEN}✓${NC} OpenAlgo is running at $API_HOST"
        else
            echo -e "${RED}✗${NC} Cannot connect to OpenAlgo at $API_HOST"
            echo "  Please start OpenAlgo application"
            ALL_GOOD=false
        fi
    else
        echo -e "${YELLOW}⚠${NC} OPENALGO_API_HOST not configured in .env"
        ALL_GOOD=false
    fi
else
    echo -e "${YELLOW}⚠${NC} Cannot check - .env file missing"
fi
echo ""

# 5. Check required directories
echo "5. Checking directories..."
REQUIRED_DIRS=("logs" "reports" "src" "tests")
for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "  ${GREEN}✓${NC} $dir/ directory exists"
    else
        echo -e "  ${YELLOW}⚠${NC} $dir/ directory missing (will be created automatically)"
    fi
done
echo ""

# 6. Check bot files
echo "6. Checking bot files..."
BOT_FILES=("src/ema_crossover_realtime.py" "src/ema_analyzer_mode.py")
for file in "${BOT_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "  ${GREEN}✓${NC} $file found"
    else
        echo -e "  ${RED}✗${NC} $file not found"
        ALL_GOOD=false
    fi
done
echo ""

# 7. Quick syntax check
echo "7. Checking Python syntax..."
for file in "${BOT_FILES[@]}"; do
    if [ -f "$file" ]; then
        if python3 -m py_compile "$file" 2>/dev/null; then
            echo -e "  ${GREEN}✓${NC} $file syntax OK"
        else
            echo -e "  ${RED}✗${NC} $file has syntax errors"
            ALL_GOOD=false
        fi
    fi
done
echo ""

# Final summary
echo "=========================================="
if [ "$ALL_GOOD" = true ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo ""
    echo "You're ready to run the bot:"
    echo "  ./start_bot.sh"
    echo "  OR"
    echo "  python3 src/ema_analyzer_mode.py"
    echo ""
    echo "Documentation:"
    echo "  - Operation Guide: OPERATION_GUIDE.md"
    echo "  - Quick Start: QUICK_START.md"
    echo "  - README: README.md"
else
    echo -e "${RED}✗ Some checks failed${NC}"
    echo ""
    echo "Please fix the issues above before running the bot."
    echo ""
    echo "Common fixes:"
    echo "  - Install dependencies: pip install -r requirements.txt"
    echo "  - Configure .env: Copy and edit configuration file"
    echo "  - Start OpenAlgo: Launch OpenAlgo application"
    echo ""
    echo "For help, see OPERATION_GUIDE.md"
fi
echo "=========================================="
