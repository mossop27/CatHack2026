#!/bin/bash
# run-tests.sh - Run all tests with coverage reporting

set -e

echo "🧪 Running CatHack2026 Test Suite..."
echo ""

# Data Processing Tests
echo "📦 Testing data-processing module..."
cd data-processing
source venv/bin/activate
pytest tests/ -v --cov=src/ --cov-report=term-missing --cov-report=html
COVERAGE_DP=$(coverage report --skip-covered | tail -1 | awk '{print $NF}' | sed 's/%//')
echo "✅ Data processing coverage: $COVERAGE_DP%"
cd ..

echo ""

# Home Assistant Plugin Tests
echo "🏠 Testing Home Assistant plugin..."
cd home-assistant-plugin
source venv_ha/bin/activate
pytest tests/ -v
cd ..

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✨ All tests passed!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Coverage report generated:"
echo "   data-processing/htmlcov/index.html"
echo ""
