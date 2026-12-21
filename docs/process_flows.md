# Process flows

These flows show what happens today and what the new system changes.

## 1. Borrowing: current state
```mermaid
flowchart TD
    A([Student finds a book]) --> B{Is the counter open?}
    B -- No --> C([Student leaves without the book])
    B -- Yes --> D[Student waits in the queue]
    D --> E[Staff check the student card]
    E --> F{Allowed to borrow?}
    F -- No --> G[Staff explain the reason]
    G --> H([Book stays in the library])
    F -- Yes --> I[Staff scan the book and stamp the due date]
    I --> J([Student leaves with the book])
```
**Pain points:** the queue at busy hours, no service after 17:00, and staff time spent on routine scanning.

## 2. Borrowing: future state
```mermaid
flowchart TD
    A([Student finds a book]) --> B[Scan student card at the kiosk]
    B --> C{Card accepted?}
    C -- No --> S[Ask staff for help]
    C -- Yes --> D{Allowed to borrow?}
    D -- No --> E[Screen explains the reason]
    E --> F([Book stays in the library])
    D -- Yes --> G[Scan the book barcode]
    G --> H{Barcode read?}
    H -- No, first time --> G
    H -- No, second time --> S
    H -- Yes --> I[System records the loan and due date]
    I --> J[Receipt is printed or emailed]
    J --> K([Student leaves with the book])
    S --> L[Staff finish the loan at the counter]
    L --> K
```
**What changes:** no queue for routine loans, service until 20:00, and a clear path to staff when something fails.

## 3. Returning: current and future state
```mermaid
flowchart LR
    subgraph Current
        A1([Student brings book]) --> A2[Wait in queue] --> A3[Staff scan book] --> A4{Late?}
        A4 -- Yes --> A5[Staff calculate fine by hand] --> A6[Book goes to shelf]
        A4 -- No --> A6
    end
    subgraph Future
        B1([Student brings book]) --> B2[Scan book at kiosk] --> B3[Loan closes at once] --> B4{Late?}
        B4 -- Yes --> B5[System calculates and shows fine] --> B6[Book goes to shelf]
        B4 -- No --> B6
    end
```

## 4. Overdue handling: current state
```mermaid
flowchart TD
    A([Due date passes]) --> B[Nothing happens until the book comes back]
    B --> C[Staff notice the late date]
    C --> D[Staff calculate the fine by hand]
    D --> E([Student pays or promises to pay])
```

## 5. Overdue handling: future state
```mermaid
flowchart TD
    A([2 days before the due date]) --> B[System sends a reminder]
    B --> C{Returned on time?}
    C -- Yes --> D([Loan closed, no fine])
    C -- No --> E[System sends an overdue notice on day 1]
    E --> F[Fine grows by KHR 500 a day, up to KHR 20,000]
    F --> G{Returned within 30 days?}
    G -- Yes --> H[Fine is added to the account]
    H --> I([Finance office collects the fine])
    G -- No --> J[Borrowing is blocked and staff contact the student]
```
