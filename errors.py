"""Application error types for gradebook-service."""


class GradebookError(Exception):
    """Base exception for all gradebook service errors."""


class ValidationError(GradebookError):
    """Raised when request input is malformed, missing, or invalid."""


class NotFoundError(GradebookError):
    """Raised when a requested resource does not exist."""


class ConflictError(GradebookError):
    """Raised when an entity identifier already exists."""
