"""Order and OrderItem ORM models."""
from datetime import datetime
from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from backend.database.connection import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_number = Column(String(32), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    order_type = Column(Enum("dine_in", "takeaway", "delivery", name="order_type_enum"), nullable=False, default="dine_in")
    table_number = Column(String(20), nullable=True)
    status = Column(
        Enum("pending", "confirmed", "preparing", "ready", "completed", "cancelled", name="order_status_enum"),
        nullable=False,
        default="pending",
        index=True,
    )
    subtotal = Column(Numeric(10, 2), nullable=False)
    discount_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    tax_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    total_amount = Column(Numeric(10, 2), nullable=False)
    promo_code = Column(String(40), nullable=True)
    payment_method = Column(Enum("card", "upi", "cash", name="payment_method_enum"), nullable=False, default="card")
    payment_status = Column(Enum("pending", "paid", "refunded", name="payment_status_enum"), nullable=False, default="paid")
    special_instructions = Column(Text, nullable=True)
    estimated_prep_minutes = Column(Integer, nullable=False, default=10)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    product_name = Column(String(140), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    line_total = Column(Numeric(10, 2), nullable=False)
    notes = Column(String(255), nullable=True)

    order = relationship("Order", back_populates="items")
    product = relationship("Product")
