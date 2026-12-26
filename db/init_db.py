import os
import sqlite3
from werkzeug.security import generate_password_hash
from test_data import books_data # Import the test data

# This script should be run once to set up the database schema and initial data
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database will be created in the same directory as this script and named 'readride.db'
connection = sqlite3.connect(os.path.join(BASE_DIR, 'readride.db'))

# This opens the schema.sql file and executes its contents to create the necessary tables
with open(os.path.join(BASE_DIR, 'schema.sql')) as f:
    connection.executescript(f.read())

# Create a cursor object to execute SQL commands
cur = connection.cursor()

# Insert initial data into the user table
cur.execute("INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
            ('admin', generate_password_hash('password'), 1)
            )

cur.execute("INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
            ('user1', generate_password_hash('password'), 0)
            )

# Create books based on books_data in test_data.py
for book in books_data:
    cur.execute("INSERT INTO books (author, title, genre, reading_minutes, ebook_url, cover) VALUES (?, ?, ?, ?, ?, ?)",
                (book['author'], book['title'], book['genre'], book['reading_minutes'], book['ebook_url'], book.get('cover', 'default.jpg'))
                )

# Commit the changes to the database and close the connection
connection.commit()
connection.close()