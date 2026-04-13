#!/bin/bash
# setup-dev.sh - Set up complete development environment for CatHack2026

set -e

echo "🚀 Setting up CatHack2026 development environment..."

# Detect OS
OS="$(uname -s)"
case "${OS}" in
    Linux*)     OS_TYPE=Linux;;
    Darwin*)    OS_TYPE=Mac;;
    CYGWIN*)    OS_TYPE=Cygwin;;
    MINGW*)     OS_TYPE=MinGw;;
    *)          OS_TYPE="UNKNOWN"
esac

echo "📱 Detected OS: $OS_TYPE"

# Data Processing Setup
echo ""
echo "📦 Setting up data-processing module..."
cd data-processing

if [[ ! -d "venv" ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

if [[ "$OS_TYPE" == "Windows" ]] || [[ "$OS_TYPE" == "MinGw" ]] || [[ "$OS_TYPE" == "Cygwin" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

echo "✅ Data processing setup complete"
cd ..

# Home Assistant Plugin Setup
echo ""
echo "🏠 Setting up Home Assistant plugin..."
cd home-assistant-plugin

if [[ ! -d "venv_ha" ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv_ha
fi

if [[ "$OS_TYPE" == "Windows" ]] || [[ "$OS_TYPE" == "MinGw" ]] || [[ "$OS_TYPE" == "Cygwin" ]]; then
    source venv_ha/Scripts/activate
else
    source venv_ha/bin/activate
fi

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Home Assistant plugin setup complete"
cd ..

# Print next steps
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✨ Setup complete! Next steps:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Data Processing Module:"
echo "   cd data-processing"

if [[ "$OS_TYPE" == "Windows" ]] || [[ "$OS_TYPE" == "MinGw" ]] || [[ "$OS_TYPE" == "Cygwin" ]]; then
    echo "   source venv/Scripts/activate"
else
    echo "   source venv/bin/activate"
fi

echo "   pytest tests/ -v  # Run tests"
echo ""
echo "🏠 Home Assistant Plugin:"
echo "   cd home-assistant-plugin"

if [[ "$OS_TYPE" == "Windows" ]] || [[ "$OS_TYPE" == "MinGw" ]] || [[ "$OS_TYPE" == "Cygwin" ]]; then
    echo "   source venv_ha/Scripts/activate"
else
    echo "   source venv_ha/bin/activate"
fi

echo "   pytest tests/ -v  # Run tests"
echo ""
echo "📚 Documentation:"
echo "   - README.md (project overview)"
echo "   - docs/ARCHITECTURE.md (system design)"
echo "   - docs/API_REFERENCE.md (API endpoints)"
echo "   - CONTRIBUTING.md (development guidelines)"
echo ""
echo "Happy coding! 🚀"
echo ""
