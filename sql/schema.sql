-- SQLite schema for the library project. Dates and times are ISO text.
PRAGMA foreign_keys = ON;

CREATE TABLE students (
    student_id   INTEGER PRIMARY KEY,
    full_name    TEXT NOT NULL,
    gender       TEXT NOT NULL,
    faculty      TEXT NOT NULL,
    study_shift  TEXT NOT NULL,          -- Morning, Afternoon or Evening classes
    entry_year   INTEGER NOT NULL
);

CREATE TABLE books (
    book_id          INTEGER PRIMARY KEY,
    title            TEXT NOT NULL,
    category         TEXT NOT NULL,
    loan_period_days INTEGER NOT NULL    -- 7 for high-demand textbooks, otherwise 14
);

CREATE TABLE loans (
    loan_id       INTEGER PRIMARY KEY,
    student_id    INTEGER NOT NULL REFERENCES students(student_id),
    book_id       INTEGER NOT NULL REFERENCES books(book_id),
    borrowed_at   TEXT NOT NULL,
    due_date      TEXT NOT NULL,
    channel       TEXT NOT NULL CHECK (channel IN ('Counter','Kiosk')),
    wait_seconds  INTEGER NOT NULL       -- time in the queue before being served
);

CREATE TABLE returns (
    return_id   INTEGER PRIMARY KEY,
    loan_id     INTEGER NOT NULL UNIQUE REFERENCES loans(loan_id),
    returned_at TEXT NOT NULL,
    channel     TEXT NOT NULL CHECK (channel IN ('Counter','Kiosk'))
);

CREATE TABLE fines (
    fine_id    INTEGER PRIMARY KEY,
    loan_id    INTEGER NOT NULL UNIQUE REFERENCES loans(loan_id),
    amount_khr INTEGER NOT NULL,
    paid_date  TEXT                       -- NULL = not paid yet
);

CREATE TABLE kiosk_sessions (
    session_id       INTEGER PRIMARY KEY,
    kiosk_id         TEXT NOT NULL,
    started_at       TEXT NOT NULL,
    action           TEXT NOT NULL,       -- Borrow, Return or Check account
    outcome          TEXT NOT NULL,       -- Completed, Failed or Abandoned
    error_type       TEXT,                -- filled when the session failed
    duration_seconds INTEGER NOT NULL,
    loan_id          INTEGER REFERENCES loans(loan_id)
);

CREATE INDEX ix_loans_time    ON loans(borrowed_at);
CREATE INDEX ix_loans_student ON loans(student_id);
CREATE INDEX ix_sessions_time ON kiosk_sessions(started_at);
