-- PostgreSQL version. Load the CSVs with the \copy lines at the bottom.

CREATE TABLE students (
    student_id   INTEGER PRIMARY KEY,
    full_name    VARCHAR(120) NOT NULL,
    gender       VARCHAR(120) NOT NULL,
    faculty      VARCHAR(120) NOT NULL,
    study_shift  VARCHAR(120) NOT NULL,          -- Morning, Afternoon or Evening classes
    entry_year   INTEGER NOT NULL
);

CREATE TABLE books (
    book_id          INTEGER PRIMARY KEY,
    title            VARCHAR(120) NOT NULL,
    category         VARCHAR(120) NOT NULL,
    loan_period_days INTEGER NOT NULL    -- 7 for high-demand textbooks, otherwise 14
);

CREATE TABLE loans (
    loan_id       INTEGER PRIMARY KEY,
    student_id    INTEGER NOT NULL REFERENCES students(student_id),
    book_id       INTEGER NOT NULL REFERENCES books(book_id),
    borrowed_at   TIMESTAMP NOT NULL,
    due_date      DATE NOT NULL,
    channel       VARCHAR(120) NOT NULL CHECK (channel IN ('Counter','Kiosk')),
    wait_seconds  INTEGER NOT NULL       -- time in the queue before being served
);

CREATE TABLE returns (
    return_id   INTEGER PRIMARY KEY,
    loan_id     INTEGER NOT NULL UNIQUE REFERENCES loans(loan_id),
    returned_at TIMESTAMP NOT NULL,
    channel     VARCHAR(120) NOT NULL CHECK (channel IN ('Counter','Kiosk'))
);

CREATE TABLE fines (
    fine_id    INTEGER PRIMARY KEY,
    loan_id    INTEGER NOT NULL UNIQUE REFERENCES loans(loan_id),
    amount_khr INTEGER NOT NULL,
    paid_date  DATE                       -- NULL = not paid yet
);

CREATE TABLE kiosk_sessions (
    session_id       INTEGER PRIMARY KEY,
    kiosk_id         VARCHAR(120) NOT NULL,
    started_at       TIMESTAMP NOT NULL,
    action           VARCHAR(120) NOT NULL,       -- Borrow, Return or Check account
    outcome          VARCHAR(120) NOT NULL,       -- Completed, Failed or Abandoned
    error_type       VARCHAR(120),                -- filled when the session failed
    duration_seconds INTEGER NOT NULL,
    loan_id          INTEGER REFERENCES loans(loan_id)
);

CREATE INDEX ix_loans_time    ON loans(borrowed_at);
CREATE INDEX ix_loans_student ON loans(student_id);
CREATE INDEX ix_sessions_time ON kiosk_sessions(started_at);

-- Run inside psql from the project folder (remove the leading dashes).
-- \copy students FROM 'data/raw/students.csv' WITH (FORMAT csv, HEADER true)
-- \copy books FROM 'data/raw/books.csv' WITH (FORMAT csv, HEADER true)
-- \copy loans FROM 'data/raw/loans.csv' WITH (FORMAT csv, HEADER true)
-- \copy returns FROM 'data/raw/returns.csv' WITH (FORMAT csv, HEADER true)
-- \copy fines FROM 'data/raw/fines.csv' WITH (FORMAT csv, HEADER true)
-- \copy kiosk_sessions FROM 'data/raw/kiosk_sessions.csv' WITH (FORMAT csv, HEADER true)
