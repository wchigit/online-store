from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.database import get_db
from app.models import Order, OrderItem, Product, User

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


@router.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    products = db.scalars(
        select(Product).options(selectinload(Product.category)).order_by(Product.created_at.desc())
    ).all()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "products": products, "page_title": settings.app_name},
    )


@router.get("/products/{product_id}")
def product_detail(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = db.scalar(
        select(Product).options(selectinload(Product.category)).where(Product.id == product_id)
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return templates.TemplateResponse(
        "product_detail.html",
        {"request": request, "product": product, "page_title": product.name},
    )


@router.get("/cart")
def cart(request: Request):
    return templates.TemplateResponse(
        "cart.html",
        {"request": request, "page_title": "Your Cart"},
    )


@router.get("/orders")
def orders_page(request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == settings.default_user_email))
    if user is None:
        user = db.scalar(select(User).order_by(User.id.asc()))

    orders = []
    if user is not None:
        orders = db.scalars(
            select(Order)
            .options(
                selectinload(Order.items).selectinload(OrderItem.product),
                selectinload(Order.user),
            )
            .where(Order.user_id == user.id)
            .order_by(Order.created_at.desc())
        ).all()

    return templates.TemplateResponse(
        "orders.html",
        {
            "request": request,
            "orders": orders,
            "user": user,
            "page_title": "Orders",
        },
    )
