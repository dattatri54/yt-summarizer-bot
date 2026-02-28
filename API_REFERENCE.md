# API Reference

Complete API documentation for Telegram YouTube Summarizer Bot modules.

## Table of Contents

1. [config.py](#configpy)
2. [utils.py](#utilspy)
3. [transcript.py](#transcriptpy)
4. [llm.py](#llmpy)
5. [summarizer.py](#summarizerpy)
6. [session.py](#sessionpy)
7. [bot.py](#botpy)

---

## config.py

Configuration management and environment variable loading.

### Settings Class

Global application settings loaded from environment variables.

```python
from config import settings, setup_logging

# Access settings
print(settings.TELEGRAM_BOT_TOKEN)
print(settings.OPENCLAW_API_URL)
print(settings.SESSION_TIMEOUT)

# Check environment
if settings.is_production:
    # Production-specific code
    pass

if settings.is_development:
    # Development-specific code
    pass
```

**Properties:**
- `TELEGRAM_BOT_TOKEN: str` - Telegram bot token (required)
- `OPENCLAW_API_URL: str` - LLM API URL (default: http://localhost:8000)
- `OPENCLAW_MODEL: str` - Model name (default: openclaw)
- `ENVIRONMENT: str` - Environment (development/production)
- `LOG_LEVEL: str` - Logging level
- `MAX_TRANSCRIPT_WORDS: int` - Max words before chunking (default: 20000)
- `CHUNK_SIZE: int` - Words per chunk (default: 3000)
- `SESSION_TIMEOUT: int` - Session timeout in seconds (default: 3600)
- `LLM_TIMEOUT: int` - LLM request timeout (default: 60)
- `LLM_MAX_TOKENS: int` - Max LLM response tokens (default: 2048)
- `SUPPORTED_LANGUAGES: List[str]` - Available languages
- `ALLOWED_USER_IDS: Optional[List[int]]` - Whitelisted user IDs

**Methods:**
- `is_production: bool` - Check if production environment
- `is_development: bool` - Check if development environment

**Functions:**
- `setup_logging()` - Configure logging based on settings

---

## utils.py

Utility functions for text processing and URL handling.

### extract_youtube_video_id

Extract video ID from various YouTube URL formats.

```python
from utils import extract_youtube_video_id

# Full URL
video_id = extract_youtube_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
# Returns: "dQw4w9WgXcQ"

# Short URL
video_id = extract_youtube_video_id("https://youtu.be/dQw4w9WgXcQ")
# Returns: "dQw4w9WgXcQ"

# Video ID directly
video_id = extract_youtube_video_id("dQw4w9WgXcQ")
# Returns: "dQw4w9WgXcQ"

# Invalid URL
video_id = extract_youtube_video_id("https://example.com")
# Returns: None
```

**Parameters:**
- `url: str` - YouTube URL or video ID

**Returns:**
- `Optional[str]` - Video ID or None if invalid

### chunk_text

Split text into chunks by word count.

```python
from utils import chunk_text

text = "word " * 10000  # 10,000 words
chunks = chunk_text(text, chunk_size=3000)
# Returns: List of 4 chunks with ~3000 words each
```

**Parameters:**
- `text: str` - Text to chunk
- `chunk_size: int` - Words per chunk (default: 3000)

**Returns:**
- `List[str]` - List of text chunks

### format_seconds_to_timestamp

Convert seconds to HH:MM:SS format.

```python
from utils import format_seconds_to_timestamp

timestamp = format_seconds_to_timestamp(125)
# Returns: "2:05"

timestamp = format_seconds_to_timestamp(3661)
# Returns: "1:01:01"
```

**Parameters:**
- `seconds: float` - Time in seconds

**Returns:**
- `str` - Formatted timestamp

### truncate_text

Truncate text to maximum length, respecting word boundaries.

```python
from utils import truncate_text

text = "x" * 200
truncated = truncate_text(text, max_length=100)
# Returns: Text truncated to ~100 chars with "..."
```

**Parameters:**
- `text: str` - Text to truncate
- `max_length: int` - Maximum length (default: 4096)

**Returns:**
- `str` - Truncated text

### Other Utilities

```python
from utils import (
    word_count,                  # Count words in text
    format_summary_message,      # Format summary for Telegram
    escape_markdown,             # Escape Markdown special chars
    validate_language,           # Validate language support
)
```

---

## transcript.py

YouTube transcript fetching and processing.

### TranscriptManager

Manages YouTube transcript operations.

```python
from transcript import TranscriptManager

manager = TranscriptManager()

# Fetch transcript
try:
    transcript = manager.fetch_transcript("dQw4w9WgXcQ", language="en")
    # Returns: List of {"text": "...", "start": 0.5, "duration": 2.1}
except TranscriptFetchError as e:
    print(f"Error: {e}")

# Process complete pipeline
result = manager.process_transcript("dQw4w9WgXcQ")
# Returns: {
#     "video_id": "...",
#     "raw_transcript": [...],
#     "formatted_text": "...",
#     "word_count": 5000,
#     "needs_chunking": False,
#     "chunks": [],
#     "chunk_count": 0,
#     "language_code": "en"
# }
```

**Methods:**

#### fetch_transcript

```python
transcript = manager.fetch_transcript(
    video_id: str,
    language: str = "en"
) -> List[Dict]
```

Fetches raw transcript data. Raises `TranscriptFetchError` on failure.

#### get_available_languages

```python
languages = manager.get_available_languages(video_id: str) -> List[Dict]
# Returns: [
#     {"language": "English", "language_code": "en", "is_generated": False},
#     {"language": "Spanish", "language_code": "es", "is_generated": True}
# ]
```

#### format_transcript_text

```python
text = manager.format_transcript_text(transcript: List[Dict]) -> str
# Returns: Plain text joining all entries
```

#### get_transcript_with_timestamps

```python
text = manager.get_transcript_with_timestamps(transcript: List[Dict]) -> str
# Returns: "[0:00] Text... [0:05] More text..."
```

#### process_transcript

```python
result = manager.process_transcript(video_id: str, language: str = "en") -> Dict
# Complete processing pipeline with chunking
```

### Exceptions

```python
from transcript import TranscriptFetchError

try:
    transcript = manager.fetch_transcript(video_id)
except TranscriptFetchError as e:
    # Handle transcript fetch errors
    pass
```

---

## llm.py

OpenClaw LLM integration.

### OpenClawClient

REST API client for OpenClaw.

```python
from llm import OpenClawClient

# Create client with custom settings
client = OpenClawClient(
    api_url="http://localhost:8000",
    model="openclaw",
    timeout=60
)

# Generate text
response = client.generate_text(
    prompt="Summarize this: ...",
    max_tokens=2048,
    temperature=0.7
)

# Check health
if client.check_health():
    print("LLM is available")
```

**Methods:**

#### generate_text

```python
response = client.generate_text(
    prompt: str,
    max_tokens: int = None,
    temperature: float = 0.7
) -> str
```

Generate text using LLM. Raises `LLMError` on failure.

#### check_health

```python
is_healthy = client.check_health() -> bool
```

Check if LLM API is available.

#### _make_request (Internal)

```python
response = client._make_request(
    endpoint: str,
    params: Dict,
    method: str = "POST"
) -> Dict
```

### SummarizationPrompt

Static helper methods for generating prompts.

```python
from llm import SummarizationPrompt

# Create summary prompt
prompt = SummarizationPrompt.create_summary_prompt(
    transcript="...",
    language="English"  # or "Hindi"
)

# Create Q&A prompt
prompt = SummarizationPrompt.create_qa_prompt(
    transcript="...",
    question="What is the main topic?",
    language="English"
)
```

### Exceptions

```python
from llm import LLMError

try:
    response = client.generate_text(prompt)
except LLMError as e:
    # Handle LLM errors
    pass
```

---

## summarizer.py

Summarization and Q&A logic.

### SummarizerManager

Orchestrates summarization and Q&A operations.

```python
from summarizer import SummarizerManager
from llm import OpenClawClient

# Create manager
llm_client = OpenClawClient()
manager = SummarizerManager(llm_client)

# Generate summary
summary = manager.summarize_video(
    transcript="...",
    language="English"  # or "Hindi"
)

# Answer question
answer = manager.answer_question(
    transcript="...",
    question="What is the main topic?",
    language="English"
)

# Answer with context
answer = manager.answer_question_with_context(
    transcript="...",
    question="Any other points?",
    chat_history=[
        {"question": "What is about?", "answer": "It's about..."}
    ],
    language="English"
)
```

**Methods:**

#### summarize_video

```python
summary = manager.summarize_video(
    transcript: str,
    language: str = "English"
) -> Summary
```

Returns `Summary` object with structured data. Raises `SummarizationError` on failure.

#### answer_question

```python
answer = manager.answer_question(
    transcript: str,
    question: str,
    language: str = "English"
) -> str
```

Returns answer text grounded in transcript.

#### answer_question_with_context

```python
answer = manager.answer_question_with_context(
    transcript: str,
    question: str,
    chat_history: Optional[List[Dict]] = None,
    language: str = "English"
) -> str
```

### Summary Class

```python
class Summary:
    title: str
    key_points: List[str]  # 5 points
    timestamps: List[Dict]  # [{"time": "0:00", "description": "..."}]
    core_takeaway: str
    
    def to_dict(self) -> Dict:
        # Convert to dictionary
        pass
```

### Exceptions

```python
from summarizer import SummarizationError

try:
    summary = manager.summarize_video(transcript)
except SummarizationError as e:
    # Handle summarization errors
    pass
```

---

## session.py

User session management.

### UserPreferences

User settings and preferences.

```python
from session import UserPreferences

prefs = UserPreferences(
    language="Hindi",
    enable_timestamps=True
)

# Convert to/from dict
data = prefs.to_dict()
restored = UserPreferences.from_dict(data)
```

**Attributes:**
- `language: str` - Preferred language (default: "English")
- `enable_timestamps: bool` - Show timestamps in summaries

### UserSession

Individual user session with chat history.

```python
from session import UserSession

# Create session
session = UserSession(
    user_id=123456,
    username="testuser"
)

# Load video
session.current_video_id = "dQw4w9WgXcQ"
session.transcript_data = {...}
session.summary = {...}

# Add to chat history
session.add_to_history(
    question="What is this about?",
    answer="It's about..."
)

# Get recent history
recent = session.get_recent_history(limit=5)

# Check expiration
if session.is_expired(timeout_seconds=3600):
    # Clean up
    pass

# Clear video session
session.clear_video_session()
```

**Methods:**
- `is_expired(timeout_seconds: int) -> bool`
- `update_activity() -> None`
- `clear_video_session() -> None`
- `add_to_history(question: str, answer: str) -> None`
- `get_recent_history(limit: int = 5) -> List[Dict]`
- `to_dict() -> Dict`
- `from_dict(data: Dict) -> UserSession` (classmethod)

### SessionManager

Manages all user sessions.

```python
from session import SessionManager

# Create manager
manager = SessionManager(timeout_seconds=3600)

# Create session
session = manager.create_session(
    user_id=123456,
    username="testuser"
)

# Get or create session
session = manager.get_session(user_id=123456)

# Set language
manager.set_user_language(user_id=123456, language="Hindi")

# Get language
language = manager.get_user_language(user_id=123456)

# Delete session
manager.delete_session(user_id=123456)

# Cleanup expired
cleaned = manager.cleanup_expired_sessions()

# Get stats
stats = manager.get_session_stats()
# Returns: {
#     "total_active": 10,
#     "with_video_loaded": 3,
#     "avg_chat_history_size": 5
# }
```

**Methods:**
- `create_session(user_id: int, username: str) -> UserSession`
- `get_session(user_id: int) -> Optional[UserSession]`
- `delete_session(user_id: int) -> bool`
- `cleanup_expired_sessions() -> int`
- `get_all_active_sessions() -> List[UserSession]`
- `get_session_stats() -> Dict`
- `set_user_language(user_id: int, language: str) -> bool`
- `get_user_language(user_id: int) -> str`

---

## bot.py

Telegram bot implementation.

### YoutubeSummarizerBot

Main bot class.

```python
from bot import YoutubeSummarizerBot

# Create bot
bot = YoutubeSummarizerBot()

# Create application
app = bot.create_app()

# Run (async)
import asyncio
asyncio.run(app.run_polling())
```

**Attributes:**
- `session_manager: SessionManager`
- `transcript_manager: TranscriptManager`
- `summarizer: SummarizerManager`
- `llm_client: OpenClawClient`

**Command Handlers:**

#### /start
Initialize session and show welcome.

```python
async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE)
```

#### /summarize
Start video summarization workflow.

```python
async def summarize_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int
```

#### /ask
Ask questions about loaded video.

```python
async def ask_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int
```

#### /language
Switch language preference.

```python
async def language_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE)
```

#### /help
Show help message.

```python
async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE)
```

**Conversation States:**
- `WAITING_FOR_URL` - Waiting for YouTube URL after /summarize
- `WAITING_FOR_QUESTION` - Waiting for question after /ask

**Methods:**

#### create_app

```python
app = bot.create_app() -> Application
```

Create and configure Telegram Application with all handlers.

---

## Conversation Flow

### Summarization Flow

```
User: /summarize
Bot: WAITING_FOR_URL state

User: YouTube URL
Bot: Fetches transcript
Bot: Generates summary
Bot: END conversation

Returns to normal state awaiting commands
```

### Q&A Flow

```
User: /ask
Bot: WAITING_FOR_QUESTION state

User: Question
Bot: Generates answer
Bot: END conversation

Returns to normal state awaiting commands
```

---

## Common Usage Patterns

### Processing a Video

```python
from transcript import TranscriptManager
from summarizer import SummarizerManager
from llm import OpenClawClient

# Initialize
transcript_mgr = TranscriptManager()
llm_client = OpenClawClient()
summarizer = SummarizerManager(llm_client)

# Fetch and process
transcript_data = transcript_mgr.process_transcript("dQw4w9WgXcQ")
transcript_text = transcript_data["formatted_text"]

# Generate summary
summary = summarizer.summarize_video(transcript_text)
print(f"Title: {summary.title}")
print(f"Points: {summary.key_points}")
```

### Creating a Session

```python
from session import SessionManager

manager = SessionManager()
session = manager.create_session(user_id=123, username="testuser")

# Load video
session.current_video_id = "abc123"

# Add to history
session.add_to_history("What is it?", "It's about...")

# Get user language
language = session.preferences.language
```

### Error Handling

```python
from transcript import TranscriptFetchError
from summarizer import SummarizationError
from llm import LLMError

try:
    transcript = transcript_manager.fetch_transcript(video_id)
except TranscriptFetchError as e:
    print(f"Transcript error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

---

## Type Hints Reference

```python
from typing import Optional, List, Dict
from telegram import Update
from telegram.ext import ContextTypes

# Common type patterns
user_id: int
username: str
video_id: Optional[str]
transcript: List[Dict]  # [{"text": "...", "start": 0.5, "duration": 2.1}]
summary_data: Dict[str, any]
chat_history: List[Dict]  # [{"question": "...", "answer": "..."}]

# Async handlers
async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Optional[int]:
    # Returns conversation state or None
    pass
```

---

For more information, see:
- README.md - Feature overview
- DEVELOPMENT.md - Development guidelines
- QUICKSTART.md - Quick start guide
