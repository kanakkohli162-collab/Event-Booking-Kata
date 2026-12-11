import bcrypt
from app.models import User
from app.security import create_token, verify_password
from app.services.errors import DuplicateEmailError, InvalidCredentialsError


def register_user(db, name, email, password):
    if db.query(User).filter(User.email == email).first():
        raise DuplicateEmailError(email)
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = User(name=name, email=email, password_hash=password_hash)
    db.add(user)
    db.commit()
    return user


def login_user(db, email, password):
    user = db.query(User).filter(User.email == email).first()
    if user is None or not verify_password(password, user.password_hash):
        raise InvalidCredentialsError()
    return create_token(user.id, user.role)