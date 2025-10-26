import mysql.connector
from mysql.connector import Error
from db_connector import create_connection
import datetime
from datetime import timedelta


# --- BOOK FUNCTIONS ---

def add_book(title, author, isbn, published_year, quantity):
    """
    Add a new book to the Books table.
    Returns (True, message) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = None
    try:
        cursor = conn.cursor()
        sql_query = """
        INSERT INTO Books (title, author, isbn, published_year, quantity, available)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        book_data = (title, author, isbn, published_year, quantity, quantity)

        cursor.execute(sql_query, book_data)
        conn.commit()
        return (True, f"Successfully added book: '{title}' by {author}")

    except Error as e:
        conn.rollback()
        return (False, f"Error adding book: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def find_all_books():
    """
    Fetches all books from the database.
    Returns (True, list_of_books) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Books ORDER BY title")
        books = cursor.fetchall()
        return (True, books)

    except Error as e:
        return (False, f"Error fetching books: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


# --- MEMBER FUNCTIONS ---

def add_member(first_name, last_name, email):
    """
    Add a new member to the Members table.
    Returns (True, message) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = None
    try:
        cursor = conn.cursor()
        join_date = datetime.date.today()
        sql_query = """
        INSERT INTO Members (first_name, last_name, email, join_date)
        VALUES (%s, %s, %s, %s)
        """
        member_data = (first_name, last_name, email, join_date)

        cursor.execute(sql_query, member_data)
        conn.commit()
        return (True, f"Successfully added member: {first_name} {last_name}")

    except Error as e:
        conn.rollback()
        if e.errno == 1062:
            return (False, f"Error: A member with email '{email}' already exists.")
        else:
            return (False, f"Error adding member: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def find_all_members():
    """
    Fetches all members from the database.
    Returns (True, list_of_members) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Members ORDER BY last_name, first_name")
        members = cursor.fetchall()
        return (True, members)

    except Error as e:
        return (False, f"Error fetching members: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


# --- LOAN FUNCTIONS ---

def find_all_active_loans():
    """
    Fetches all active loans with book titles and member names.
    Returns (True, list_of_loans) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
        SELECT 
            L.loan_id,
            B.title,
            M.first_name,
            M.last_name,
            L.checkout_date,
            L.due_date
        FROM Loans L
        JOIN Books B ON L.book_id = B.book_id
        JOIN Members M ON L.member_id = M.member_id
        WHERE L.return_date IS NULL
        ORDER BY L.due_date;
        """
        cursor.execute(query)
        loans = cursor.fetchall()
        return (True, loans)
    except Error as e:
        return (False, f"Error fetching active loans: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


# --- UPDATED FUNCTION ---
def checkout_book(book_id, member_id, due_days):
    """
    Check out a book to a member for a specified number of days.
    Returns (True, message) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = conn.cursor()
    try:
        cursor.execute("SELECT available FROM Books WHERE book_id = %s", (book_id,))
        result = cursor.fetchone()

        if not result or result[0] <= 0:
            return (False, f"Error: Book ID {book_id} is not available for checkout.")

        checkout_date = datetime.date.today()
        # Use the custom due_days parameter
        due_date = checkout_date + timedelta(days=due_days)

        loan_query = """
        INSERT INTO Loans (book_id, member_id, checkout_date, due_date)
        VALUES (%s, %s, %s, %s)
        """
        cursor.execute(loan_query, (book_id, member_id, checkout_date, due_date))

        update_book_query = "UPDATE Books SET available = available - 1 WHERE book_id = %s"
        cursor.execute(update_book_query, (book_id,))

        conn.commit()
        return (True, f"Book ID {book_id} successfully checked out to Member ID {member_id}.")

    except Error as e:
        conn.rollback()
        return (False, f"Error checking out book: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def return_book(loan_id):
    """
    Return a book using its loan_id.
    Returns (True, message) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = conn.cursor()
    try:
        cursor.execute("SELECT book_id FROM Loans WHERE loan_id = %s AND return_date IS NULL", (loan_id,))
        book_id_result = cursor.fetchone()

        if not book_id_result:
            return (False, f"Error: No active loan found with ID {loan_id}.")

        book_id = book_id_result[0]
        return_date = datetime.date.today()

        update_loan_query = "UPDATE Loans SET return_date = %s WHERE loan_id = %s"
        cursor.execute(update_loan_query, (return_date, loan_id))

        update_book_query = "UPDATE Books SET available = available + 1 WHERE book_id = %s"
        cursor.execute(update_book_query, (book_id,))

        conn.commit()
        return (True, f"Loan ID {loan_id} (Book ID {book_id}) successfully returned.")

    except Error as e:
        conn.rollback()
        return (False, f"Error returning book: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


def remove_member(member_id):
    """
    Removes a member and their loan history *only if* they have no active loans.
    Returns (True, message) on success, (False, error_message) on failure.
    """
    conn = create_connection()
    if not conn:
        return (False, "Error: Could not connect to the database.")

    cursor = conn.cursor()
    try:
        # 1. Check for active (un-returned) loans
        query_active_loans = "SELECT COUNT(*) FROM Loans WHERE member_id = %s AND return_date IS NULL"
        cursor.execute(query_active_loans, (member_id,))
        active_loan_count = cursor.fetchone()[0]

        if active_loan_count > 0:
            return (False, f"Error: Cannot remove member ID {member_id}. They have {active_loan_count} active loan(s).")

        # 2. No active loans, so delete all their past loan history
        delete_loan_history = "DELETE FROM Loans WHERE member_id = %s"
        cursor.execute(delete_loan_history, (member_id,))

        # 3. Now, delete the member
        delete_member = "DELETE FROM Members WHERE member_id = %s"
        cursor.execute(delete_member, (member_id,))

        conn.commit()  # Commit both deletions as a single transaction
        return (True, f"Successfully removed member ID {member_id} and all their loan history.")

    except Error as e:
        conn.rollback()
        return (False, f"Error removing member: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()