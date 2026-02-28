#!/bin/bash
# Setup script for Telegram YouTube Summarizer Bot

set -e

echo "🚀 Setting up Telegram YouTube Summarizer Bot"
echo "=============================================="

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3.10 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo "📥 Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Copy .env if not exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your Telegram bot token and other settings"
fi

# Run tests (optional)
if [ "$1" == "--test" ]; then
    echo "🧪 Running tests..."
    pytest tests/ -v
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env with your TELEGRAM_BOT_TOKEN"
echo "2. Ensure OpenClaw LLM is running on http://localhost:8000"
echo "3. Run: python main.py"
echo ""
echo "📚 For more info, see README.md"
