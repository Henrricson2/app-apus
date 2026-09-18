"""Errores de dominio. La capa HTTP los traduce a códigos de estado."""


class AppError(Exception):
    status = 400

    def __init__(self, message, headers=None):
        super().__init__(message)
        self.message = message
        self.headers = headers or {}


class ValidationError(AppError):
    status = 400


class AuthenticationError(AppError):
    """No hay sesión válida o las credenciales son incorrectas."""
    status = 401


class ForbiddenError(AppError):
    """Hay sesión, pero el rol no permite la operación."""
    status = 403


class NotFoundError(AppError):
    status = 404


class ConflictError(AppError):
    status = 409


class TooManyAttemptsError(AppError):
    status = 429
