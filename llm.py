"""
LLM integration module for Ollama via REST API.
Handles communication with local LLM for summarization and Q&A.
"""

import logging
import httpx
from typing import Optional
from config import settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when LLM request fails."""
    pass


class OpenClawClient:
    """Client for communicating with Ollama LLM via REST API."""

    def __init__(self, api_url: str = None, model: str = None, timeout: int = None):
        self.api_url = (api_url or settings.OPENCLAW_API_URL).rstrip("/")
        self.model = model or settings.OPENCLAW_MODEL
        self.timeout = timeout or settings.LLM_TIMEOUT
        self.client = httpx.Client(timeout=self.timeout)

        logger.info(f"Ollama Client initialized | Model: {self.model} | URL: {self.api_url}")

    def __del__(self):
        try:
            self.client.close()
        except Exception:
            pass

    # ==============================
    # TEXT GENERATION
    # ==============================
    def generate_text(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> str:
        """
        Generate text using Ollama.
        """

        try:
            logger.info(f"Generating text | Prompt length: {len(prompt)}")

            url = f"{self.api_url}/api/generate"

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                },
            }

            response = self.client.post(url, json=payload)
            response.raise_for_status()

            data = response.json()

            if "response" not in data:
                raise LLMError("Invalid response format from Ollama")

            output = data["response"].strip()

            if not output:
                raise LLMError("Ollama returned empty response")

            logger.info(f"LLM generated {len(output)} characters")
            return output

        except httpx.HTTPError as e:
            logger.error(f"HTTP error calling Ollama: {e}")
            raise LLMError(f"HTTP error calling Ollama API: {str(e)}")

        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            raise LLMError(f"Text generation failed: {str(e)}")

    # ==============================
    # HEALTH CHECK
    # ==============================
    def check_health(self) -> bool:
        """Check if Ollama server is reachable."""
        try:
            url = f"{self.api_url}/api/tags"
            response = self.client.get(url)
            response.raise_for_status()
            logger.info("Ollama health check passed")
            return True
        except Exception as e:
            logger.warning(f"Ollama health check failed: {e}")
            return False


# ==========================================
# PROMPT HELPERS
# ==========================================

class SummarizationPrompt:
    """Helper class for generating summarization prompts."""

    @staticmethod
    def create_summary_prompt(transcript: str, language: str = "English") -> str:

        lang_instruction = (
            "Respond in Hindi."
            if language == "Hindi"
            else "Respond in English."
        )

        return f"""
You are a professional YouTube video summarizer.

Based on the transcript below, generate a structured summary.

TRANSCRIPT:
{transcript}

Provide:

1. Video Title or Main Topic
2. Five key points (as an array)
3. Two important timestamps with short descriptions
4. Core takeaway (1–2 sentences)

Return STRICTLY valid JSON with keys:
title, key_points, timestamps, core_takeaway

Example format:

{{
  "title": "...",
  "key_points": ["point1", "point2", "point3", "point4", "point5"],
  "timestamps": [
    {{"time": "0:00", "description": "..."}},
    {{"time": "5:20", "description": "..."}}
  ],
  "core_takeaway": "..."
}}

{lang_instruction}
"""

    @staticmethod
    def create_qa_prompt(
        transcript: str,
        question: str,
        language: str = "English"
    ) -> str:

        lang_instruction = (
            "Respond in Hindi."
            if language == "Hindi"
            else "Respond in English."
        )

        return f"""
You are answering questions strictly based on a YouTube transcript.

If the answer is not present in the transcript,
respond EXACTLY with:
"This topic is not covered in the video."

TRANSCRIPT:
{transcript}

QUESTION:
{question}

{lang_instruction}

Answer:
"""