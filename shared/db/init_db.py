"""Create tables and optionally seed baseline data."""

import logging

from sqlalchemy.orm import Session

from shared.models import Base, User
from shared.db.session import engine, SessionLocal
from shared.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def create_tables() -> None:
    """Create all tables if they do not exist."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured")


def seed_demo_users(db: Session) -> None:
    """Insert a small set of deterministic demo users for load tests."""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    demo_users = [
        ("alice@example.com", "alice", "password123", "Alice Demo"),
        ("bob@example.com", "bob", "password123", "Bob Demo"),
        ("carol@example.com", "carol", "password123", "Carol Demo"),
        ("dave@example.com", "dave", "password123", "Dave Demo"),
        ("eve@example.com", "eve", "password123", "Eve Demo"),
    ]
    for email, username, password, full_name in demo_users:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            continue
        user = User(
            email=email,
            username=username,
            hashed_password=pwd_context.hash(password),
            full_name=full_name,
            is_active=True,
        )
        db.add(user)
    db.commit()
    logger.info("Demo users seeded")


def init_database(seed: bool = True) -> None:
    create_tables()
    if seed:
        db = SessionLocal()
        try:
            seed_demo_users(db)
        finally:
            db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_database(seed=True)
