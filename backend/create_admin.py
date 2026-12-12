
import os

from app.database import SessionLocal
from app.models.user import User
from app.routers.auth import pwd_context

admin_email = os.getenv("ADMIN_EMAIL")
admin_password = os.getenv("ADMIN_PASSWORD")

if not admin_email or not admin_password:
    raise ValueError(
        "Please set ADMIN_EMAIL and ADMIN_PASSWORD environment variables."
    )

db = SessionLocal()

try:
    existing_admin = db.query(User).filter(
        User.email == admin_email
    ).first()

    if existing_admin:
        print("Admin account already exists.")
    else:
        admin = User(
            name="EventHub Admin",
            email=admin_email,
            password=pwd_context.hash(admin_password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully.")

finally:
    db.close()
