"""Payments business logic – shared across all architectures."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from shared.models import Payment, User
from shared.schemas.payments import PaymentCreate, PaymentStatusUpdate, PaymentResponse


def create_payment(db: Session, data: PaymentCreate) -> PaymentResponse:
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise ValueError(f"User {data.user_id} not found")

    payment = Payment(
        user_id=data.user_id,
        amount=data.amount,
        currency=data.currency.upper(),
        status="pending",
        description=data.description,
        external_ref=f"sim_{uuid.uuid4().hex[:16]}",
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return PaymentResponse.model_validate(payment)


def get_payment(db: Session, payment_id: int) -> Optional[PaymentResponse]:
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        return None
    return PaymentResponse.model_validate(payment)


def update_payment_status(
    db: Session, payment_id: int, data: PaymentStatusUpdate
) -> PaymentResponse:
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise ValueError(f"Payment {payment_id} not found")
    payment.status = data.status
    db.commit()
    db.refresh(payment)
    return PaymentResponse.model_validate(payment)
