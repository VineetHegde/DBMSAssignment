import mysql.connector
from mysql.connector import Error


def create_connection():
    """Create and return a database connection."""
    conn = None
    try:
        # --- IMPORTANT ---
        # Update this with your MySQL password
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="16May2005",  # <-- CHANGE THIS
            database="library_db"
        )
    except Error as e:
        print(f"Error connecting to MySQL: {e}")

    return conn