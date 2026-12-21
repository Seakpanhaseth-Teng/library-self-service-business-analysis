"""Automated checks: the SQL queries against the data and the scenario patterns.

    python src/run_checks.py [--show]
"""
import sys

import pandas as pd

import scenario as pp
from sql_runner import PROJECT, connect, run_all, titles

failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def main():
    con = connect()
    r = run_all(con)
    if "--show" in sys.argv:
        pd.set_option("display.width", 200, "display.max_columns", 30, "display.max_rows", 100)
        for key, title in titles().items():
            print(f"\n=== {key} {title}\n{r[key].to_string(index=False)}")
    raw = PROJECT / "data" / "raw"
    loans = pd.read_csv(raw / "loans.csv", parse_dates=["borrowed_at", "due_date"])
    returns = pd.read_csv(raw / "returns.csv", parse_dates=["returned_at"])
    fines = pd.read_csv(raw / "fines.csv")
    students = pd.read_csv(raw / "students.csv")

    print("Integrity (recalculated in pandas from the raw files)")
    x = loans.merge(returns[["loan_id", "returned_at"]], on="loan_id", how="left").merge(students, on="student_id")
    x["late"] = ~(x.returned_at.dt.normalize() <= x.due_date)
    rate = (100 * x[x.due_date <= "2026-08-24"].groupby("faculty").late.mean()).round(1)
    check("Overdue rate by faculty: SQL equals pandas", (rate - r["Q06"].set_index("faculty").overdue_pct).abs().max() < 0.11)
    check("No book returned before it was borrowed", (x.returned_at.isna() | (x.returned_at >= x.borrowed_at)).all())
    check("No kiosk loan before the launch", (loans.borrowed_at[loans.channel == "Kiosk"] >= pd.Timestamp(pp.LAUNCH)).all())
    check("The counter never lends after 17:00", (loans.borrowed_at[loans.channel == "Counter"].dt.hour < 17).all())
    days = x[x.returned_at.notna() & x.late].set_index("loan_id")
    days = (days.returned_at.dt.normalize() - days.due_date).dt.days
    expected = (days * 500).clip(upper=20_000)
    check("Every fine follows the rule", (fines.set_index("loan_id").amount_khr - expected).abs().max() == 0 and len(fines) == len(expected))

    print("\nScenario patterns")
    q = r["Q09"].kiosk_share_pct
    check("Q09 adoption rises, then levels off", q[0] < 20 and q[5:].min() > 58 and q[5:].max() - q[5:].min() < 8)
    q = r["Q10"].set_index("faculty").kiosk_share_pct
    check("Q10 two faculties stay far behind", set(q.nsmallest(2).index) == {"Law", "Education"} and q.nsmallest(2).max() < 45)
    check("Q06 Engineering looks worst", r["Q06"].faculty[0] == "Engineering")
    q = r["Q07"]
    check("Q07 the faculty gap disappears within a loan period", q.overdue_14_day_pct.max() - q.overdue_14_day_pct.min() < 2
          and q.overdue_7_day_pct.max() - q.overdue_7_day_pct.min() < 5)
    q = r["Q11"].set_index("kiosk_id").failed_pct
    check("Q11 one faulty kiosk", q.idxmax() == pp.BAD_KIOSK and q.max() > 4 * q.drop(pp.BAD_KIOSK).max())
    q = r["Q12"].set_index("study_shift")
    q = q.loans_per_borrower_after / q.loans_per_borrower_before
    check("Q12 evening students gain most", q.idxmax() == "Evening" and q["Evening"] > 1.5 and q.drop("Evening").max() < 1.1)
    q = r["Q08"].avg_wait_min
    check("Q08 queues shorter but target missed", 4 < q[1] < 0.85 * q[0])
    q = r["Q04"].set_index("category").change_pct
    check("Q04 fastest growth and decline", q.idxmax() == "Data and AI" and q.idxmin() == "Fiction")
    print(f"\n{'All checks passed.' if not failures else f'{failures} check(s) failed.'}")
    sys.exit(failures > 0)


if __name__ == "__main__":
    main()
