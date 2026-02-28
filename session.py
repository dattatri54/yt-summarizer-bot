"""
User session management module.
Handles session lifecycle, chat history, and user preferences.
"""

import logging
import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict

logger = logging.getLogger(__name__)


@dataclass
class UserPreferences:
    """User language and display preferences."""

    language: str = "English"
    enable_timestamps: bool = True

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> "UserPreferences":
        """Create from dictionary."""
        return cls(**data)


@dataclass
class UserSession:
    """Represents a user session."""

    user_id: int
    username: str
    created_at: float = field(default_factory=time.time)
    last_activity: float = field(default_factory=time.time)
    preferences: UserPreferences = field(default_factory=UserPreferences)
    current_video_id: Optional[str] = None
    transcript_data: Optional[Dict] = None
    summary: Optional[Dict] = None
    chat_history: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """Convert session to dictionary for storage."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "created_at": self.created_at,
            "last_activity": self.last_activity,
            "preferences": self.preferences.to_dict(),
            "current_video_id": self.current_video_id,
            "transcript_data": self.transcript_data,
            "summary": self.summary,
            "chat_history": self.chat_history,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "UserSession":
        """Create session from dictionary."""
        preferences = UserPreferences.from_dict(data.get("preferences", {}))
        return cls(
            user_id=data.get("user_id"),
            username=data.get("username"),
            created_at=data.get("created_at", time.time()),
            last_activity=data.get("last_activity", time.time()),
            preferences=preferences,
            current_video_id=data.get("current_video_id"),
            transcript_data=data.get("transcript_data"),
            summary=data.get("summary"),
            chat_history=data.get("chat_history", []),
        )

    def is_expired(self, timeout_seconds: int) -> bool:
        """
        Check if session has expired.

        Args:
            timeout_seconds: Session timeout in seconds

        Returns:
            True if session is expired
        """
        return (time.time() - self.last_activity) > timeout_seconds

    def update_activity(self) -> None:
        """Update last activity timestamp."""
        self.last_activity = time.time()

    def clear_video_session(self) -> None:
        """Clear video-specific data without affecting preferences."""
        self.current_video_id = None
        self.transcript_data = None
        self.summary = None
        self.chat_history = []

    def add_to_history(self, question: str, answer: str) -> None:
        """
        Add Q&A exchange to chat history.

        Args:
            question: User question
            answer: Bot answer
        """
        from config import settings

        exchange = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "answer": answer,
        }
        self.chat_history.append(exchange)

        # Trim history to max size
        if len(self.chat_history) > settings.MAX_CHAT_HISTORY:
            self.chat_history = self.chat_history[-settings.MAX_CHAT_HISTORY :]

    def get_recent_history(self, limit: int = 5) -> List[Dict]:
        """
        Get recent chat history entries.

        Args:
            limit: Maximum number of entries to return

        Returns:
            List of recent exchanges
        """
        return self.chat_history[-limit:]


class SessionManager:
    """Manages user sessions with timeout and cleanup."""

    def __init__(self, timeout_seconds: int = 3600):
        """
        Initialize SessionManager.

        Args:
            timeout_seconds: Session timeout in seconds
        """
        self.timeout_seconds = timeout_seconds
        self.sessions: Dict[int, UserSession] = {}
        logger.info(f"SessionManager initialized with {timeout_seconds}s timeout")

    def create_session(self, user_id: int, username: str) -> UserSession:
        """
        Create a new user session.

        Args:
            user_id: Telegram user ID
            username: Telegram username

        Returns:
            UserSession object
        """
        session = UserSession(user_id=user_id, username=username)
        self.sessions[user_id] = session
        logger.info(f"Created session for user {user_id} ({username})")
        return session

    def get_session(self, user_id: int) -> Optional[UserSession]:
        """
        Get existing session or create new one.

        Args:
            user_id: Telegram user ID

        Returns:
            UserSession object or None if not found
        """
        if user_id in self.sessions:
            session = self.sessions[user_id]

            # Check if expired
            if session.is_expired(self.timeout_seconds):
                logger.info(f"Session expired for user {user_id}")
                self.delete_session(user_id)
                return None

            # Update activity
            session.update_activity()
            return session

        return None

    def delete_session(self, user_id: int) -> bool:
        """
        Delete a user session.

        Args:
            user_id: Telegram user ID

        Returns:
            True if deleted, False if not found
        """
        if user_id in self.sessions:
            del self.sessions[user_id]
            logger.info(f"Deleted session for user {user_id}")
            return True
        return False

    def cleanup_expired_sessions(self) -> int:
        """
        Remove all expired sessions.

        Returns:
            Number of sessions removed
        """
        expired_users = [
            user_id
            for user_id, session in self.sessions.items()
            if session.is_expired(self.timeout_seconds)
        ]

        for user_id in expired_users:
            self.delete_session(user_id)

        if expired_users:
            logger.info(f"Cleaned up {len(expired_users)} expired sessions")

        return len(expired_users)

    def get_all_active_sessions(self) -> List[UserSession]:
        """
        Get all currently active sessions.

        Returns:
            List of active UserSession objects
        """
        return list(self.sessions.values())

    def get_session_stats(self) -> Dict:
        """
        Get statistics about sessions.

        Returns:
            Dictionary with session statistics
        """
        total = len(self.sessions)
        with_transcript = sum(1 for s in self.sessions.values() if s.current_video_id)

        return {
            "total_active": total,
            "with_video_loaded": with_transcript,
            "avg_chat_history_size": (
                sum(len(s.chat_history) for s in self.sessions.values()) // total
                if total > 0
                else 0
            ),
        }

    def set_user_language(self, user_id: int, language: str) -> bool:
        """
        Set user's preferred language.

        Args:
            user_id: Telegram user ID
            language: Language preference

        Returns:
            True if successful
        """
        session = self.get_session(user_id)
        if session:
            session.preferences.language = language
            logger.info(f"Updated language for user {user_id} to {language}")
            return True
        return False

    def get_user_language(self, user_id: int) -> str:
        """
        Get user's preferred language.

        Args:
            user_id: Telegram user ID

        Returns:
            Language preference (default: 'English')
        """
        session = self.get_session(user_id)
        if session:
            return session.preferences.language
        return "English"
