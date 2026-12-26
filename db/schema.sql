-- Read and Ride database schema

-- Turn on foreign key checking
PRAGMA foreign_keys = ON;

-- Delete the tables if they already exist, so we can start fresh.
DROP TABLE IF EXISTS reservations;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS users;

-- Table 1. Users who register and log in
CREATE TABLE users (
    user_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT  NOT NULL UNIQUE,
    password TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0 CHECK (is_admin IN (0, 1))
);

-- Table 2. E-books available to reserve
CREATE TABLE books (
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT  NOT NULL,
    title TEXT  NOT NULL,
    genre  TEXT  NOT NULL,
    reading_minutes INTEGER NOT NULL CHECK (reading_minutes > 0),
    ebook_url TEXT NOT NULL,
    cover TEXT NOT NULL DEFAULT 'default.jpg'
);

-- Table 3. Reservations: links users and books (many-to-many)
CREATE TABLE reservations (
    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    book_id  INTEGER NOT NULL,
    journey_date TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
);

-- Indexes for faster searching
CREATE INDEX idx_books_genre ON books(genre);
CREATE INDEX idx_reservations_user ON reservations(user_id);