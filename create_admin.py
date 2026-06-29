"""
create_admin.py
---------------
Script to create an initial admin user for the authentication system.
Run this after the first deployment to create the first admin account.
"""

import os
import sys
import bcrypt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db.database import get_connection


def create_admin_user(full_name, username, email, password):
    """Create an admin user in the database."""
    conn = get_connection()
    try:
        # Check if user already exists
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email)
        ).fetchone()

        if existing:
            print(f"Error: User with username '{username}' or email '{email}' already exists.")
            return False

        # Hash password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # Create admin user
        conn.execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) "
            "VALUES (?, ?, ?, ?, 'admin')",
            (full_name, username, email, password_hash)
        )
        conn.commit()

        print(f"✓ Admin user created successfully!")
        print(f"  Username: {username}")
        print(f"  Email: {email}")
        print(f"  Role: admin")
        return True
    finally:
        conn.close()


if __name__ == "__main__":
    print("=== Create Admin User ===\n")
    
    full_name = input("Full Name: ").strip()
    username = input("Username: ").strip()
    email = input("Email: ").strip()
    password = input("Password: ").strip()
    confirm = input("Confirm Password: ").strip()

    if not all([full_name, username, email, password]):
        print("\nError: All fields are required.")
        sys.exit(1)

    if password != confirm:
        print("\nError: Passwords do not match.")
        sys.exit(1)

    if len(password) < 6:
        print("\nError: Password must be at least 6 characters.")
        sys.exit(1)

    create_admin_user(full_name, username, email, password)
