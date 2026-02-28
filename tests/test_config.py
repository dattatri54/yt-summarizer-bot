"""Test configuration module."""

import os
import pytest
from config import Settings


class TestSettings:
    """Tests for configuration settings."""

    def test_settings_required_token(self):
        """Test that TELEGRAM_BOT_TOKEN is required."""
        # Save original env var
        original = os.environ.get("TELEGRAM_BOT_TOKEN")

        try:
            # Remove token
            if "TELEGRAM_BOT_TOKEN" in os.environ:
                del os.environ["TELEGRAM_BOT_TOKEN"]

            # Should raise ValueError
            with pytest.raises(ValueError):
                Settings()

        finally:
            # Restore
            if original:
                os.environ["TELEGRAM_BOT_TOKEN"] = original

    def test_settings_development_mode(self):
        """Test development mode detection."""
        os.environ["ENVIRONMENT"] = "development"
        settings = Settings()
        assert settings.is_development
        assert not settings.is_production

    def test_settings_production_mode(self):
        """Test production mode detection."""
        os.environ["ENVIRONMENT"] = "production"
        settings = Settings()
        assert settings.is_production
        assert not settings.is_development

    def test_settings_allowed_users(self):
        """Test parsing of allowed user IDs."""
        os.environ["ALLOWED_USER_IDS"] = "123,456,789"
        settings = Settings()
        assert settings.ALLOWED_USER_IDS == [123, 456, 789]

    def test_settings_default_values(self):
        """Test default configuration values."""
        settings = Settings()
        assert settings.MAX_TRANSCRIPT_WORDS == 20000
        assert settings.CHUNK_SIZE == 3000
        assert settings.SESSION_TIMEOUT == 3600
        assert settings.DEFAULT_LANGUAGE == "English"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
