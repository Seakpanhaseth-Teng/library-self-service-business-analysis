"""Generate two academic years of synthetic library data (September 2024 to August 2026).

The self-service kiosks start on 1 September 2025, so the first year is the "before" period.
Writes CSV files to data/raw/ and loads them into data/library.db. Fixed seed.

    python generate_data.py

The business scenario (trends and events) is set in src/scenario.py.
"""
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW, DB = ROOT / "data" / "raw", ROOT / "data" / "library.db"
sys.path.insert(0, str(ROOT / "src"))
import scenario as pp  # noqa: E402

START, END = pd.Timestamp("2024-09-01"), pd.Timestamp("2026-08-31")
CLOSED = pd.to_datetime(["2024-10-01", "2024-10-02", "2024-10-03", "2024-11-14", "2024-11-15", "2025-04-14",
                         "2025-04-15", "2025-04-16", "2025-09-22", "2025-09-23", "2025-11-04", "2025-11-05",
                         "2025-11-06", "2026-04-14", "2026-04-15", "2026-04-16"])
LOANS_PER_DAY = 82
FINE_PER_DAY, FINE_CAP = 500, 20_000                     # KHR
rng = np.random.default_rng(20260831)

SURNAMES = "Sok Chan Chea Heng Kim Lim Ly Mao Meas Nov Ouk Pech Pen Phan Prak Ros Sam Seng Som Sun Tep Touch Uy Yim Keo Kong".split()
FEMALE = "Sreymom Sreypov Bopha Chanthy Kunthea Maly Phalla Rachana Socheata Sophea Theary Davy Leakhena Pisey Thida".split()
MALE = "Dara Kosal Makara Narith Phirun Piseth Rithy Samnang Sopheak Sovann Veasna Vibol Virak Visal Vuthy".split()
TOPICS = {
    "Computing": ["Programming", "Databases", "Networks", "Web Development", "Operating Systems", "Cyber Security"],
    "Data and AI": ["Data Analysis", "Machine Learning", "Statistics", "Data Visualization", "Business Intelligence"],
    "Engineering": ["Mechanics", "Circuits", "Structures", "Materials", "Thermodynamics", "Surveying"],
    "Business": ["Accounting", "Marketing", "Finance", "Management", "Economics", "Supply Chains"],
    "Law": ["Contract Law", "Civil Law", "Public Policy", "International Law"],
    "Languages": ["English Grammar", "Academic Writing", "Khmer Literature", "Chinese", "Public Speaking"],
    "Education": ["Teaching Methods", "Child Psychology", "Curriculum Design", "Assessment"],
    "Design": ["Architecture", "Drawing", "Urban Planning", "Interior Design"],
    "Fiction": ["Short Stories", "Novels", "Folk Tales", "Mystery Stories"],
}
FORMS = ["Introduction to {}", "{}: Theory and Practice", "Essentials of {}", "{} in Southeast Asia", "Advanced {}",
         "A Student Guide to {}", "{} Explained", "Principles of {}", "Modern {}", "{} Workbook"]


def cdf(weights):
    return np.cumsum(weights) / np.sum(weights)


def draw(table):
    """Pick one position from a cumulative distribution (much faster than rng.choice)."""
    return min(int(np.searchsorted(table, rng.random(), side="right")), len(table) - 1)


def make_students(n=3200):
    gender = rng.choice(["F", "M"], n, p=[.54, .46])
    first = np.where(gender == "F", rng.choice(FEMALE, n), rng.choice(MALE, n))
    names = list(pp.FACULTIES)
    return pd.DataFrame({
        "student_id": np.arange(1, n + 1), "full_name": [f"{a} {b}" for a, b in zip(rng.choice(SURNAMES, n), first)],
        "gender": gender, "faculty": rng.choice(names, n, p=[pp.FACULTIES[f][0] for f in names]),
        "study_shift": rng.choice(["Morning", "Afternoon", "Evening"], n, p=[.44, .30, .26]),
        "entry_year": rng.choice([2021, 2022, 2023, 2024, 2025], n, p=[.12, .20, .24, .25, .19])})


def make_books():
    rows = []
    for category, topics in TOPICS.items():
        for topic in topics:
            for form in FORMS:
                for volume in (1, 2, 3):
                    title = form.format(topic) + (f", Volume {volume}" if volume > 1 else "")
                    short = rng.random() < 0.4 and category != "Fiction"
                    rows.append((len(rows) + 1, title, category, 7 if short else 14))
    return pd.DataFrame(rows, columns=["book_id", "title", "category", "loan_period_days"])


def make_loans(students, books):
    days = pd.date_range(START, END)
    days = days[(days.day_of_week < 6) & ~days.isin(CLOSED)]
    popularity = rng.lognormal(0, 0.5, len(books))
    shelf = {k: (g.index.to_numpy(), cdf(popularity[g.index])) for k, g in books.groupby(["category", "loan_period_days"])}
    cats = list(pp.CATEGORIES)
    hour_tables = [(list(h), cdf(np.array(list(h.values())))) for h in (
        pp.HOUR_COUNTER, pp.HOUR_EVENING_STUDENT, {h: v for h, v in pp.HOUR_COUNTER.items() if h < 12})]
    activity = rng.gamma(1.6, 1, len(students))
    faculty, shift, entry = (students[c].to_numpy() for c in ("faculty", "study_shift", "entry_year"))
    rows = []
    for day in days:
        live = day >= pd.Timestamp(pp.LAUNCH)
        t = (day - START).days / 365
        enrolled = (entry <= day.year - (day.month < 9)) & (entry > day.year - 4 - (day.month < 9))
        # Evening students are rarely free while the counter is open.
        access = np.where(shift == "Evening", 0.45 + (pp.EVENING_UNLOCK * pp.kiosk_share("ICT", np.datetime64(day)) if live else 0), 1.0)
        w = activity * enrolled * access
        n = rng.poisson(LOANS_PER_DAY * pp.MONTH[day.month] * (0.45 if day.day_of_week == 5 else 1) * w.sum() / 3600)
        taste = {f: cdf(np.array([a * (1 + g) ** t * pp.FACULTY_TASTE[f].get(c, 1) for c, (a, g) in pp.CATEGORIES.items()]))
                 for f in pp.FACULTIES}
        shares = {f: pp.kiosk_share(f, np.datetime64(day)) for f in pp.FACULTIES}
        for s in rng.choice(len(students), n, p=w / w.sum()):
            f = faculty[s]
            c = cats[draw(taste[f])]
            period = 7 if rng.random() < pp.FACULTIES[f][1] and c != "Fiction" else 14
            pool, pool_cdf = shelf[c, period]
            b = pool[draw(pool_cdf)]
            share = shares[f]
            late_visit = live and shift[s] == "Evening" and day.day_of_week < 5 and rng.random() < 0.62 * min(1, share * 1.6)
            hours, hours_cdf = hour_tables[2 if day.day_of_week == 5 else 1 if late_visit else 0]
            hour = hours[draw(hours_cdf)]
            kiosk = hour >= 17 or rng.random() < share
            wait = rng.exponential(14) if kiosk else rng.gamma(2, pp.counter_wait(hour, day.month, share) / 2)
            when = day + pd.Timedelta(hours=hour, minutes=int(rng.integers(60)), seconds=int(rng.integers(60)))
            rows.append((s + 1, b + 1, when, day + pd.Timedelta(days=period), "Kiosk" if kiosk else "Counter", int(wait), period))
    df = pd.DataFrame(rows, columns=["student_id", "book_id", "borrowed_at", "due_date", "channel", "wait_seconds", "period"])
    df = df.sort_values("borrowed_at", ignore_index=True)
    df.insert(0, "loan_id", df.index + 1)
    return df


def make_returns(loans):
    n = len(loans)
    late = rng.random(n) < loans.period.map(pp.OVERDUE).to_numpy()
    early = np.minimum(rng.geometric(0.28, n) - 1, loans.period.to_numpy() - 1)
    delay = np.where(late, 1 + rng.geometric(0.14, n), -early)
    back = loans.due_date + pd.to_timedelta(delay, "D")
    back += pd.to_timedelta((back.dt.day_of_week == 6).astype(int), "D")
    kiosk_day = loans.channel.eq("Kiosk").to_numpy()
    live = back >= pd.Timestamp(pp.LAUNCH)
    kiosk = live & (rng.random(n) < np.where(kiosk_day, 0.85, 0.22))
    hour = np.where(kiosk, rng.integers(7, 20, n), rng.integers(8, 17, n))
    when = back + pd.to_timedelta(hour * 3600 + rng.integers(0, 3600, n), "s")
    lost = rng.random(n) < 0.004
    df = pd.DataFrame({"loan_id": loans.loan_id, "returned_at": when, "channel": np.where(kiosk, "Kiosk", "Counter")})
    df = df[(when < END + pd.Timedelta(days=1)) & ~lost].sort_values("returned_at", ignore_index=True)
    df.insert(0, "return_id", df.index + 1)
    return df


def make_fines(loans, returns):
    r = returns.merge(loans[["loan_id", "due_date"]], on="loan_id")
    r["late"] = (r.returned_at.dt.normalize() - r.due_date).dt.days
    r = r[r.late > 0].reset_index(drop=True)
    paid = r.returned_at.dt.normalize() + pd.to_timedelta(rng.geometric(0.12, len(r)) - 1, "D")
    paid = paid.where((rng.random(len(r)) < 0.71) & (paid <= END))
    return pd.DataFrame({"fine_id": np.arange(1, len(r) + 1), "loan_id": r.loan_id,
                         "amount_khr": (r.late * FINE_PER_DAY).clip(upper=FINE_CAP), "paid_date": paid})


def make_sessions(loans, returns):
    borrow = loans.loc[loans.channel == "Kiosk", ["loan_id", "borrowed_at"]].set_axis(["loan_id", "at"], axis=1).assign(action="Borrow")
    back = returns.loc[returns.channel == "Kiosk", ["loan_id", "returned_at"]].set_axis(["loan_id", "at"], axis=1).assign(action="Return")
    look = borrow.sample(frac=0.22, random_state=3).assign(action="Check account", loan_id=pd.NA)
    look["at"] += pd.to_timedelta(rng.integers(-5000, 5000, len(look)), "s")
    ok = pd.concat([borrow, back, look], ignore_index=True)
    third = (ok["at"] >= pd.Timestamp(pp.KIOSK_3)).to_numpy()
    u = rng.random(len(ok))
    ok["kiosk_id"] = np.where(third, np.select([u < .36, u < .68], ["K1", "K2"], "K3"), np.where(u < .54, "K1", "K2"))
    ok["outcome"], ok["error_type"] = "Completed", None
    ok["duration_seconds"] = rng.gamma(6, 9, len(ok)).astype(int) + 15
    # A failed attempt happens just before the student tries again and succeeds.
    p = ok.kiosk_id.map(pp.FAILURE).to_numpy()
    failed = ok[(rng.random(len(ok)) < p / (1 - p)) & (ok.action != "Check account")].copy()
    failed["at"] -= pd.to_timedelta(rng.integers(40, 160, len(failed)), "s")
    bad = failed.kiosk_id.eq(pp.BAD_KIOSK).to_numpy()
    v = rng.random(len(failed))
    failed["error_type"] = np.where(bad & (v < .83), "Barcode not read", np.select([v < .4, v < .75], ["Card not read", "Barcode not read"], "Network timeout"))
    failed["outcome"], failed["loan_id"] = "Failed", pd.NA
    failed["duration_seconds"] = rng.gamma(5, 14, len(failed)).astype(int) + 20
    quit_ = ok.sample(frac=0.03, random_state=5).assign(outcome="Abandoned", loan_id=pd.NA)
    df = pd.concat([ok, failed, quit_]).sort_values("at", ignore_index=True)
    df["loan_id"] = df.loan_id.astype("Int64")
    df = df.rename(columns={"at": "started_at"})
    df.insert(0, "session_id", df.index + 1)
    return df[["session_id", "kiosk_id", "started_at", "action", "outcome", "error_type", "duration_seconds", "loan_id"]]


def main():
    students, books = make_students(), make_books()
    loans = make_loans(students, books)
    returns = make_returns(loans)
    tables = {"students": students, "books": books, "loans": loans.drop(columns="period"), "returns": returns,
              "fines": make_fines(loans, returns), "kiosk_sessions": make_sessions(loans, returns)}
    tables["loans"] = tables["loans"].assign(due_date=loans.due_date.dt.strftime("%Y-%m-%d"))
    tables["fines"]["paid_date"] = tables["fines"].paid_date.dt.strftime("%Y-%m-%d")
    RAW.mkdir(parents=True, exist_ok=True)
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
    for name, df in tables.items():
        df.to_csv(RAW / f"{name}.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
        pd.read_csv(RAW / f"{name}.csv", low_memory=False).to_sql(name, con, if_exists="append", index=False)
        print(f"{name:<16}{len(df):>8,} rows")
    problems = con.execute("PRAGMA foreign_key_check").fetchall()
    con.commit()
    con.close()
    if problems:
        raise SystemExit(f"Foreign key problems: {problems[:5]}")
    print(f"\nDatabase: {DB.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
