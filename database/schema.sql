-- SQLite database table definitions for FinTrack

-- Categories table: stores preset income and expense categories for forms & filtering
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
    UNIQUE (name, type)
);

-- Transactions table: stores every income and expense record
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
    category TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Seed default categories (safe to re-run thanks to INSERT OR IGNORE)
INSERT OR IGNORE INTO categories (name, type) VALUES
    ('Salary', 'income'),
    ('Freelance', 'income'),
    ('Investment', 'income'),
    ('Other Income', 'income'),
    ('Food', 'expense'),
    ('Rent & Housing', 'expense'),
    ('Utilities', 'expense'),
    ('Transport', 'expense'),
    ('Entertainment', 'expense'),
    ('Shopping', 'expense'),
    ('Healthcare', 'expense'),
    ('Other Expense', 'expense');

