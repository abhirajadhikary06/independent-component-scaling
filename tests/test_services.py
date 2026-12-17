"""Unit tests for shared business services (architecture-independent)."""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from shared.models import Base, User
from shared.schemas.auth import UserRegister, UserLogin
from shared.schemas.payments import PaymentCreate, PaymentStatusUpdate
from shared.schemas.reporting import ReportGenerate
from shared.schemas.notifications import NotificationCreate
from shared.services import auth_service, payments_service, reporting_service, notifications_service


@pytest.fixture()
def db():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


def test_register_and_login(db):
    reg = UserRegister(
        email="test@example.com",
        username="tester",
        password="password123",
        full_name="Test User",
    )
    user = auth_service.register_user(db, reg)
    assert user.email == "test@example.com"
    assert user.id is not None

    token = auth_service.authenticate_user(
        db, UserLogin(email="test@example.com", password="password123")
    )
    assert token.access_token
    assert token.token_type == "bearer"

    fetched = auth_service.get_user_by_id(db, user.id)
    assert fetched is not None
    assert fetched.username == "tester"


def test_duplicate_email_rejected(db):
    reg = UserRegister(email="dup@example.com", username="user1", password="password123")
    auth_service.register_user(db, reg)
    with pytest.raises(ValueError, match="Email already registered"):
        auth_service.register_user(
            db, UserRegister(email="dup@example.com", username="user2", password="password123")
        )


def test_payment_lifecycle(db):
    user = auth_service.register_user(
        db, UserRegister(email="pay@example.com", username="payer", password="password123")
    )
    payment = payments_service.create_payment(
        db, PaymentCreate(user_id=user.id, amount="42.50", currency="USD")
    )
    assert payment.status == "pending"
    assert payment.external_ref is not None

    updated = payments_service.update_payment_status(
        db, payment.id, PaymentStatusUpdate(status="completed")
    )
    assert updated.status == "completed"

    fetched = payments_service.get_payment(db, payment.id)
    assert fetched is not None
    assert fetched.status == "completed"


def test_reporting_deterministic(db):
    user = auth_service.register_user(
        db, UserRegister(email="rep@example.com", username="reporter", password="password123")
    )
    r1 = reporting_service.generate_report(
        db, ReportGenerate(user_id=user.id, report_type="summary", intensity=1)
    )
    assert r1.status == "completed"
    assert r1.result is not None
    assert r1.compute_ms is not None
    assert r1.result["iterations"] > 0

    # Same intensity produces same structure (hash depends on report id, so different)
    r2 = reporting_service.generate_report(
        db, ReportGenerate(user_id=user.id, report_type="summary", intensity=1)
    )
    assert r2.status == "completed"
    assert r2.result["intensity"] == 1


def test_notification_delivery(db):
    user = auth_service.register_user(
        db, UserRegister(email="n@example.com", username="notifier", password="password123")
    )
    n = notifications_service.create_and_deliver(
        db,
        NotificationCreate(
            user_id=user.id,
            channel="email",
            subject="Hello",
            body="World",
        ),
    )
    assert n.status == "delivered"
    assert n.delivery_attempts == 1
