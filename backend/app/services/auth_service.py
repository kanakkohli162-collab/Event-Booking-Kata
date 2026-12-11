import bcrypt
from app.models import User


def register_user(db, name, email, password):
    # Scramble the password so the plain text is never stored
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = User(name=name, email=email, password_hash=password_hash)
    db.add(user)      # put the new user in the database session
    db.commit()       # save it for real
    return user