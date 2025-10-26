import mysql.connector
from mysql.connector import Error


def create_connection():
    """Create a database connection to the MySQL database"""
    conn = None
    try:
        # Update with your MySQL credentials
        conn = mysql.connector.connect(
            host="localhost",
            user="root",  # <-- Change this
            password="16May2005",  # <-- Change this
            database="library_db"
        )

        if conn.is_connected():
            print("Successfully connected to the library_db database!")

    except Error as e:
        print(f"Error connecting to MySQL: {e}")

    finally:
        if conn and conn.is_connected():
            conn.close()
            print("MySQL connection is closed.")


if __name__ == '__main__':
    create_connection()