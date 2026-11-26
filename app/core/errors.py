class AppError(Exception):
    status_code = 500


class ProductNotFoundError(AppError):
    status_code = 404


class SupplierError(AppError):
    status_code = 502


class NotAuthenticatedError(AppError):
    status_code = 401


class ForbiddenError(AppError):
    status_code = 403


class AuthServiceError(AppError):
    status_code = 503
