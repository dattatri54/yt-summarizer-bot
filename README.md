# 🎬 Telegram YouTube Summarizer & Q&A Bot

A production-ready Telegram bot that summarizes YouTube videos and answers questions based on video transcripts using local LLM (OpenClaw).

## ✨ Features

- **📝 Video Summarization**: Automatically summarize YouTube videos with:
  - Video title
  - 5 key points
  - Important timestamps
  - Core takeaway
- **❓ Q&A System**: Ask questions about videos, with answers grounded strictly in transcript
- **🗣️ Multi-language**: Support for English and Hindi (easily extensible)
- **📊 Long Transcript Handling**: Automatic chunking for videos with long transcripts
- **👥 Session Management**: Per-user sessions with chat history
- **⚠️ Robust Error Handling**: Graceful handling of invalid URLs, missing transcripts, etc.
- **🔐 User Authentication**: Optional whitelist of allowed users
- **🎯 Clean Architecture**: Modular, production-ready code structure

## 🏗️ Architecture

```
yt-summarizer-bot/
├── config.py           # Configuration management
├── utils.py            # Utility functions (URL parsing, text formatting)
├── transcript.py       # YouTube transcript fetching & processing
├── llm.py             # OpenClaw LLM integration
├── summarizer.py      # Summarization & Q&A logic
├── session.py         # User session management
├── bot.py             # Telegram bot handlers
├── main.py            # Application entry point
├── requirements.txt   # Python dependencies
└── .env.example       # Environment template
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Telegram Bot Token (from @BotFather)
- OpenClaw LLM running locally (on http://localhost:8000)

### 1. Environment Setup

```bash
cd yt-summarizer-bot

# Copy environment template
cp .env.example .env

# Edit .env with your settings
# At minimum, set TELEGRAM_BOT_TOKEN
```

**Required environment variables:**
```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
OPENCLAW_API_URL=http://localhost:8000
OPENCLAW_MODEL=openclaw
```

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python3.10 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 3. Start OpenClaw LLM

Make sure OpenClaw is running and accessible:
```bash
# Example: Using Ollama with OpenClaw model
ollama serve

# In another terminal:
ollama run openclaw

# Or use an OpenAI-compatible endpoint
# Set OPENCLAW_API_URL to your endpoint
```

### 4. Run the Bot

```bash
python main.py
```

The bot will:
- Load configuration from `.env`
- Check LLM availability
- Start polling for Telegram updates
- Log all operations

## 📖 Usage

### Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize bot, show welcome message |
| `/summarize` | Start video summarization (send YouTube URL next) |
| `/ask` | Ask questions about loaded video |
| `/language` | Switch between English and Hindi |
| `/help` | Show detailed help and usage instructions |

### Example Flow

```
User: /start
Bot: Welcome message with available commands

User: /summarize
Bot: Please share a YouTube URL or video ID

User: https://youtube.com/watch?v=dQw4w9WgXcQ
Bot: ⏳ Fetching transcript...
Bot: [Detailed summary with key points and timestamps]

User: /ask
Bot: Ask your question about the video

User: What is the main topic discussed?
Bot: [Answer based on transcript]
```

## 🔧 Configuration

### Environment Variables

```env
# Telegram
TELEGRAM_BOT_TOKEN=your_token      # Required: From @BotFather
ALLOWED_USER_IDS=123,456,789       # Optional: Comma-separated user IDs (enable if set)

# LLM
OPENCLAW_API_URL=http://localhost:8000  # OpenClaw API endpoint
OPENCLAW_MODEL=openclaw                  # Model name

# Application
ENVIRONMENT=development            # development or production
LOG_LEVEL=DEBUG                    # DEBUG, INFO, WARNING, ERROR

# Optional: Tune for your needs
MAX_TRANSCRIPT_WORDS=20000        # Skip summarization for longer transcripts
CHUNK_SIZE=3000                    # Words per chunk for long transcripts
SESSION_TIMEOUT=3600              # Session timeout in seconds
MAX_CHAT_HISTORY=50               # Max Q&A exchanges to store
```

### Settings Class

Edit `config.py` to adjust defaults:
- `LLM_MAX_TOKENS`: Max tokens in LLM responses (default: 2048)
- `LLM_TIMEOUT`: LLM API timeout in seconds (default: 60)
- `SUPPORTED_LANGUAGES`: Available languages (default: English, Hindi)

## 📊 Module Overview

### `config.py`
- Loads and validates environment variables
- Provides `settings` object for configuration access
- Sets up logging based on environment

### `utils.py`
- `extract_youtube_video_id()`: Parse YouTube URLs
- `chunk_text()`: Split long transcripts
- `format_summary_message()`: Format summaries for Telegram
- `truncate_text()`: Handle message length limits

### `transcript.py`
- `TranscriptManager`: Fetch and process YouTube transcripts
- `TranscriptFetchError`: Custom exception for transcript errors
- Automatic language detection
- Long transcript chunking

### `llm.py`
- `OpenClawClient`: REST API client for OpenClaw
- `SummarizationPrompt`: Prompt templates for summarization and Q&A
- Health checks and error handling
- OpenAI-compatible API format

### `summarizer.py`
- `SummarizerManager`: Orchestrates summarization and Q&A
- `Summary`: Data class for structured summaries
- Conversation context tracking
- Graceful parsing fallbacks

### `session.py`
- `UserSession`: Per-user session with chat history
- `SessionManager`: Manage multiple user sessions
- `UserPreferences`: Language and display settings
- Automatic session expiration

### `bot.py`
- `YoutubeSummarizerBot`: Main bot class
- Telegram command handlers
- Conversation state management
- Error handling and logging

### `main.py`
- Application entry point
- Initializes bot and starts polling
- Graceful shutdown handling

## 🔍 Error Handling

The bot gracefully handles:

| Error | Response |
|-------|----------|
| Invalid YouTube URL | "❌ Invalid YouTube URL..." |
| Missing transcript | "❌ Failed to fetch transcript..." |
| LLM unavailable | "❌ Failed to generate summary..." |
| Long transcripts | Auto-chunking with notification |
| Session expired | Prompt to reload video |
| Unauthorized user | "❌ Access denied..." |

## 🧪 Testing

Run tests:
```bash
pytest tests/ -v --cov=.
```

Example test structure:
```python
# tests/test_utils.py
def test_extract_youtube_video_id():
    url = "https://youtube.com/watch?v=dQw4w9WgXcQ"
    assert extract_youtube_video_id(url) == "dQw4w9WgXcQ"

# tests/test_transcript.py
@pytest.mark.asyncio
async def test_fetch_transcript():
    manager = TranscriptManager()
    # Test transcript fetching
```

## 📈 Production Deployment

### Docker Setup

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

```bash
docker build -t yt-summarizer-bot .
docker run -d --env-file .env yt-summarizer-bot
```

### Environment Variables for Production

```env
ENVIRONMENT=production
LOG_LEVEL=INFO
ALLOWED_USER_IDS=123,456,789  # Restrict to specific users
OPENCLAW_API_URL=https://llm-api.yourhost.com  # Remote LLM endpoint
```

### Monitoring

Enable Sentry for error tracking:
```bash
pip install sentry-sdk
```

Add to `main.py`:
```python
import sentry_sdk
sentry_sdk.init("your-sentry-dsn")
```

## 🐛 Troubleshooting

### Bot doesn't respond
- Check `TELEGRAM_BOT_TOKEN` is correct
- Verify bot token with @BotFather
- Check bot is polling: look for "run_polling" in logs

### "LLM API error" or timeout
- Verify `OPENCLAW_API_URL` is correct
- Check LLM service is running: `curl http://localhost:8000/health`
- Increase `LLM_TIMEOUT` if network is slow

### "Failed to fetch transcript"
- Video URL must be public and have transcript
- Some videos auto-generate transcripts (older videos may not have)
- Try different YouTube URL format

### Session timeout issues
- Increase `SESSION_TIMEOUT` in `.env`
- Sessions clear after 1 hour by default

## 📝 Code Quality

Project follows best practices:
- **Type hints**: Full type annotations for clarity
- **Docstrings**: Module and function documentation
- **Error handling**: Try-except with logging
- **Logging**: Structured logging at appropriate levels
- **Modularity**: Separation of concerns
- **Configuration**: Externalized settings

Run code quality checks:
```bash
# Format code
black *.py

# Check style
flake8 *.py

# Sort imports
isort *.py

# Type checking
mypy *.py
```

## 🤝 Contributing

To extend the bot:

### Add New Language

1. Update `config.py`:
```python
SUPPORTED_LANGUAGES: List[str] = ["English", "Hindi", "Spanish"]
```

2. Test language in prompts:
```python
language_instruction = (
    "Responde en español." 
    if language == "Spanish"
    else "Respond in English."
)
```

### Add New Command

1. In `bot.py`:
```python
async def my_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Implementation
    pass

# In create_app():
app.add_handler(CommandHandler("mycommand", self.my_command))
```

### Integrate Different LLM

Replace in `llm.py`:
```python
# Use different API format (e.g., Claude, Gemini)
class ClaudeClient:
    def generate_text(self, prompt: str) -> str:
        # Custom implementation
        pass
```

## 📄 License

MIT License - feel free to use for personal or commercial projects.

## 💡 Future Enhancements

- [ ] Redis for distributed session management
- [ ] Database for persistent chat history
- [ ] Video summary caching
- [ ] Multiple video references in answers
- [ ] Timestamp links in summaries
- [ ] Video metadata caching
- [ ] Batch processing for multiple videos
- [ ] Admin dashboard for monitoring
- [ ] A/B testing for prompt variations
- [ ] Rate limiting per user

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs: `LOG_LEVEL=DEBUG` for detailed output
3. Test LLM availability separately
4. Verify all environment variables are set

---

**Made with ❤️ for efficient video consumption**
