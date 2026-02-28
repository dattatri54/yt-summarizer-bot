"""
Utility functions for the Telegram YouTube Summarizer Bot.
Includes URL validation, text processing, and formatting helpers.
"""

import re
import logging
from typing import Optional, List
from urllib.parse import urlparse, parse_qs

logger = logging.getLogger(__name__)


def extract_youtube_video_id(url: str) -> Optional[str]:
    """
    Extract YouTube video ID from various URL formats.

    Args:
        url: YouTube URL (various formats supported)
            - https://www.youtube.com/watch?v=VIDEO_ID
            - https://youtu.be/VIDEO_ID
            - VIDEO_ID

    Returns:
        Video ID if valid, None otherwise
    """
    url = url.strip()

    # If it's already a video ID (11-character alphanumeric, dash, underscore)
    if re.match(r"^[A-Za-z0-9_-]{11}$", url):
        return url

    try:
        # Parse the URL
        parsed_url = urlparse(url)

        # Handle youtu.be short URLs
        if parsed_url.netloc in ["youtu.be", "www.youtu.be"]:
            return parsed_url.path[1:]  # Remove leading slash

        # Handle youtube.com URLs
        if parsed_url.netloc in ["youtube.com", "www.youtube.com"]:
            query_params = parse_qs(parsed_url.query)
            video_ids = query_params.get("v", [])
            if video_ids:
                return video_ids[0]

        # Handle youtube.com/shorts URLs
        if "shorts" in parsed_url.path:
            parts = parsed_url.path.split("/")
            if len(parts) > 2:
                return parts[2]

    except Exception as e:
        logger.warning(f"Failed to parse YouTube URL: {e}")

    return None


def chunk_text(text: str, chunk_size: int = 3000) -> List[str]:
    """
    Split text into chunks by word count.

    Args:
        text: Text to chunk
        chunk_size: Approximate number of words per chunk

    Returns:
        List of text chunks
    """
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i : i + chunk_size])
        chunks.append(chunk)

    return chunks


def format_seconds_to_timestamp(seconds: float) -> str:
    """
    Convert seconds to HH:MM:SS format.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted timestamp string
    """
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def truncate_text(text: str, max_length: int = 4096) -> str:
    """
    Truncate text to maximum length, preserving word boundaries.

    Args:
        text: Text to truncate
        max_length: Maximum length in characters

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    # Truncate and remove partial word at the end
    truncated = text[: max_length - 3]
    last_space = truncated.rfind(" ")

    if last_space > 0:
        truncated = truncated[:last_space]

    return truncated + "..."


def format_summary_message(
    title: str,
    key_points: List[str],
    timestamps: List[tuple],
    core_takeaway: str,
) -> str:
    """
    Format summary into a readable Telegram message.

    Args:
        title: Video title
        key_points: List of 5 key points
        timestamps: List of (timestamp, description) tuples
        core_takeaway: Core message/takeaway

    Returns:
        Formatted message string
    """
    message = f"📺 *{title}*\n\n"

    message += "🔑 *Key Points:*\n"
    for i, point in enumerate(key_points, 1):
        message += f"{i}. {point}\n"

    message += "\n⏱️ *Important Timestamps:*\n"
    for timestamp, description in timestamps:
        message += f"  {timestamp} - {description}\n"

    message += f"\n💡 *Core Takeaway:*\n{core_takeaway}\n"

    return truncate_text(message)


def escape_markdown(text: str) -> str:
    """
    Escape special Markdown characters for Telegram.

    Args:
        text: Text to escape

    Returns:
        Escaped text
    """
    special_chars = ["*", "_", "[", "]", "(", ")", "~", "`"]
    for char in special_chars:
        text = text.replace(char, f"\\{char}")
    return text


def validate_language(language: str, supported_languages: List[str]) -> bool:
    """
    Validate if language is supported.

    Args:
        language: Language to validate
        supported_languages: List of supported languages

    Returns:
        True if supported, False otherwise
    """
    return language in supported_languages


def word_count(text: str) -> int:
    """
    Count words in text.

    Args:
        text: Text to count

    Returns:
        Number of words
    """
    return len(text.split())
