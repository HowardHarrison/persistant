"""Domain and application errors mapped to HTTP responses at the edge."""


class AppError(Exception):
    """Base application error with a stable client-facing code.

    Args:
        code: Stable machine-readable error code.
        message: Human-readable error message (safe for clients).
        status_code: HTTP status code to emit.
    """

    def __init__(self, code: str, message: str, status_code: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


class ValidationAppError(AppError):
    """Raised when input fails business validation rules."""

    def __init__(self, message: str = "The request contains invalid fields.") -> None:
        super().__init__("VALIDATION_ERROR", message, 422)


class ConflictError(AppError):
    """Raised when a unique constraint would be violated (e.g. email taken)."""

    def __init__(self, message: str = "Resource already exists.") -> None:
        super().__init__("CONFLICT", message, 409)


class UnauthenticatedError(AppError):
    """Raised when credentials or session token are missing or invalid."""

    def __init__(self, message: str = "Authentication required.") -> None:
        super().__init__("UNAUTHENTICATED", message, 401)


class NotFoundError(AppError):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str = "Resource not found.") -> None:
        super().__init__("NOT_FOUND", message, 404)


class AiKeyRequiredError(AppError):
    """Raised when the caller has not configured an AI API key."""

    def __init__(
        self,
        message: str = "Configure an AI API key in Settings before chatting.",
    ) -> None:
        super().__init__("AI_KEY_REQUIRED", message, 403)


class LlmError(AppError):
    """Raised when the LLM provider fails (network, auth, model, etc.)."""

    def __init__(
        self,
        message: str = "The AI provider failed to generate a reply.",
    ) -> None:
        super().__init__("LLM_ERROR", message, 502)
