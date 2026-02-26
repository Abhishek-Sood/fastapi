"""
This script adds a test user and an admin user to the database.
It ensures that the users are only added if they do not already exist.
"""

from app.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password

def add_test_user():
    """
    Adds a test user and an admin user to the database.
    - Test user: email="testuser", password="testpassword", role="user"
    - Admin user: email="adminuser", password="adminpassword", role="admin"
    Ensures that duplicate users are not created if they already exist.
    """
    db = SessionLocal()
    try:
        # Check if the test user already exists
        existing_user = db.query(User).filter(User.email == "testuser").first()
        if not existing_user:
            # Create the test user
            test_user = User(
                email="testuser",
                hashed_password=hash_password("testpassword"),
                role="user",
                is_admin=False
            )
            db.add(test_user)
            db.commit()
            print("Test user added successfully.")
        else:
            print("Test user already exists.")

        # Add an admin user
        existing_admin = db.query(User).filter(User.email == "adminuser").first()
        if not existing_admin:
            admin_user = User(
                email="adminuser",
                hashed_password=hash_password("adminpassword"),
                role="admin",
                is_admin=True
            )
            db.add(admin_user)
            db.commit()
            print("Admin user added successfully.")
    finally:
        db.close()

if __name__ == "__main__":
    add_test_user()