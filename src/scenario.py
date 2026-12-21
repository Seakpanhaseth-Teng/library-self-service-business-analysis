"""Settings and rules that create the business scenario."""
import numpy as np

LAUNCH = np.datetime64("2025-09-01")
KIOSK_3 = np.datetime64("2026-02-16")

# Faculty: (share of students, share of loans that are 7-day textbooks, kiosk ceiling)
FACULTIES = {
    "ICT": (0.22, 0.14, 0.82), "Engineering": (0.16, 0.62, 0.70), "Business": (0.27, 0.22, 0.62),
    "Architecture": (0.09, 0.30, 0.60), "Law": (0.12, 0.18, 0.30), "Education": (0.14, 0.14, 0.34),
}
# Overdue depends on the loan period, NOT on the faculty.
OVERDUE = {7: 0.31, 14: 0.105}

BAD_KIOSK = "K2"
FAILURE = {"K1": 0.04, "K2": 0.21, "K3": 0.04}

# Category: (weight in September 2024, yearly growth)
CATEGORIES = {
    "Computing": (0.17, 0.05), "Data and AI": (0.06, 0.75), "Engineering": (0.12, 0.0), "Business": (0.20, 0.0),
    "Law": (0.08, 0.0), "Languages": (0.11, 0.0), "Education": (0.09, 0.0), "Design": (0.06, 0.0), "Fiction": (0.11, -0.35),
}
FACULTY_TASTE = {
    "ICT": {"Computing": 5, "Data and AI": 5}, "Engineering": {"Engineering": 8}, "Business": {"Business": 5, "Data and AI": 1.5},
    "Architecture": {"Design": 9}, "Law": {"Law": 12}, "Education": {"Education": 6, "Languages": 3},
}
MONTH = {9: 0.85, 10: 1.15, 11: 1.15, 12: 1.20, 1: 1.65, 2: 0.70, 3: 1.10, 4: 0.75, 5: 1.25, 6: 1.60, 7: 0.35, 8: 0.25}
HOUR_COUNTER = {8: .6, 9: .8, 10: .9, 11: 1.2, 12: 2.2, 13: 1.5, 14: .8, 15: .9, 16: 1.9}
HOUR_EVENING_STUDENT = {16: 1.0, 17: 2.6, 18: 1.6, 19: 1.2}      # only possible at a kiosk after 17:00
EVENING_UNLOCK = 1.0                                             # extra demand once kiosks open late


def kiosk_share(faculty, when):
    """Share of daytime loans made at a kiosk: an S-curve that flattens at each faculty's ceiling."""
    weeks = (when - LAUNCH) / np.timedelta64(7, "D")
    if weeks < 0:
        return 0.0
    return FACULTIES[faculty][2] * (0.16 + 0.84 / (1 + np.exp(-(weeks - 13) / 4)))


def counter_wait(hour, month, kiosk_level):
    """Average queue in seconds. Demand moving to kiosks shortens the line."""
    peak = {12: 430, 13: 300, 16: 360, 11: 190}.get(hour, 90)
    return peak * (1.25 if month in (1, 6) else 1.0) * (1 - 0.75 * kiosk_level)
