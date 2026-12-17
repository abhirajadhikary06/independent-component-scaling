"""
Sudden-burst workload profile.

Simulates a spike in reporting traffic followed by a return to normal.
In Locust this is approximated by time-based shape classes or by
running sequential load phases externally via run_experiment.sh.
"""

BURST_WEIGHTS = {
    "auth_login": 2,
    "auth_get_user": 1,
    "payments": 2,
    "reporting": 10,
    "notifications": 2,
}

# Suggested external phases (used by scripts/run_experiment.sh):
# Phase 1 (warm-up):  60s  @  5 users, balanced
# Phase 2 (burst):   120s  @ 50 users, reporting_heavy
# Phase 3 (cool-down): 60s @  5 users, balanced
