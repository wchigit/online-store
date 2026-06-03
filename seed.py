from __future__ import annotations

import hashlib
from decimal import Decimal

from sqlalchemy import select

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import Category, Order, OrderItem, OrderStatus, Product, User


def hash_password(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def seed() -> None:
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        existing_categories = db.scalar(select(Category.id))
        if existing_categories is None:
            categories = [
                Category(name="Electronics", description="Devices, gadgets, and accessories."),
                Category(name="Home", description="Practical essentials for every room."),
                Category(name="Fitness", description="Gear to support active routines."),
            ]
            db.add_all(categories)
            db.flush()
        else:
            categories = db.scalars(select(Category).order_by(Category.id.asc())).all()

        if db.scalar(select(Product.id)) is None:
            category_map = {category.name: category for category in categories}
            db.add_all(
                [
                    Product(
                        name="Noise-Cancelling Headphones",
                        description="Wireless over-ear headphones with 30-hour battery life.",
                        price=Decimal("199.99"),
                        stock_quantity=15,
                        category_id=category_map["Electronics"].id,
                        image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80",
                    ),
                    Product(
                        name="Smart Desk Lamp",
                        description="LED lamp with touch controls and USB charging port.",
                        price=Decimal("49.99"),
                        stock_quantity=25,
                        category_id=category_map["Home"].id,
                        image_url="https://images.unsplash.com/photo-1519710164239-da123dc03ef4?auto=format&fit=crop&w=900&q=80",
                    ),
                    Product(
                        name="Yoga Mat Pro",
                        description="High-grip mat with extra cushioning for daily practice.",
                        price=Decimal("39.99"),
                        stock_quantity=40,
                        category_id=category_map["Fitness"].id,
                        image_url="https://images.unsplash.com/photo-1506629905607-d9d57eea5fce?auto=format&fit=crop&w=900&q=80",
                    ),
                    Product(
                        name="Portable Speaker",
                        description="Compact Bluetooth speaker with deep bass and water resistance.",
                        price=Decimal("89.99"),
                        stock_quantity=18,
                        category_id=category_map["Electronics"].id,
                        image_url="https://images.unsplash.com/photo-1589003077984-894e133dabab?auto=format&fit=crop&w=900&q=80",
                    ),
                ]
            )

        demo_user = db.scalar(select(User).where(User.email == settings.default_user_email))
        if demo_user is None:
            demo_user = User(
                email=settings.default_user_email,
                name="Demo Shopper",
                password_hash=hash_password("password123"),
            )
            db.add(demo_user)
            db.flush()

        second_user = db.scalar(select(User).where(User.email == "alex@example.com"))
        if second_user is None:
            db.add(
                User(
                    email="alex@example.com",
                    name="Alex Buyer",
                    password_hash=hash_password("password123"),
                )
            )

        db.commit()

        if db.scalar(select(Order.id)) is None:
            products = db.scalars(select(Product).order_by(Product.id.asc())).all()
            if len(products) >= 2:
                order = Order(
                    user_id=demo_user.id,
                    status=OrderStatus.confirmed,
                    total_amount=products[0].price + products[1].price,
                )
                order.items.extend(
                    [
                        OrderItem(product_id=products[0].id, quantity=1, unit_price=products[0].price),
                        OrderItem(product_id=products[1].id, quantity=1, unit_price=products[1].price),
                    ]
                )
                db.add(order)
                db.commit()


if __name__ == "__main__":
    seed()
    print("Seed completed.")
