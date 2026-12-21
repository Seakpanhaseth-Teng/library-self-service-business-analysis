# KPI definitions

Baseline = academic year 2024-25. Targets come from the objectives in [BRD.md](BRD.md).

| KPI | Formula | Data source | Owner | Baseline | Target |
|---|---|---|---|---|---|
| **Kiosk share** | Loans made at a kiosk / all loans | `loans.channel` | University Librarian | 0% | 60% by June 2026 |
| **Peak counter wait** | Average `wait_seconds` / 60, for counter loans at 12:00-13:59 and 16:00-16:59 | `loans` | Counter supervisor | 6.7 min | 4 min or less |
| **Long waits** | Counter loans in the same hours with a wait over 5 minutes / all counter loans in those hours | `loans` | Counter supervisor | 54% | 20% or less |
| **Overdue rate** | Loans returned after the due date, or still out past it / loans due at least 7 days ago | `loans`, `returns` | Circulation librarian | 15.5% | 12% or less |
| **Kiosk success rate** | Completed sessions / all sessions, **for each kiosk** | `kiosk_sessions.outcome` | IT department | Not available | 95% or more |
| **Evening access** | Loans by evening students / evening students who borrowed at least once, per year | `loans`, `students` | University Librarian | 5.2 | 8 or more |
| **Fine collection rate** | Fines paid / fines issued, by count | `fines` | Finance office | Measure first | 85% or more |

## Rules for using these KPIs
- **Use the last full term for kiosk share.** A yearly average includes the launch months and looks too low.
- **Wait for loans to mature.** A loan that is not due yet cannot be late. Leave out recent loans from the overdue rate.
- **Report success by kiosk.** One broken machine disappears inside an average.
- **Adoption is not the goal.** Kiosk share matters only if waiting time and access improve too.
