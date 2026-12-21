# Library Self-Service System: Business Analysis and Evaluation

**Could self-service kiosks give university students faster and fairer access to books, and did they deliver after launch?**

| | |
|---|---|
| **Domain** | Higher education, service operations |
| **Data** | 50,000 loans, 2,700 borrowers a year and 37,000 kiosk sessions over two academic years (2024-25 and 2025-26) |
| **Tools** | Business analysis (BRD, process flows, user stories, KPIs), SQL, Python (pandas, matplotlib), Power BI design |
| **Deliverables** | Business requirements document, process flows, user stories, KPI definitions, evaluation analysis, presentation outline |
| **Relevant roles** | Business Analyst, MIS Analyst, Data Analyst |

## Summary

A university library had long queues at its counter at lunchtime, and evening students could hardly borrow at all. This project covers the full business-analysis cycle: the **business case and requirements** for self-service kiosks, the **future processes**, **user stories with acceptance criteria**, **KPIs defined before launch**, and an **evaluation of the first year** against the targets.

| Objective (from the BRD) | Target by June 2026 | Result | Status |
|---|---|---|---|
| O1 Shorter queues at busy times | Average wait of 4 minutes or less | 6.7 → 4.8 minutes (long waits 54% → 37%) | Improved, target missed |
| O2 Move routine loans to self-service | 60% of loans at a kiosk | 60% reached in February, then 62 to 65% | Met |
| O3 Fair access for evening students | At least 8 loans per evening borrower a year | 5.2 → 11.1 | Met |
| O4 Fewer late returns | 12% of loans or fewer | 15.5% → 16.0% | Not met |

## Key findings

1. **Evening students gained most.** Loans per evening borrower more than doubled, and about a third of their loans are now made after 17:00, when the counter is closed.
2. **Adoption is uneven.** Kiosk use reached 84% in ICT but only 35% in Law and 39% in Education, so further growth must come from these two faculties.
3. **One faulty kiosk causes most failures.** Kiosk K2 fails 18.9% of sessions against under 4% for the others, mostly "barcode not read": a scanner problem, not a user problem.
4. **The late-return problem was misread.** Engineering looks worst (23% overdue), but 60% of its loans are 7-day textbook loans. Within each loan period every faculty is the same: about 31% overdue for 7-day loans and 11% for 14-day loans. The loan period drives late returns, not the students.
5. **Demand is changing.** Data and AI loans more than doubled (+111%). Fiction is the only category to fall (−26%).
6. **Not all growth is due to the kiosks.** Loans grew 29%, but there were also 9% more borrowers. Only 71% of fines are paid, leaving about KHR 9.1 million outstanding.

## Recommendations

1. **Repair or replace the K2 scanner now.**
2. **Test a 10-day loan period for textbooks for one term,** and compare the overdue rate.
3. **Interview Law and Education students,** then offer kiosk help at their busiest hours.
4. **Move one staff member to help at the kiosks between 12:00 and 14:00,** the daily peak.

## Charts

![Kiosk adoption against the 60% target](docs/images/kiosk_adoption.png)

![Overdue rate by faculty](docs/images/overdue_by_faculty.png)

![Overdue rate by loan period and faculty](docs/images/overdue_by_loan_period.png)

## Business analysis documents

| Document | What it contains |
|---|---|
| [Business requirements (BRD)](docs/BRD.md) | Problem with baseline numbers, objectives, scope, stakeholders, functional and non-functional requirements, risks |
| [Process flows](docs/process_flows.md) | Current and future processes as Mermaid diagrams |
| [User stories](docs/user_stories.md) | Stories for students, staff and managers, each with acceptance criteria and a link to an objective |
| [KPIs](docs/KPIs.md) | Each KPI with its definition, formula, data source, target and owner |
| [Dashboard specification](docs/DASHBOARD_SPEC.md) | Power BI pages to track the KPIs |
| [Presentation outline](docs/presentation_outline.md) | Results presentation for the University Librarian |

## Approach

1. **Started from the problem,** measuring the baseline: waiting time, access for evening students and late returns.
2. **Wrote testable requirements,** each linked to an objective, with user stories and acceptance criteria.
3. **Defined every KPI before launch,** with its data source and owner, so results could not be redefined afterwards.
4. **Compared results with targets,** and looked for hidden factors (such as loan period) before recommending changes.

## Repository structure

```
library-self-service-business-analysis/
├── data/raw/                  # students, books, loans, returns, fines, kiosk sessions
├── docs/                      # BRD, process flows, user stories, KPIs, dashboard spec, presentation outline, data dictionary
├── notebooks/analysis.ipynb   # evaluation against the business case, with charts
├── sql/
│   ├── schema.sql, postgres_schema.sql
│   └── analysis.sql           # evaluation questions, each answered and explained
├── src/
│   ├── sql_runner.py          # runs analysis.sql block by block
│   ├── run_checks.py          # 13 automated checks
│   └── scenario.py            # settings for the simulated data
└── generate_data.py
```

## Skills demonstrated

- **Requirements engineering:** BRD, scope, stakeholders, functional and non-functional requirements
- **Process modelling:** current and future state flows
- **Agile artefacts:** user stories with acceptance criteria
- **KPI design and benefits evaluation** against targets
- **Analysis:** SQL and Python, including spotting a hidden factor that reverses a first impression (Simpson's paradox)

## How to run

Requires Python 3.11 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows. On macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt

python generate_data.py          # rebuilds the data and the SQLite database (fixed seed: same result every time)
jupyter lab notebooks/analysis.ipynb
python src/run_checks.py         # automated checks of the results
```

## About the data

All data is synthetic, generated by `generate_data.py` with a fixed seed. It is designed to be realistic for Cambodia: romanized Khmer names, real provinces, riel and US dollars, +855 phone numbers. The business scenario behind it (trends, events and data problems) is set in `src/scenario.py`. No real people or organisations are included. The library, its stakeholders and the kiosk project are fictional.

## Limitations

- The evaluation compares two academic years, not a controlled test. Other changes could explain part of the growth.
- The reasons for low kiosk use in two faculties are unknown and need interviews.
