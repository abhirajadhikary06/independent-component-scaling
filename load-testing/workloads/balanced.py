"""Balanced workload – relatively even request distribution across components."""

# Documented weights used by locustfile.ICSUser for LOCUST_WORKLOAD=balanced:
#   auth login: 2
#   auth get_user: 1
#   payments: 3
#   reporting: 5
#   notifications: 2
# Approx ratio ≈ 15% auth, 20% payments, 35% reporting, 15% notifications, rest get.

BALANCED_WEIGHTS = {
    "auth_login": 2,
    "auth_get_user": 1,
    "payments": 3,
    "reporting": 5,
    "notifications": 2,
}
