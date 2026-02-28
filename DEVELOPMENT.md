# Development Guidelines

This document outlines best practices and guidelines for developing the Telegram YouTube Summarizer Bot.

## Code Style

### Python Style Guide
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints for all function parameters and returns
- Write descriptive docstrings for all modules, classes, and functions
- Keep lines under 100 characters

### Formatting Tools

```bash
# Format code with black
black *.py tests/

# Check style with flake8
flake8 *.py tests/ --max-line-length=100

# Sort imports with isort
isort *.py tests/

# Type checking with mypy
mypy *.py --ignore-missing-imports
```

## Module Responsibilities

### config.py
- Load and validate environment variables
- Provide global settings instance
- Setup logging configuration
- Never change settings after initialization

### utils.py
- Pure utility functions without side effects
- URL parsing and validation
- Text processing and formatting
- No business logic

### transcript.py
- YouTube transcript fetching
- Transcript processing and cleaning
- Transcript validation
- Error handling for fetch failures

### llm.py
- OpenClaw API communication
- Prompt template generation
- LLM health checks
- Request/response handling

### summarizer.py
- Orchestration of summarization process
- Response parsing from LLM
- Q&A logic with context
- Business logic for summaries

### session.py
- User session lifecycle management
- Chat history storage
- User preferences
- Session expiration

### bot.py
- Telegram update handlers
- Command processing
- Conversation state management
- Error handling for user-facing operations

### main.py
- Application entry point
- Initialization and startup
- Graceful shutdown

## Error Handling

### Custom Exceptions
Create specific exceptions for different error scenarios:

```python
# Good
class TranscriptFetchError(Exception):
    """Raised when transcript cannot be fetched."""
    pass

# Bad - too generic
class Error(Exception):
    pass
```

### Error Handling Pattern
```python
try:
    result = risky_operation()
except SpecificError as e:
    logger.error(f"Specific error: {e}")
    raise CustomError(f"User-friendly message: {str(e)}")
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    raise
```

### User-Facing Errors
Always provide clear, actionable error messages:

```python
# Good
"❌ Invalid YouTube URL. Supported formats: https://youtube.com/watch?v=VIDEO_ID"

# Bad
"Error: Invalid input"
```

## Logging

### Logging Levels
- **DEBUG**: Detailed information for debugging (function calls, parameters)
- **INFO**: General informational messages (user actions, milestones)
- **WARNING**: Warning messages (unusual but non-critical events)
- **ERROR**: Error messages (operation failures, exceptions)

### Logging Examples
```python
import logging

logger = logging.getLogger(__name__)

# DEBUG - internal flow
logger.debug(f"Processing video {video_id} for user {user_id}")

# INFO - user actions
logger.info(f"User {user_id} summarized video {video_id}")

# WARNING - unusual events
logger.warning(f"LLM response missing field: {field_name}")

# ERROR - failures
logger.error(f"Failed to fetch transcript: {error}", exc_info=True)
```

## Testing

### Test Organization
```
tests/
├── __init__.py
├── test_config.py      # Configuration tests
├── test_utils.py       # Utility function tests
├── test_session.py     # Session management tests
├── test_transcript.py  # Transcript fetching tests
├── test_llm.py         # LLM integration tests
├── test_summarizer.py  # Summarization tests
└── test_bot.py         # Bot handler tests
```

### Writing Tests
```python
import pytest

class TestFeatureName:
    """Test cases for feature."""

    def test_happy_path(self):
        """Test normal operation."""
        result = function_under_test()
        assert result == expected_value

    def test_error_handling(self):
        """Test error scenarios."""
        with pytest.raises(CustomError):
            function_that_raises()

    def test_edge_cases(self):
        """Test boundary conditions."""
        result = function_under_test(edge_case_input)
        assert result is not None
```

### Running Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_utils.py -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test class
pytest tests/test_utils.py::TestYoutubeExtraction -v

# Run with markers
pytest tests/ -m "not slow" -v
```

## Adding New Features

### Checklist
1. **Design**: Think about module responsibilities and dependencies
2. **Implementation**: Write code following style guidelines
3. **Documentation**: Add docstrings and type hints
4. **Testing**: Write tests for new functionality
5. **Integration**: Update existing modules if needed
6. **Logging**: Add appropriate logging statements
7. **Error Handling**: Add specific error cases
8. **Review**: Run code quality checks

### Example: Adding New Command

```python
# 1. Add handler in bot.py
async def new_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /newcommand."""
    user_id = update.effective_user.id
    session = self.session_manager.get_session(user_id)
    
    try:
        result = await self._process_new_feature(session)
        await update.message.reply_text(f"✅ {result}")
        logger.info(f"User {user_id} used new command")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")
        logger.error(f"Error in new command: {e}", exc_info=True)

# 2. Register in create_app()
app.add_handler(CommandHandler("newcommand", self.new_command))

# 3. Add tests
def test_new_command():
    """Test new command."""
    # Implementation
    pass
```

## Performance Considerations

### Long Running Operations
- Use async/await for I/O operations
- Handle timeouts gracefully
- Log operation duration for monitoring
- Consider chunking for large data

### Memory Management
- Clear large objects when done
- Limit session history size
- Clean up expired sessions regularly
- Don't store unnecessary data

### Optimization Tips
```python
# Cache repeated operations
transcript_cache = {}

# Use generators for large data
def process_large_file(file_path):
    for line in open(file_path):
        yield process_line(line)

# Async I/O operations
async def fetch_multiple(urls):
    tasks = [fetch(url) for url in urls]
    return await asyncio.gather(*tasks)
```

## Security Considerations

### Environment Variables
- Never commit `.env` with real tokens
- Use `.env.example` as template
- Rotate tokens regularly
- Log sensitive operations

### Input Validation
```python
# Validate user input
def process_user_input(data):
    if not isinstance(data, str):
        raise ValueError("Expected string")
    if len(data) > MAX_LENGTH:
        raise ValueError("Input too long")
    return data.strip()
```

### API Communication
- Validate API responses
- Handle timeouts
- Use HTTPS for production
- Implement rate limiting if needed

## Documentation

### Docstring Format
```python
def function_name(param1: str, param2: int) -> bool:
    """
    Brief description of function.

    Detailed description if needed, explaining the purpose
    and behavior of the function.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When input is invalid
        CustomError: When operation fails
    """
    # Implementation
    pass
```

### Adding Comments
```python
# Use comments for WHY, not WHAT
# Good: This handles the edge case where video has no transcript
if not transcript:
    return fallback_response()

# Bad: Check if transcript is empty
if not transcript:  # This is obvious from the code
    return fallback_response()
```

## Deployment

### Pre-deployment Checklist
- [ ] All tests pass
- [ ] Code quality checks pass (black, flake8, mypy)
- [ ] No hardcoded secrets
- [ ] Error handling is comprehensive
- [ ] Logging is appropriate
- [ ] Documentation is updated
- [ ] Performance is acceptable
- [ ] Security review passed

### Environment-Specific Settings
```python
# Development
ENVIRONMENT=development
LOG_LEVEL=DEBUG
ALLOWED_USER_IDS=  # Accept all users

# Production
ENVIRONMENT=production
LOG_LEVEL=INFO
ALLOWED_USER_IDS=123,456,789  # Restrict to specific users
OPENCLAW_API_URL=https://llm-api.production.com
```

## Troubleshooting During Development

### Common Issues

**Import Errors**
```bash
# Make sure __init__.py files exist in packages
touch package/__init__.py

# Ensure PYTHONPATH is set correctly
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

**Async Issues**
```python
# Use asyncio.run() for top-level async
asyncio.run(main())

# Use await in async functions
async def async_function():
    return await some_async_op()
```

**LLM Connection Issues**
```bash
# Test LLM endpoint
curl http://localhost:8000/health

# Check logs
docker logs openclaw-llm

# Restart LLM
docker restart openclaw-llm
```

## Resources

- [Python PEP 8 Style Guide](https://www.python.org/dev/peps/pep-0008/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [python-telegram-bot Documentation](https://python-telegram-bot.readthedocs.io/)
- [pytest Documentation](https://docs.pytest.org/)
- [AsyncIO Guide](https://docs.python.org/3/library/asyncio.html)

## Questions?

For questions or suggestions about development practices, please create an issue or discuss with the team.
