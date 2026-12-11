import sys

from app.database import SessionLocal, init_db
from app.models import User

if len(sys.argv) < 2:
    print("Usage: python make_admin.py your@email.com")
    sys.exit(1)

email = sys.argv[1]
init_db()
db = SessionLocal()
user = db.query(User).filter(User.email == email).first()
if user is None:
    print("No user found with that email. Register first.")
else:
    user.role = "admin"
    db.commit()
    print(f"{email} is now an admin.")
db.close()