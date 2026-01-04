#!/bin/bash
# Quick test script for running CDDAi with OpenRouter API
# Usage: ./run_test_with_openrouter.sh

set -e

# Color codes for pretty output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}CDDAi OpenRouter API Test${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

echo -e "${GREEN}✓ Using hardcoded OpenRouter API key (internal testing)${NC}"
echo ""

# Install dependencies if needed
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Show pricing info
echo -e "${BLUE}OpenRouter Pricing Info:${NC}"
echo "  Model: anthropic/claude-sonnet-4.5"
echo "  Input:  ~\$3.00 per million tokens"
echo "  Output: ~\$15.00 per million tokens"
echo ""
echo "  Estimated cost per 50-turn run: \$0.10 - \$0.30"
echo "  (depends on knowledge base size and decision complexity)"
echo ""

# Run the test
echo -e "${YELLOW}Starting test run...${NC}"
echo ""
python tests/validation/test_harness_3day_survival.py \
    --attempts 1 \
    --batch-name "openrouter-test" \
    --log-level INFO

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Test completed!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Check logs/session_*.jsonl for detailed decision logs"
echo ""
echo -e "${BLUE}To check your OpenRouter credit usage:${NC}"
echo "  Visit: https://openrouter.ai/activity"
echo ""
