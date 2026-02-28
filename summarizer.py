"""
Video summarization and Q&A module.
Uses LLM to generate structured summaries and answer questions based on transcripts.
"""

import logging
import json
from typing import List, Optional

from llm import OpenClawClient, SummarizationPrompt, LLMError

logger = logging.getLogger(__name__)


class SummarizationError(Exception):
    """Raised when summarization fails."""
    pass


class Summary:
    """Represents a video summary."""

    def __init__(
        self,
        title: str,
        key_points: List[str],
        timestamps: List[dict],
        core_takeaway: str,
    ):
        self.title = title
        self.key_points = key_points
        self.timestamps = timestamps
        self.core_takeaway = core_takeaway

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "key_points": self.key_points,
            "timestamps": self.timestamps,
            "core_takeaway": self.core_takeaway,
        }

    def __repr__(self) -> str:
        return f"Summary(title={self.title}, points={len(self.key_points)})"


class SummarizerManager:
    """Manages video summarization and Q&A."""

    def __init__(self, llm_client: Optional[OpenClawClient] = None):
        self.llm_client = llm_client or OpenClawClient()

    # -------------------------
    # JSON Parsing Logic
    # -------------------------

    def _parse_summary_response(self, response: str) -> dict:
        """
        Parse LLM response and extract structured JSON.
        """
        try:
            # Try direct JSON load first
            try:
                data = json.loads(response)
            except:
                # Extract JSON block manually
                start = response.find("{")
                end = response.rfind("}") + 1
                if start == -1 or end == -1:
                    raise ValueError("No JSON found in response")
                json_str = response[start:end]
                data = json.loads(json_str)

            required_fields = {"title", "key_points", "timestamps", "core_takeaway"}

            if not required_fields.issubset(set(data.keys())):
                logger.warning("Missing required fields, using fallback parser")
                return self._fallback_parse_summary(response)

            # Clean and limit fields
            data["key_points"] = [
                str(p).strip() for p in data.get("key_points", [])
            ][:5]

            data["timestamps"] = data.get("timestamps", [])[:2]

            return data

        except Exception as e:
            logger.warning(f"JSON parsing failed: {e}")
            return self._fallback_parse_summary(response)

    def _fallback_parse_summary(self, response: str) -> dict:
        """
        Fallback parsing when JSON extraction fails.
        """
        return {
            "title": "Video Summary",
            "key_points": [
                "Structured parsing failed",
                "Displaying raw summary instead",
                response[:150] if response else "No content available",
                "...",
                "Please try again if needed",
            ],
            "timestamps": [{"time": "0:00", "description": "Video start"}],
            "core_takeaway": response[:300] if response else "Summary unavailable",
        }

    # -------------------------
    # Summarization
    # -------------------------

    def summarize_video(
        self, transcript: str, language: str = "English"
    ) -> Summary:
        """
        Generate summary from transcript.
        """
        try:
            logger.info(f"Starting summarization (language: {language})")

            prompt = SummarizationPrompt.create_summary_prompt(
                transcript, language
            )

            response = self.llm_client.generate_text(prompt)

            summary_data = self._parse_summary_response(response)

            summary = Summary(
                title=summary_data.get("title", "Video Summary"),
                key_points=summary_data.get("key_points", []),
                timestamps=summary_data.get("timestamps", []),
                core_takeaway=summary_data.get("core_takeaway", ""),
            )

            logger.info(
                f"Successfully created summary with {len(summary.key_points)} points"
            )

            return summary

        except LLMError as e:
            logger.error(f"LLM error: {e}")
            raise SummarizationError(str(e))
        except Exception as e:
            logger.error(f"Unexpected summarization error: {e}")
            raise SummarizationError(str(e))

    # -------------------------
    # Q&A
    # -------------------------

    def answer_question(
        self, transcript: str, question: str, language: str = "English"
    ) -> str:
        """
        Answer a question based on transcript.
        """
        try:
            logger.info(f"Answering question: {question[:80]}")

            prompt = SummarizationPrompt.create_qa_prompt(
                transcript, question, language
            )

            answer = self.llm_client.generate_text(prompt)

            return answer.strip()

        except LLMError as e:
            logger.error(f"LLM error during Q&A: {e}")
            raise SummarizationError(str(e))
        except Exception as e:
            logger.error(f"Unexpected Q&A error: {e}")
            raise SummarizationError(str(e))

    def answer_question_with_context(
        self,
        transcript: str,
        question: str,
        chat_history: Optional[List[dict]] = None,
        language: str = "English",
    ) -> str:
        """
        Answer question with previous conversation context.
        """
        context = ""

        if chat_history:
            recent = chat_history[-3:]
            context = "\n\nPrevious context:\n"
            for exchange in recent:
                context += (
                    f"Q: {exchange.get('question', '')}\n"
                    f"A: {exchange.get('answer', '')}\n"
                )

        enhanced_question = (
            f"{context}\nNow answer this question:\n{question}"
            if context
            else question
        )

        return self.answer_question(transcript, enhanced_question, language)