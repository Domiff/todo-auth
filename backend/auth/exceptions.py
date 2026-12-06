from backend.core.exceptions import AppException


class Forbidden(AppException):
    DETAIL = "Forbidden"
    STATUS_CODE = 403


class Unauthorized(AppException):
    DETAIL = "Unauthorized"
    STATUS_CODE = 401


class PasswordsNotMatch(AppException):
    DETAIL = "Passwords not match"
    STATUS_CODE = 400
