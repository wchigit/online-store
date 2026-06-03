from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Product

router = APIRouter(prefix="/api/products", tags=["products"])


def serialize_product(product: Product) -> dict:
    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": float(product.price),
        "stock_quantity": product.stock_quantity,
        "image_url": product.image_url,
        "category": product.category.name if product.category else None,
        "created_at": product.created_at.isoformat() if product.created_at else None,
    }


@router.get("")
def list_products(db: Session = Depends(get_db)) -> list[dict]:
    products = db.scalars(
        select(Product).options(selectinload(Product.category)).order_by(Product.created_at.desc())
    ).all()
    return [serialize_product(product) for product in products]


@router.get("/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)) -> dict:
    product = db.scalar(
        select(Product).options(selectinload(Product.category)).where(Product.id == product_id)
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_product(product)
