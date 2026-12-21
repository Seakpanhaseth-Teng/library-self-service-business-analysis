# Data dictionary

Period: **1 September 2024 to 31 August 2026**, two academic years. Kiosks started on **1 September 2025**. All data is synthetic. Files are in `data/raw/`, and the same tables are in `data/library.db`.

```mermaid
erDiagram
    students ||--o{ loans : borrows
    books    ||--o{ loans : "is borrowed in"
    loans    ||--o| returns : "is closed by"
    loans    ||--o| fines : "may create"
    loans    |o--o{ kiosk_sessions : "is recorded in"
```

## students
| Column | Meaning |
|---|---|
| student_id | Primary key |
| full_name, gender | Synthetic details |
| faculty | ICT, Engineering, Business, Architecture, Law or Education |
| study_shift | Morning, Afternoon or Evening classes |
| entry_year | Year the student started. Programmes last 4 years |

## books
| Column | Meaning |
|---|---|
| book_id, title, category | Book details |
| loan_period_days | **7** for high-demand textbooks, **14** for the rest |

## loans: one row per book borrowed
| Column | Meaning |
|---|---|
| loan_id, student_id, book_id | Keys |
| borrowed_at | Date and time |
| due_date | Last day to return without a fine |
| channel | Counter or Kiosk |
| wait_seconds | Time in the queue before being served, from the ticket system |

## returns: one row per returned book
| Column | Meaning |
|---|---|
| return_id, loan_id | Keys. **No row means the book is still out or lost** |
| returned_at, channel | When and where it came back |

## fines: one row per late return
| Column | Meaning |
|---|---|
| fine_id, loan_id | Keys |
| amount_khr | KHR 500 per day late, up to KHR 20,000 |
| paid_date | Empty means not paid yet |

## kiosk_sessions: one row per use of a kiosk
| Column | Meaning |
|---|---|
| session_id, kiosk_id | Keys. K1 and K2 from the launch, K3 from 16 February 2026 |
| started_at, duration_seconds | Time and length |
| action | Borrow, Return or Check account |
| outcome | Completed, Failed or Abandoned |
| error_type | Filled when the session failed |
| loan_id | Filled when a borrow or return was completed |

## Opening hours
| | Weekdays | Saturday |
|---|---|---|
| Counter | 08:00-17:00 | 08:00-12:00 |
| Kiosks | 07:00-20:00 | 08:00-12:00 |

## Simplifications
There are no renewals, reservations or limits on copies. Student numbers are almost the same in both years.
