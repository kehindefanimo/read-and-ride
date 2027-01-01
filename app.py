from flask import Flask, render_template, request, redirect, url_for, flash, session 
from flask_wtf import CSRFProtect
from flask_wtf.csrf import generate_csrf
from db.db import *
from datetime import date

# create a Flask application instance

app = Flask(__name__)

app.secret_key = 'your_secret_key' # Required for CSRF protection
csrf = CSRFProtect(app) # This automatically protects all POST routes
app.config['WTF_CSRF_TIME_LIMIT'] = None   # Disable CSRF token expiration for simplicity
# Create the csrf_token global variable
@app.context_processor
def inject_csrf_token():
   return dict(csrf_token=generate_csrf())

# Global variable for site name: Used in templates to display the site name
siteName = "Read and Ride"
# Set the site name in the app context
@app.context_processor
def inject_site_name():
    return dict(siteName=siteName)

#...............................
# define routes for the application
#...............................

#Home Page
@app.route("/")
def home():
    return render_template("index.html")

# About Page
@app.route("/about")
def about():
    return render_template("about.html")

# Books Page
@app.route("/books")
def books():
    books = get_all_books()
    return render_template("books.html", books=books)

# Reserve a book
@app.route("/reserve/<int:book_id>", methods=('GET', 'POST'))
def reserve(book_id):
    # Only logged-in users can reserve
    if not session.get('user_id'):
        flash('Please log in to reserve a book.', 'danger')
        return redirect(url_for('login'))

    book = get_book_by_id(book_id)

# User clicked confirm, so save their booking 
    if request.method == 'POST':
        journey_date = request.form['journey_date']

        # Check the date before saving
        if not journey_date or journey_date < date.today().isoformat():
            flash('Please choose today or a future date.', 'danger')
            return redirect(url_for('reserve', book_id=book_id))
        if already_reserved(session['user_id'], book_id, journey_date):
            flash('You have already reserved this book for that date.', 'danger')
            return redirect(url_for('reserve', book_id=book_id))      
       
        create_reservation(session['user_id'], book_id, journey_date)
        flash('Your book is reserved!', 'success')
        return redirect(url_for('my_reservations'))

    return render_template("reserve.html", book=book)

# Show the user's reservations
@app.route("/my-reservations")
def my_reservations():
    # Only logged-in users have reservations
    if not session.get('user_id'):
        flash('Please log in to see your reservations.', 'danger')
        return redirect(url_for('login'))

    reservations = get_user_reservations(session['user_id'])
    return render_template("my_reservations.html", reservations=reservations)

# Cancel a reservation
@app.route("/cancel/<int:reservation_id>", methods=('POST',))
def cancel(reservation_id):
    if not session.get('user_id'):
        flash('Please log in first.', 'danger')
        return redirect(url_for('login'))

    cancel_reservation(reservation_id, session['user_id'])
    flash('Your reservation is cancelled.', 'success')
    return redirect(url_for('my_reservations'))

# login Page
@app.route('/login/', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        # Check the username and hashed password
        user = validate_login(username, password)

        if user:
            # Remember who is logged in
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['is_admin'] = user['is_admin']
            flash(f'Welcome to {siteName}, {username}!', 'success')
            return redirect(url_for('home'))

        flash('Invalid username or password.', 'danger')

    return render_template('login.html', title="Login")

@app.route('/logout/')
def logout():
    session.clear()      # this help toforget the logged-in user
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

# Register Page
@app.route('/register/', methods=('GET', 'POST'))
def register():
    
# If the request method is POST, process the form submission
    if request.method == 'POST':

        # Get the username and password from the form
        username = request.form['username']
        password = request.form['password']
        repassword = request.form['repassword']

        # Simple validation checks
        error = None
        if not username:
            error = 'Username is required!'
        elif not password or not repassword:
            error = 'Password is required!'
        elif password != repassword:
            error = 'Passwords do not match!'

        # # Display appropriate flash messages
        # if error is None:
        #     flash(category='success', message=f"The Form Was Posted Successfully! Well Done {username}")
        # else:
        #     flash(category='danger', message=error)

        # Check if username already exists
        if get_user_by_username(username):
            error = 'Username already exists! Please choose a different one.'

        # If no errors, insert the new user
        if error is None:
            create_user(username, password)
            flash(category='success', message=f"Registration successful! Welcome to {siteName}, {username}!")
            return redirect(url_for('login'))
        else:
            # Else, re-render the registration form with error messages
            flash(category='danger', message=f"Registration failed: {error}")
            return render_template('register.html', title="Register")

    
    # If the request method is GET, just render the registration form
    return render_template('register.html', title="Register")

# run the application
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=811, debug=True)

    