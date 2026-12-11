class DuplicateEmailError(Exception):
    """An account with this email already exists."""


class InvalidCredentialsError(Exception):
    """Email or password is wrong."""


class ForbiddenError(Exception):
    """The user is not allowed to do this."""


class NotFoundError(Exception):
    """The item does not exist."""


class ConflictError(Exception):
    """The request clashes with existing data."""


class InvalidInputError(Exception):
    """The input value is not allowed."""