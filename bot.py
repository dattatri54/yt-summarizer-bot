"""
Telegram Bot setup and command handlers.
Core bot logic for processing user requests and managing interactions.
"""

import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)
from telegram.constants import ParseMode

from config import settings
from session import SessionManager
from transcript import TranscriptManager, TranscriptFetchError
from summarizer import SummarizerManager, SummarizationError
from llm import OpenClawClient
from utils import extract_youtube_video_id, format_summary_message

logger = logging.getLogger(__name__)

WAITING_FOR_URL, WAITING_FOR_QUESTION = range(2)


class YoutubeSummarizerBot:
    def __init__(self):
        self.session_manager = SessionManager(settings.SESSION_TIMEOUT)
        self.transcript_manager = TranscriptManager()
        self.llm_client = OpenClawClient()
        self.summarizer = SummarizerManager(self.llm_client)

        logger.info("YoutubeSummarizerBot initialized")

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🎬 Send a YouTube link to summarize.\nUse /summarize to begin."
        )

    async def summarize_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("📹 Send YouTube URL or Video ID:")
        return WAITING_FOR_URL

    async def handle_url(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_input = update.message.text.strip()

        video_id = extract_youtube_video_id(user_input)
        if not video_id:
            await update.message.reply_text("❌ Invalid YouTube link.")
            return ConversationHandler.END

        await update.message.reply_text("⏳ Fetching transcript...")

        try:
            # ✅ FIXED: Use correct method
            transcript_text = self.transcript_manager.fetch_transcript(video_id)

            await update.message.reply_text("🤖 Generating summary...")

            summary = self.summarizer.summarize_video(transcript_text)

            summary_message = format_summary_message(
                summary.title,
                summary.key_points,
                [
                    (ts.get("time", "0:00"), ts.get("description", ""))
                    for ts in summary.timestamps
                ],
                summary.core_takeaway,
            )

            await update.message.reply_text(
                summary_message,
                parse_mode=ParseMode.MARKDOWN,
            )

        except TranscriptFetchError as e:
            await update.message.reply_text(f"❌ Transcript error: {e}")

        except SummarizationError as e:
            await update.message.reply_text(f"❌ Summarization error: {e}")

        except Exception as e:
            logger.error(e, exc_info=True)
            await update.message.reply_text("❌ Unexpected error occurred.")

        return ConversationHandler.END

    def create_app(self) -> Application:
        app = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

        summarize_conv = ConversationHandler(
            entry_points=[CommandHandler("summarize", self.summarize_command)],
            states={
                WAITING_FOR_URL: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_url)
                ]
            },
            fallbacks=[],
        )

        app.add_handler(CommandHandler("start", self.start))
        app.add_handler(summarize_conv)

        return app