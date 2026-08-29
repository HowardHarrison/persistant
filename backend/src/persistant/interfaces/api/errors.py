"""Exception handlers that emit the standard error envelope."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from persistant.domain.exceptions import AppError


def register_exception_handlers(app: FastAPI) -> None:
    """Attach AppError and validation handlers to the FastAPI app.

    Args:
        app: FastAPI application instance.
    """

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        """Map domain/application errors to the standard JSON envelope.

        Args:
            _request: Incoming request (unused).
            exc: Raised application error.

        Returns:
            JSONResponse: ``{ "error": { "code", "message" } }``.
        """
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        """Map Pydantic/FastAPI validation failures to VALIDATION_ERROR.

        Args:
            _request: Incoming request (unused).
            exc: Validation error from FastAPI.

        Returns:
            JSONResponse: Standard error envelope with status 422.
        """
        first = exc.errors()[0] if exc.errors() else None
        message = "The request contains invalid fields."
        if first is not None:
            loc = ".".join(str(part) for part in first.get("loc", ()) if part != "body")
            detail = first.get("msg", message)
            message = f"{loc}: {detail}" if loc else str(detail)
        return JSONResponse(
            status_code=422,
            content={"error": {"code": "VALIDATION_ERROR", "message": message}},
        )
