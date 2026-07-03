class AppError(Exception):
    status_code = 400

    def __init__(self, message, status_code=None, errors=None):
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.errors = errors


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409
