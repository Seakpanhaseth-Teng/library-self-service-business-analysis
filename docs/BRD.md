# Business requirements document: library self-service system

| | |
|---|---|
| **Version** | 1.0 |
| **Sponsor** | University Librarian |
| **Prepared by** | Business Analyst |
| **Baseline period** | Academic year 2024-25 (September 2024 to August 2025) |

> This is a case study with synthetic data. The university, stakeholders and figures are fictional.

## 1. Background
Students borrow and return books only at the library counter. It opens 08:00 to 17:00 on weekdays and 08:00 to 12:00 on Saturdays. Staff scan every book, check the student's card and update the loan by hand.

The baseline data shows three problems:

| Problem | Evidence, 2024-25 |
|---|---|
| Long queues at busy times | Students wait 6.7 minutes on average at 12:00-13:59 and 16:00-16:59. 54% wait more than 5 minutes |
| Demand is concentrated | 47% of all loans happen in those three hours |
| Evening students have poor access | They borrow 5.2 books a year, about half as many as morning students (10.3) |

In the same year, 15.5% of loans were returned late.

## 2. Objectives
| # | Objective | Target by June 2026 |
|---|---|---|
| O1 | Shorten the counter queue at busy times | Average wait of 4 minutes or less |
| O2 | Move routine loans to self-service | 60% of loans at a kiosk |
| O3 | Give evening students fair access | At least 8 loans per evening borrower a year |
| O4 | Reduce late returns | 12% of loans or fewer |

## 3. Stakeholders
| Stakeholder | Interest | Role in the project |
|---|---|---|
| University Librarian | Service quality, budget | Sponsor, final approval |
| Counter staff | Workload, job changes | Subject experts, testers |
| Students | Fast and easy borrowing | Users, testers |
| IT department | Security, support, integration | Build and support |
| Finance office | Fine collection and records | Approves the fine process |
| Faculties | Access to textbooks | Consulted on loan rules |

## 4. Scope
**In scope:** borrowing, returning, checking an account, due-date reminders, calculating fines, usage reporting, and kiosks in the main library.

**Out of scope:** buying books, e-books, reserving rooms, paying fines at the kiosk, and other campuses.

## 5. Functional requirements
Priority uses MoSCoW: Must, Should, Could.

| ID | Requirement | Priority | Objective |
|---|---|---|---|
| FR-01 | A student can identify themselves with a student card | Must | O2 |
| FR-02 | A student can borrow a book by scanning its barcode | Must | O1, O2 |
| FR-03 | The system refuses a loan if the student has reached the loan limit or has unpaid fines above the limit, and explains why | Must | O2 |
| FR-04 | A student can return a book, and the loan closes at once | Must | O1 |
| FR-05 | The system shows and prints or emails the due date | Must | O4 |
| FR-06 | The system calculates a fine of KHR 500 per day late, up to KHR 20,000 per loan | Must | O4 |
| FR-07 | The system sends a reminder 2 days before the due date and 1 day after it | Should | O4 |
| FR-08 | A student can see their loans, due dates and fines | Should | O4 |
| FR-09 | If a scan fails twice, the system shows clear help and lets staff take over | Must | O2 |
| FR-10 | The system records every session: start, action, result, error and duration | Must | All |
| FR-11 | Librarians can see a usage report by month, hour, faculty and channel | Must | All |
| FR-12 | A student can renew a loan if nobody is waiting for the book | Could | O4 |

## 6. Non-functional requirements
| ID | Area | Requirement |
|---|---|---|
| NFR-01 | Availability | Kiosks work 99% of opening hours, 07:00 to 20:00 on weekdays |
| NFR-02 | Reliability | At least 95% of sessions end successfully, for each kiosk |
| NFR-03 | Speed | Borrowing one book takes less than 90 seconds |
| NFR-04 | Usability | Khmer and English screens. A new user can borrow without help |
| NFR-05 | Accessibility | Reachable from a wheelchair, with large text |
| NFR-06 | Security | The session closes after 30 seconds without action. No full student details on screen |
| NFR-07 | Privacy | Borrowing history is visible only to the student and authorized staff |
| NFR-08 | Recovery | If the network fails, the kiosk says so and never creates a half-finished loan |

## 7. Assumptions
- Every student has a working card and every book has a readable barcode.
- The building can stay open until 20:00 with security staff.
- Counter staff move to helping students and checking returns. No jobs are cut.

## 8. Constraints
- Two kiosks at launch on 1 September 2025, and a third in February 2026.
- The system must use the existing library database.
- Student data must stay on university servers.

## 9. Risks
| Risk | Likelihood | Impact | Response |
|---|---|---|---|
| Students keep using the counter | Medium | High | Staff guide students to kiosks in the first month. Track adoption by faculty |
| Old barcodes do not scan | Medium | High | Test a sample of 200 books before launch. Monitor errors by kiosk |
| Books leave without a loan | Low | High | Security gates check for active loans |
| Reminders are ignored | Medium | Medium | Measure late returns by loan period and adjust the rules |

## 10. Acceptance
The project is accepted when all Must requirements pass user testing, two weeks of live use show at least 95% successful sessions, and the sponsor signs off. Results are measured with the definitions in [KPIs.md](KPIs.md).
