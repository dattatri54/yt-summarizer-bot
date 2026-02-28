# Quick Start Guide

Get your Telegram YouTube Summarizer Bot running in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- OpenClaw LLM running (or any OpenAI-compatible LLM)

## Option 1: Local Setup (macOS/Linux)

### 1. Clone and Setup

```bash
cd yt-summarizer-bot

# Run setup script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source venv/bin/activate
```

### 2. Configure

```bash
# Copy and edit .env
cp .env.example .env

# Edit with your editor
nano .env  # or use your preferred editor
```

Add your Telegram bot token:
```env
TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE
```

### 3. Start OpenClaw LLM

In a new terminal:
```bash
# Using Ollama (recommended)
ollama serve

# In another terminal, pull the model:
ollama pull openclaw
```

Or use your own OpenAI-compatible endpoint and update:
```env
OPENCLAW_API_URL=https://your-llm-endpoint.com
```

### 4. Run Bot

```bash
python main.py
```

You should see:
```
🚀 Starting Telegram YouTube Summarizer Bot
Environment: development
Log Level: DEBUG
OpenClaw API: http://localhost:8000
✅ Bot initialized and ready to accept updates
```

## Option 2: Docker Setup

### 1. Prerequisites

```bash
# Install Docker and Docker Compose
docker --version
docker-compose --version
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your bot token
nano .env
```

### 3. Run

```bash
# Build and start services
docker-compose up -d

# Pull OpenClaw model (one-time)
docker exec openclaw-llm ollama pull openclaw

# Check logs
docker logs -f yt-summarizer-bot
```

## Option 3: Windows Setup

### 1. Install Python

Download from [python.org](https://www.python.org/downloads/)

### 2. Create Virtual Environment

```cmd
python -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure

```cmd
copy .env.example .env
# Edit .env with your editor
```

### 4. Run

```cmd
python main.py
```

## Test Your Bot

### 1. Find Your Bot

Search for your bot name in Telegram (or use the `/start` command link from @BotFather)

### 2. Try Commands

```
/start              # Initialize bot
/help               # Show help
/summarize          # Start summarization
[paste YouTube URL] # Send a video to summarize
/ask                # Ask a question about the video
```

### Example Interaction

```
You: /summarize
Bot: 📹 Please share a YouTube URL or video ID

You: https://youtube.com/watch?v=dQw4w9WgXcQ
Bot: ⏳ Fetching transcript...
Bot: [5-10 seconds...]
Bot: ✅ 
📺 Never Gonna Give You Up

🔑 Key Points:
1. Point 1...
2. Point 2...
...

You: /ask
Bot: ❓ Ask your question

You: What is the main topic?
Bot: 💬 [Answer based on video transcript]
```

## Troubleshooting

### Bot doesn't respond to /start

**Problem**: Bot not polling for updates

**Solution**:
1. Check bot token in `.env` is correct
2. Verify token with @BotFather
3. Check logs: `LOG_LEVEL=DEBUG` in `.env`

### "LLM API error"

**Problem**: Can't reach LLM

**Solution**:
```bash
# Check LLM is running
curl http://localhost:8000/health

# If using Ollama
ollama serve  # Start ollama
ollama pull openclaw  # Pull model

# If custom endpoint, update .env:
OPENCLAW_API_URL=https://your-endpoint.com
```

### "Failed to fetch transcript"

**Problem**: Video doesn't have transcript

**Solution**:
- Video must be public
- Try a recent video (older videos may not have auto-generated transcripts)
- Ensure video isn't restricted

### Python/Package Errors

**Solution**:
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check Python version
python --version  # Should be 3.10+

# Clear cache
pip cache purge
```

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Check [DEVELOPMENT.md](DEVELOPMENT.md) for development guidelines
- Run tests: `pytest tests/ -v`
- Explore the code structure

## Configuration Tips

### Restrict to Specific Users

```env
# Get your Telegram user ID
# Then add to .env:
ALLOWED_USER_IDS=123456789,987654321
```

### Change Language

Default is English. To change:

```python
# In session, user can /language to switch
# Or set in code for bot responses
```

### Adjust Timeouts

```env
# For slow internet:
OPENCLAW_TIMEOUT=120

# For quick responses:
OPENCLAW_TIMEOUT=30
```

### Enable Detailed Logging

```env
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

Then check output:
```bash
python main.py 2>&1 | tee bot.log
```

## Common Commands Reference

| Command | What it does |
|---------|------------|
| `/start` | Initialize session |
| `/summarize` | Load and summarize a video |
| `/ask` | Ask questions about loaded video |
| `/language` | Change language (English/Hindi) |
| `/help` | Show commands and usage |

## Tips for Best Results

1. **Use high-quality videos**: Clearer audio = better transcripts
2. **Load one video at a time**: Use `/summarize` for a new video
3. **Ask specific questions**: General questions work better
4. **Keep questions concise**: Under 100 characters is ideal
5. **Reference timestamps**: You can ask "What happens at 5:30?"

## Performance Notes

- First request takes 5-10 seconds (LLM startup)
- Subsequent requests are faster
- Long videos (2+ hours) are chunked automatically
- Chat history keeps last 50 exchanges

## Get Support

If you encounter issues:

1. Check logs: `LOG_LEVEL=DEBUG` and run bot
2. Verify prerequisites are installed
3. Test components individually:
   ```python
   python -c "from transcript import TranscriptManager; m = TranscriptManager()"
   ```
4. Check internet connection
5. Review error messages carefully

## Advanced Features

Once comfortable, explore:

- Multi-language support in code
- Session persistence with database
- Video metadata caching
- Webhook instead of polling for load balancing
- Custom LLM prompt engineering

See [DEVELOPMENT.md](DEVELOPMENT.md) for details.

---

**Enjoy summarizing videos efficiently!** 🎬
