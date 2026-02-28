"""Test utilities module."""

import pytest
from utils import (
    extract_youtube_video_id,
    chunk_text,
    format_seconds_to_timestamp,
    truncate_text,
    word_count,
)


class TestYoutubeExtraction:
    """Tests for YouTube URL extraction."""

    def test_extract_video_id_from_full_url(self):
        """Test extracting video ID from full YouTube URL."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert extract_youtube_video_id(url) == "dQw4w9WgXcQ"

    def test_extract_video_id_from_short_url(self):
        """Test extracting video ID from short YouTube URL."""
        url = "https://youtu.be/dQw4w9WgXcQ"
        assert extract_youtube_video_id(url) == "dQw4w9WgXcQ"

    def test_extract_video_id_direct(self):
        """Test when input is already a video ID."""
        video_id = "dQw4w9WgXcQ"
        assert extract_youtube_video_id(video_id) == video_id

    def test_extract_video_id_invalid_url(self):
        """Test with invalid URL."""
        url = "https://example.com"
        assert extract_youtube_video_id(url) is None

    def test_extract_video_id_with_timestamp(self):
        """Test extracting video ID from URL with timestamp."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s"
        assert extract_youtube_video_id(url) == "dQw4w9WgXcQ"


class TestTextProcessing:
    """Tests for text processing utilities."""

    def test_chunk_text_basic(self):
        """Test basic text chunking."""
        text = " ".join(["word"] * 100)
        chunks = chunk_text(text, chunk_size=30)
        assert len(chunks) == 4  # 100 words / 30 words per chunk
        assert all(len(chunk.split()) <= 30 for chunk in chunks)

    def test_chunk_text_small_text(self):
        """Test chunking when text is smaller than chunk size."""
        text = "Small text"
        chunks = chunk_text(text, chunk_size=100)
        assert len(chunks) == 1
        assert chunks[0] == text

    def test_format_timestamp(self):
        """Test timestamp formatting."""
        assert format_seconds_to_timestamp(65) == "1:05"
        assert format_seconds_to_timestamp(3661) == "1:01:01"
        assert format_seconds_to_timestamp(45) == "0:45"

    def test_truncate_text_within_limit(self):
        """Test truncation when text is within limit."""
        text = "Short text"
        result = truncate_text(text, max_length=100)
        assert result == text

    def test_truncate_text_exceeds_limit(self):
        """Test truncation when text exceeds limit."""
        text = "x" * 200
        result = truncate_text(text, max_length=100)
        assert len(result) <= 100
        assert result.endswith("...")

    def test_word_count(self):
        """Test word counting."""
        text = "One two three four five"
        assert word_count(text) == 5

    def test_word_count_empty(self):
        """Test word count for empty string."""
        assert word_count("") == 1  # Single empty word


class TestMessageFormatting:
    """Tests for message formatting."""

    def test_summary_formatting(self):
        """Test summary message formatting."""
        from utils import format_summary_message

        title = "Test Video"
        points = ["Point 1", "Point 2", "Point 3", "Point 4", "Point 5"]
        timestamps = [("0:00", "Intro"), ("5:30", "Main topic")]
        takeaway = "Key message"

        message = format_summary_message(title, points, timestamps, takeaway)

        assert title in message
        assert "Point 1" in message
        assert "Intro" in message
        assert len(message) <= 4096  # Telegram message limit


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
