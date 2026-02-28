#!/bin/bash
# Windows setup script for Telegram YouTube Summarizer Bot

echo "🚀 Setting up Telegram YouTube Summarizer Bot (Windows)"
echo "========================================================"

# Check Python version
python --version
if %ERRORLEVEL% NEQ 0 (
    echo "❌ Python not found. Please install Python 3.10+"
    exit /b 1
)

echo "✓ Python found"

# Create virtual environment
if not exist "venv" (
    echo "📦 Creating virtual environment..."
    python -m venv venv
)

# Activate virtual environment
call venv\Scripts\activate.bat
echo "✓ Virtual environment activated"

# Upgrade pip
echo "📥 Upgrading pip..."
python -m pip install --upgrade pip setuptools wheel

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Copy .env if not exists
if not exist ".env" (
    echo "📝 Creating .env from template..."
    copy .env.example .env
    echo "⚠️  Please edit .env with your Telegram bot token and other settings"
)

# Run tests (optional)
if "%1"=="--test" (
    echo "🧪 Running tests..."
    pytest tests/ -v
)

echo.
echo "✅ Setup complete!"
echo.
echo "📋 Next steps:"
echo "1. Edit .env with your TELEGRAM_BOT_TOKEN"
echo "2. Ensure OpenClaw LLM is running on http://localhost:8000"
echo "3. Run: python main.py"
echo.
echo "📚 For more info, see README.md"
