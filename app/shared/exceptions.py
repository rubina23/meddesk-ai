from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppException(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(message)


class NotFoundError(AppException):
    def __init__(self, message: str = "Requested resource was not found.") -> None:
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, message=message)


class ConflictError(AppException):
    def __init__(self, message: str = "Resource already exists.") -> None:
        super().__init__(status_code=status.HTTP_409_CONFLICT, message=message)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Invalid or expired authentication credentials.") -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, message=message)


class ForbiddenError(AppException):
    def __init__(self, message: str = "You do not have permission to perform this action.") -> None:
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, message=message)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def handle_app_exception(_: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Invalid request payload.", "errors": exc.errors()},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, __: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An internal server error occurred."},
        )
    