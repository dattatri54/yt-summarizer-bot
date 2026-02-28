"""
Main entry point for Telegram YouTube Summarizer Bot.
"""

import logging
from config import settings, setup_logging
from bot import YoutubeSummarizerBot

logger = logging.getLogger(__name__)


def main():
    """Main entry point."""

    # Setup logging
    setup_logging()

    logger.info("=" * 60)
    logger.info("🚀 Starting Telegram YouTube Summarizer Bot")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Log Level: {settings.LOG_LEVEL}")
    logger.info(f"OpenClaw API: {settings.OPENCLAW_API_URL}")
    logger.info("=" * 60)

    # Initialize bot
    bot = YoutubeSummarizerBot()

    # Check LLM availability (optional)
    try:
        if not bot.llm_client.check_health():
            logger.warning(
                f"⚠️ LLM API not responding at {settings.OPENCLAW_API_URL}"
            )
            logger.info("Continuing anyway... bot will fail if LLM is needed.")
    except Exception:
        logger.warning("⚠️ Skipping LLM health check.")

    # Create application
    app = bot.create_app()

    logger.info("✅ Bot initialized and ready to accept updates")
    logger.info("Press Ctrl+C to stop the bot")

    # Start polling (THIS handles asyncio internally)
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()