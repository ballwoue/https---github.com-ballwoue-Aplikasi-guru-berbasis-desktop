
import sqlite3
from database import register_user, check_login, connect_db

def reset_users():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS users")
    conn.commit()
    conn.close()
    # Re-create table handled by create_table in database.py, but for now let's just use the functions as is.
    # We might need to call create_table? 
    # Let's import create_table manually or just rely on the functions to work if table exists. 
    # Actually register_user doesn't create table. We should call create_table first.

from database import create_table

def verify_auth():
    print("Initializing database...")
    create_table()
    
    print("\nTesting Registration...")
    # Test registering a new user
    if register_user("testuser", "securepass"):
        print("PASS: Registration successful")
    else:
        print("FAIL: Registration failed (might already exist)")

    # Test duplicate registration
    if not register_user("testuser", "securepass"):
        print("PASS: Duplicate registration blocked")
    else:
        print("FAIL: Duplicate registration allowed")

    print("\nTesting Login...")
    # Test valid login
    if check_login("testuser", "securepass"):
        print("PASS: Login successful with valid credentials")
    else:
        print("FAIL: Login failed with valid credentials")

    # Test invalid password
    if not check_login("testuser", "wrongpass"):
        print("PASS: Login blocked with wrong password")
    else:
        print("FAIL: Login succeeded with wrong password")
        
    # Test non-existent user
    if not check_login("unknown", "pass"):
        print("PASS: Login blocked for unknown user")
    else:
        print("FAIL: Login succeeded for unknown user")

    print("\nDone.")

if __name__ == "__main__":
    verify_auth()
