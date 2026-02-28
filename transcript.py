"""
Transcript fetching module.
Handles YouTube transcript extraction with automatic language fallback.
"""

import logging
from typing import Dict, List
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
)

logger = logging.getLogger(__name__)


class TranscriptFetchError(Exception):
    """Raised when transcript fetching fails."""
    pass


class TranscriptManager:
    """Handles transcript retrieval and formatting."""

    def process_transcript(self, video_id: str, preferred_language: str = "en") -> Dict:
        """
        Fetch and process transcript.

        Returns:
            {
                "formatted_text": str,
                "word_count": int,
                "needs_chunking": bool,
                "chunks": List[str]
            }
        """
        try:
            logger.info(f"Fetching transcript for video: {video_id}")

            # Try preferred language first
            try:
                transcript = YouTubeTranscriptApi.get_transcript(
                    video_id, languages=[preferred_language]
                )
                logger.info(f"Using transcript language: {preferred_language}")
            except NoTranscriptFound:
                # Fallback to any available transcript
                transcript = YouTubeTranscriptApi.get_transcript(video_id)
                logger.info("Using fallback transcript language")

            if not transcript:
                raise TranscriptFetchError("Transcript is empty.")

            # Combine transcript text
            full_text = " ".join([entry["text"] for entry in transcript])
            word_count = len(full_text.split())

            # Decide if chunking needed
            MAX_WORDS = 3000
            needs_chunking = word_count > MAX_WORDS

            chunks = []
            if needs_chunking:
                words = full_text.split()
                for i in range(0, len(words), MAX_WORDS):
                    chunk = " ".join(words[i:i + MAX_WORDS])
                    chunks.append(chunk)

            logger.info(f"Transcript fetched successfully ({word_count} words)")

            return {
                "formatted_text": full_text,
                "word_count": word_count,
                "needs_chunking": needs_chunking,
                "chunks": chunks,
            }

        except TranscriptsDisabled:
            raise TranscriptFetchError("Transcripts are disabled for this video.")
        except NoTranscriptFound:
            raise TranscriptFetchError(
                "No transcript found for this video in available languages."
            )
        except Exception as e:
            logger.error(f"Transcript error: {e}")
            raise TranscriptFetchError(str(e))
            