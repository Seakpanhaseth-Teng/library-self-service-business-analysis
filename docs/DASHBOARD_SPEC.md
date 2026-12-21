# Dashboard specification: library service monitor

| | |
|---|---|
| **Users** | University Librarian (monthly), counter supervisor and IT (weekly) |
| **Decisions** | Staffing by hour, kiosk repairs, promotion by faculty, loan rules |
| **KPI definitions** | [KPIs.md](KPIs.md) |

## Data model
Use `loans` as the main fact table, linked to `students`, `books` and a date table (make it in Power BI with `CALENDAR`). Link `returns` and `fines` to `loans` on `loan_id`, one-to-one. Keep `kiosk_sessions` as a second fact table linked to the date table. Add `borrowed_date` and `hour` columns to `loans` in Power Query.

## Page 1: Is the service working?
| Visual | Fields | Notes |
|---|---|---|
| 5 cards | Kiosk share, peak counter wait, overdue rate, kiosk success rate, evening access | Each with its target and a met / not met label |
| Line chart | Month by kiosk share | Add the 60% target line |
| Column chart | Month by loans, this year and last year | Compares the same point in the exam calendar |

## Page 2: Who uses it, and when?
| Visual | Fields | Notes |
|---|---|---|
| Heatmap (matrix) | Rows: hour. Columns: weekday. Value: loans | One colour, light to dark |
| Bar chart | Faculty by kiosk share | Use the last full term |
| Bar chart | Category by loans, and change from last year | |
| Clustered bar | Study shift by loans per borrower, before and after | |

## Page 3: What needs fixing?
| Visual | Fields | Notes |
|---|---|---|
| Matrix | Rows: kiosk. Columns: error type. Value: failed sessions | Plus success rate for each kiosk |
| Matrix | Rows: faculty. Columns: loan period. Value: overdue rate | Read this before comparing faculties |
| Table | Open overdue loans: faculty, title, days late | Use student ID, not name |

## Design rules
One highlight colour with grey for comparison. Status always has a word next to the colour. Chart titles state the finding. No pie charts or double axes.

## Before you call it finished
- [ ] KPI values match your notebook
- [ ] The page works for one faculty and for all
- [ ] Screenshots are saved in `docs/images/` and shown in the README
