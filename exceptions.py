"""Custom exceptions for Mastodon RSS Bot."""


class MastodonRssBotError(Exception):
    """Base exception for Mastodon RSS Bot."""


class ConfigurationError(MastodonRssBotError):
    """Raised when configuration is invalid or missing."""


class DatabaseError(MastodonRssBotError):
    """Raised when database operations fail."""


class FeedFetchError(MastodonRssBotError):
    """Raised when RSS feed fetching fails."""


class MastodonApiError(MastodonRssBotError):
    """Raised when Mastodon API operations fail."""


class MediaProcessingError(MastodonRssBotError):
    """Raised when media processing fails."""


class ContentProcessingError(MastodonRssBotError):
    """Raised when content processing fails."""