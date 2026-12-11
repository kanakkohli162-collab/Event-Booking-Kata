import pytest
from app.services.auth_service import register_user, login_user
from app.security import verify_password
from app.services.errors import DuplicateEmailError, InvalidCredentialsError


def test_register_stores_hashed_password(db_session):
    user = register_user(db_session, name="Asha", email="asha@example.com", password="secret123")
    assert user.password_hash != "secret123"
    assert verify_password("secret123", user.password_hash)


def test_duplicate_email_is_refused(db_session):
    register_user(db_session, name="Asha", email="asha@example.com", password="secret123")
    with pytest.raises(DuplicateEmailError):
        register_user(db_session, name="Ravi", email="asha@example.com", password="other456")


def test_login_returns_token_for_correct_password(db_session):
    register_user(db_session, name="Asha", email="asha@example.com", password="secret123")
    token = login_user(db_session, email="asha@example.com", password="secret123")
    assert isinstance(token, str)


def test_login_refuses_wrong_password(db_session):
    register_user(db_session, name="Asha", email="asha@example.com", password="secret123")
    with pytest.raises(InvalidCredentialsError):
        login_user(db_session, email="asha@example.com", password="wrong")