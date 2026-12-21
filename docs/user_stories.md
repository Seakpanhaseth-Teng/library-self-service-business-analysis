# User stories

Each story links to requirements in [BRD.md](BRD.md).

## US-01 Borrow without waiting (FR-01, FR-02, FR-05)
**As a** student, **I want** to borrow a book at a kiosk **so that** I do not have to queue.

- **Given** I have a valid card and no block, **when** I scan my card and a book, **then** the loan is recorded and I see the due date.
- **Given** the loan is recorded, **when** I choose a receipt, **then** it is printed or emailed to me.

## US-02 Understand a refusal (FR-03)
**As a** student, **I want** to know why I cannot borrow **so that** I can fix the problem.

- **Given** I have reached my loan limit, **when** I scan a book, **then** no loan is made and the screen shows the limit and my current loans.
- **Given** my unpaid fines are above the limit, **when** I scan my card, **then** the screen shows the amount and where to pay.

## US-03 Return a book quickly (FR-04, FR-06)
**As a** student, **I want** to return a book at a kiosk **so that** my loan closes immediately.

- **Given** I have an open loan, **when** I scan the book, **then** the loan closes with today's date.
- **Given** the book is 3 days late, **when** I return it, **then** the screen shows a fine of KHR 1,500.
- **Given** the book is 60 days late, **when** I return it, **then** the fine is KHR 20,000 and not more.

## US-04 Borrow after class (FR-02, NFR-01)
**As an** evening student, **I want** to borrow after 17:00 **so that** I have the same access as daytime students.

- **Given** it is 18:30 on a weekday, **when** I use a kiosk, **then** I can borrow and return as normal.

## US-05 Remember the due date (FR-07, FR-08)
**As a** student, **I want** a reminder before my book is due **so that** I avoid a fine.

- **Given** my loan is due in 2 days, **when** the daily job runs, **then** I receive one reminder with the title and date.
- **Given** I already returned the book, **when** the daily job runs, **then** I receive nothing.

## US-06 Get help when a scan fails (FR-09)
**As a** student, **I want** clear help when a barcode does not scan **so that** I am not stuck.

- **Given** a barcode fails once, **when** the screen asks me, **then** I can try again.
- **Given** it fails twice, **when** the second scan ends, **then** the screen sends me to staff and the failure is recorded.

## US-07 Finish a loan for a student (FR-09)
**As a** counter staff member, **I want** to complete a loan that failed at a kiosk **so that** the student leaves with the book.

- **Given** a kiosk session failed, **when** I scan the same card and book, **then** one loan is recorded, not two.

## US-08 See how the service is used (FR-10, FR-11)
**As the** University Librarian, **I want** a monthly usage report **so that** I can plan staff and kiosks.

- **Given** the month has ended, **when** I open the report, **then** I see loans by channel, hour and faculty, and the success rate of each kiosk.
- **Given** one kiosk is below 95% success, **when** I open the report, **then** it is clearly marked with its main error.

## US-09 Set loan rules (FR-03, FR-06)
**As a** librarian, **I want** to change loan periods and fines **so that** rules can improve without new software.

- **Given** I change the textbook period from 7 to 10 days, **when** a student borrows a textbook, **then** the new period applies, and existing loans keep their old due date.
