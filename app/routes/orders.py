from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.database import get_db
from app.models import Order, OrderItem, OrderStatus, Product, User

router = APIRouter(prefix="/api/orders", tags=["orders"])


class OrderItemInput(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class CreateOrderRequest(BaseModel):
    user_id: int | None = None
    items: list[OrderItemInput]


def get_default_user(db: Session) -> User:
    user = db.scalar(select(User).where(User.email == settings.default_user_email))
    if user is None:
        user = db.scalar(select(User).order_by(User.id.asc()))
    if user is None:
        raise HTTPException(status_code=404, detail="No users available. Run seed.py first.")
    return user


def serialize_order(order: Order) -> dict:
    return {
        "id": order.id,
        "user": {
            "id": order.user.id,
            "name": order.user.name,
            "email": order.user.email,
        },
        "status": order.status.value if isinstance(order.status, OrderStatus) else str(order.status),
        "total_amount": float(order.total_amount),
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "items": [
            {
                "id": item.id,
                "product_id": item.product_id,
                "product_name": item.product.name if item.product else None,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
            }
            for item in order.items
        ],
    }


@router.get("")
def list_orders(db: Session = Depends(get_db)) -> list[dict]:
    orders = db.scalars(
        select(Order)
        .options(
            selectinload(Order.user),
            selectinload(Order.items).selectinload(OrderItem.product),
        )
        .order_by(Order.created_at.desc())
    ).all()
    return [serialize_order(order) for order in orders]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_order(payload: CreateOrderRequest, db: Session = Depends(get_db)) -> dict:
    if not payload.items:
        raise HTTPException(status_code=400, detail="Order must include at least one item")

    user = db.get(User, payload.user_id) if payload.user_id else get_default_user(db)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    product_ids = [item.product_id for item in payload.items]
    products = db.scalars(select(Product).where(Product.id.in_(product_ids))).all()
    products_by_id = {product.id: product for product in products}

    if len(products_by_id) != len(set(product_ids)):
        raise HTTPException(status_code=404, detail="One or more products were not found")

    order = Order(user_id=user.id, status=OrderStatus.pending, total_amount=Decimal("0.00"))
    total = Decimal("0.00")

    for item in payload.items:
        product = products_by_id[item.product_id]
        if product.stock_quantity < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}",
            )
        product.stock_quantity -= item.quantity
        line_total = product.price * item.quantity
        total += line_total
        order.items.append(
            OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price,
            )
        )

    order.total_amount = total
    db.add(order)
    db.commit()
    db.refresh(order)

    created_order = db.scalar(
        select(Order)
        .options(
            selectinload(Order.user),
            selectinload(Order.items).selectinload(OrderItem.product),
        )
        .where(Order.id == order.id)
    )
    return serialize_order(created_order)
