class DuplicateEmailError(Exception):
    """Raised when someone registers with an email that already exists."""


class InvalidCredentialsError(Exception):
    """Raised when the email or password is wrong at login."""


class ForbiddenError(Exception):
    """Raised when a user tries something their role does not allow."""