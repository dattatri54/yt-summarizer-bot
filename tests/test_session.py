"""Test session management module."""

import pytest
import time
from session import UserSession, UserPreferences, SessionManager


class TestUserPreferences:
    """Tests for user preferences."""

    def test_create_preferences(self):
        """Test creating user preferences."""
        prefs = UserPreferences(language="Hindi", enable_timestamps=False)
        assert prefs.language == "Hindi"
        assert prefs.enable_timestamps is False

    def test_preferences_to_dict(self):
        """Test converting preferences to dictionary."""
        prefs = UserPreferences()
        data = prefs.to_dict()
        assert "language" in data
        assert "enable_timestamps" in data

    def test_preferences_from_dict(self):
        """Test creating preferences from dictionary."""
        data = {"language": "Hindi", "enable_timestamps": True}
        prefs = UserPreferences.from_dict(data)
        assert prefs.language == "Hindi"


class TestUserSession:
    """Tests for user sessions."""

    def test_create_session(self):
        """Test creating a user session."""
        session = UserSession(user_id=123, username="testuser")
        assert session.user_id == 123
        assert session.username == "testuser"
        assert session.chat_history == []

    def test_session_expiration(self):
        """Test session expiration detection."""
        session = UserSession(user_id=123, username="testuser")
        # Set last activity to far past
        session.last_activity = time.time() - 3700  # 1 hour + 100 seconds

        assert session.is_expired(timeout_seconds=3600)
        assert not session.is_expired(timeout_seconds=4000)

    def test_update_activity(self):
        """Test updating activity timestamp."""
        session = UserSession(user_id=123, username="testuser")
        old_time = session.last_activity
        time.sleep(0.1)
        session.update_activity()
        assert session.last_activity > old_time

    def test_add_to_history(self):
        """Test adding Q&A to chat history."""
        session = UserSession(user_id=123, username="testuser")
        session.add_to_history("What is X?", "X is Y")
        assert len(session.chat_history) == 1
        assert session.chat_history[0]["question"] == "What is X?"

    def test_clear_video_session(self):
        """Test clearing video session data."""
        session = UserSession(user_id=123, username="testuser")
        session.current_video_id = "abc123"
        session.summary = {"title": "Test"}

        session.clear_video_session()

        assert session.current_video_id is None
        assert session.summary is None
        assert session.chat_history == []

    def test_session_serialization(self):
        """Test session to/from dictionary."""
        session = UserSession(user_id=123, username="testuser")
        session.current_video_id = "abc123"

        data = session.to_dict()
        restored = UserSession.from_dict(data)

        assert restored.user_id == session.user_id
        assert restored.current_video_id == session.current_video_id


class TestSessionManager:
    """Tests for session management."""

    def test_create_session(self):
        """Test creating a new session."""
        manager = SessionManager()
        session = manager.create_session(123, "testuser")

        assert session.user_id == 123
        assert session.username == "testuser"

    def test_get_session(self):
        """Test retrieving an existing session."""
        manager = SessionManager()
        manager.create_session(123, "testuser")

        session = manager.get_session(123)
        assert session is not None
        assert session.user_id == 123

    def test_get_nonexistent_session(self):
        """Test retrieving non-existent session."""
        manager = SessionManager()
        session = manager.get_session(999)
        assert session is None

    def test_delete_session(self):
        """Test deleting a session."""
        manager = SessionManager()
        manager.create_session(123, "testuser")

        deleted = manager.delete_session(123)
        assert deleted is True
        assert manager.get_session(123) is None

    def test_cleanup_expired_sessions(self):
        """Test cleaning up expired sessions."""
        manager = SessionManager(timeout_seconds=1)

        manager.create_session(123, "testuser")
        manager.create_session(456, "testuser2")

        # Wait for expiration
        time.sleep(1.1)

        cleaned = manager.cleanup_expired_sessions()
        assert cleaned >= 2

    def test_set_user_language(self):
        """Test setting user language."""
        manager = SessionManager()
        manager.create_session(123, "testuser")

        success = manager.set_user_language(123, "Hindi")
        assert success

        language = manager.get_user_language(123)
        assert language == "Hindi"

    def test_get_session_stats(self):
        """Test getting session statistics."""
        manager = SessionManager()
        manager.create_session(123, "user1")
        manager.create_session(456, "user2")

        stats = manager.get_session_stats()
        assert stats["total_active"] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
