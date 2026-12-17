"""
Reporting-heavy workload – primary experimental profile.

Significantly higher proportion of reporting requests while keeping
other component traffic relatively stable. This exercises the hypothesis
that only the reporting component needs additional capacity.
"""

REPORTING_HEAVY_WEIGHTS = {
    "auth_login": 1,
    "auth_get_user": 1,
    "payments": 2,
    "reporting": 15,
    "notifications": 1,
}
