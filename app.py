from flask import Flask, render_template, request, redirect, url_for, flash
import library_manager as lm
import datetime  # <-- NEW IMPORT

app = Flask(__name__)
# A secret key is required for flashing messages
app.config['SECRET_KEY'] = 'your_super_secret_key'  # Change this to a random string


# --- MAIN DASHBOARD (UPDATED) ---

@app.route('/')
def index():
    """Main dashboard showing active loans, all books, and all members."""
    success, books = lm.find_all_books()
    if not success:
        flash(books, 'error')  # 'books' contains the error message
        books = []

    success, members = lm.find_all_members()
    if not success:
        flash(members, 'error')
        members = []

    success, loans = lm.find_all_active_loans()
    if not success:
        flash(loans, 'error')
        loans = []

    # Get today's date to pass to the template for comparison
    today = datetime.date.today()

    return render_template('index.html', books=books, members=members, loans=loans, today=today)


# --- BOOK ROUTES ---

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        # Get data from the form
        title = request.form['title']
        author = request.form['author']
        isbn = request.form['isbn']
        year = request.form['year']
        quantity = request.form['quantity']

        success, message = lm.add_book(title, author, isbn, year, quantity)

        if success:
            flash(message, 'success')
        else:
            flash(message, 'error')

        return redirect(url_for('index'))

    # If GET request, just show the add book page (which is part of index)
    return redirect(url_for('index'))


# --- MEMBER ROUTES ---

@app.route('/add_member', methods=['GET', 'POST'])
def add_member():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']

        success, message = lm.add_member(first_name, last_name, email)

        if success:
            flash(message, 'success')
        else:
            flash(message, 'error')

        return redirect(url_for('index'))

    return redirect(url_for('index'))


@app.route('/remove_member/<int:member_id>')
def remove_member(member_id):
    success, message = lm.remove_member(member_id)

    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')

    return redirect(url_for('index'))


# --- LOAN ROUTES (UPDATED) ---

@app.route('/checkout', methods=['POST'])
def checkout():
    book_id = request.form['book_id']
    member_id = request.form['member_id']

    # Get the custom due days from the form
    try:
        # Use .get() for safety, default to 14 if not found
        due_days = int(request.form.get('due_days', 14))
        if due_days <= 0:  # Enforce positive loan period
            due_days = 14
    except ValueError:
        due_days = 14  # Default if conversion fails

    # Pass the due_days to the manager function
    success, message = lm.checkout_book(book_id, member_id, due_days)

    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')

    return redirect(url_for('index'))


@app.route('/return_loan/<int:loan_id>')
def return_loan(loan_id):
    success, message = lm.return_book(loan_id)

    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')

    return redirect(url_for('index'))


# --- RUN THE APP ---
if __name__ == '__main__':
    app.run(debug=True)