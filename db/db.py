import sqlite3
import os
from flask import abort
from werkzeug.security import check_password_hash, generate_password_hash

# Functions that app.py can import with 'from db.db import *'
__all__ = [
    "get_db_connection",
    "create_user",
    "validate_login",
    "get_user_by_username",
    "get_user_by_id",
    "get_all_books",
    "get_book_by_id",  
    "create_reservation",
    "get_user_reservations",
    "cancel_reservation",
    "already_reserved",
]

# Connect to the SQLite database
def get_db_connection():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # folder this file is in (db/)
    DB_PATH = os.path.join(BASE_DIR, 'readride.db')          # full path to the database
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row                          # access columns by name
    conn.execute("PRAGMA foreign_keys = ON")                # enforce foreign keys
    return conn


# Authentication functions
# ==========================================================

# Insert a new user (Register)
def create_user(username, password,is_admin=0):
    hashed_password = generate_password_hash(password)
    conn = get_db_connection()
    conn.execute('INSERT INTO users (username, password) VALUES (?, ?)',
                 (username, hashed_password))
    conn.commit()
    conn.close()

# Check username and password (Login)
def validate_login(username, password):
    user = get_user_by_username(username)
    if user and check_password_hash(user['password'], password):
        return user
    return None

# Check if a user exists
def get_user_by_username(username):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    return user

# Get a user by ID
def get_user_by_id(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE user_id = ?', (user_id,)).fetchone()
    conn.close()
    if user is None:
        abort(404)
    return user


# Book functions
# ==========================================================

# Get all books, sorted by title
def get_all_books():
    conn = get_db_connection()
    books = conn.execute('SELECT * FROM books ORDER BY title').fetchall()
    conn.close()
    return books

# Get one book by its ID
def get_book_by_id(book_id):
    conn = get_db_connection()
    book = conn.execute('SELECT * FROM books WHERE book_id = ?', (book_id,)).fetchone()
    conn.close()
    if book is None:
        abort(404)
    return book

# Save a new reservation
def create_reservation(user_id, book_id, journey_date):
    conn = get_db_connection()
    conn.execute('INSERT INTO reservations (user_id, book_id, journey_date) VALUES (?, ?, ?)',
                 (user_id, book_id, journey_date))
    conn.commit()
    conn.close()

# Get user's reservations
def get_user_reservations(user_id):
    conn = get_db_connection()
    reservations = conn.execute('''
        SELECT reservations.reservation_id, reservations.journey_date,
               books.title, books.author, books.ebook_url
        FROM reservations
        JOIN books ON reservations.book_id = books.book_id
        WHERE reservations.user_id = ?
        ORDER BY reservations.journey_date
    ''', (user_id,)).fetchall()
    conn.close()
    return reservations

# Cancel a reservation (only if it belongs to this user)
def cancel_reservation(reservation_id, user_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM reservations WHERE reservation_id = ? AND user_id = ?',
                 (reservation_id, user_id))
    conn.commit()
    conn.close()


# Check if this user already has this book on this date
def already_reserved(user_id, book_id, journey_date):
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM reservations WHERE user_id = ? AND book_id = ? AND journey_date = ?',
                       (user_id, book_id, journey_date)).fetchone()
    conn.close()
    return row is not None