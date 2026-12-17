"""Sales analytics, KPIs, and Pandas-powered CSV report generation."""
from datetime import date, datetime
from typing import Dict
import pandas as pd
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.category import Category
from backend.models.ingredient import Ingredient
from backend.models.order import Order, OrderItem
from backend.models.product import Product
from backend.models.reservation import Reservation
from backend.models.user import User
from backend.schemas.analytics import (
    CategoryRevenuePoint,
    DailyRevenuePoint,
    DashboardKPIs,
    TopProductPoint,
)


def compute_dashboard_kpis(db: Session) -> DashboardKPIs:
    today_start = datetime.combine(date.today(), datetime.min.time())

    non_cancelled = db.query(Order).filter(Order.status != "cancelled").all()
    today_orders_list = [o for o in non_cancelled if o.created_at >= today_start]

    today_revenue = round(sum(float(o.total_amount) for o in today_orders_list), 2)
    total_revenue = round(sum(float(o.total_amount) for o in non_cancelled), 2)
    avg_order_value = round(total_revenue / len(non_cancelled), 2) if non_cancelled else 0.0

    all_orders = db.query(Order).all()
    active_orders = sum(1 for o in all_orders if o.status in ("pending", "confirmed", "preparing", "ready"))

    status_breakdown: Dict[str, int] = {}
    order_type_breakdown: Dict[str, int] = {}
    for o in all_orders:
        status_breakdown[o.status] = status_breakdown.get(o.status, 0) + 1
        order_type_breakdown[o.order_type] = order_type_breakdown.get(o.order_type, 0) + 1

    pending_reservations = db.query(Reservation).filter(Reservation.status == "pending").count()
    low_stock_count = (
        db.query(Ingredient)
        .filter(Ingredient.current_stock <= Ingredient.reorder_level)
        .count()
    )
    total_customers = db.query(User).filter(User.role == "customer").count()

    # Daily revenue trend using Pandas
    if non_cancelled:
        df = pd.DataFrame(
            [
                {
                    "date": o.created_at.strftime("%Y-%m-%d"),
                    "revenue": float(o.total_amount),
                }
                for o in non_cancelled
            ]
        )
        grouped = df.groupby("date", as_index=False).agg(revenue=("revenue", "sum"), orders=("revenue", "count"))
        grouped = grouped.sort_values("date")
        daily_revenue = [
            DailyRevenuePoint(date=row["date"], revenue=round(float(row["revenue"]), 2), orders=int(row["orders"]))
            for _, row in grouped.iterrows()
        ]
    else:
        daily_revenue = []

    # Top products
    top_rows = (
        db.query(
            OrderItem.product_name,
            func.sum(OrderItem.quantity).label("qty"),
            func.sum(OrderItem.line_total).label("rev"),
        )
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.status != "cancelled")
        .group_by(OrderItem.product_name)
        .order_by(func.sum(OrderItem.line_total).desc())
        .limit(8)
        .all()
    )
    top_products = [
        TopProductPoint(product_name=r[0], quantity_sold=int(r[1] or 0), revenue=round(float(r[2] or 0), 2))
        for r in top_rows
    ]

    # Category revenue
    cat_rows = (
        db.query(
            Category.name,
            func.sum(OrderItem.line_total).label("rev"),
            func.count(func.distinct(Order.id)).label("orders"),
        )
        .join(Product, Product.category_id == Category.id)
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.status != "cancelled")
        .group_by(Category.name)
        .order_by(func.sum(OrderItem.line_total).desc())
        .all()
    )
    category_revenue = [
        CategoryRevenuePoint(category_name=r[0], revenue=round(float(r[1] or 0), 2), orders=int(r[2] or 0))
        for r in cat_rows
    ]

    return DashboardKPIs(
        today_revenue=today_revenue,
        total_revenue=total_revenue,
        active_orders=active_orders,
        today_orders=len(today_orders_list),
        pending_reservations=pending_reservations,
        low_stock_count=low_stock_count,
        total_customers=total_customers,
        avg_order_value=avg_order_value,
        status_breakdown=status_breakdown,
        order_type_breakdown=order_type_breakdown,
        daily_revenue=daily_revenue,
        top_products=top_products,
        category_revenue=category_revenue,
    )


def generate_csv_report(db: Session, report_type: str) -> str:
    """Generate CSV string via Pandas for downloadable admin reports."""
    if report_type == "orders":
        rows = db.query(Order).order_by(Order.created_at.desc()).all()
        data = [
            {
                "order_number": o.order_number,
                "user_id": o.user_id,
                "order_type": o.order_type,
                "table_number": o.table_number or "",
                "status": o.status,
                "subtotal": float(o.subtotal),
                "discount_amount": float(o.discount_amount),
                "tax_amount": float(o.tax_amount),
                "total_amount": float(o.total_amount),
                "payment_method": o.payment_method,
                "created_at": o.created_at.isoformat(),
            }
            for o in rows
        ]
        df = pd.DataFrame(data)
    elif report_type == "inventory":
        rows = db.query(Ingredient).order_by(Ingredient.name.asc()).all()
        data = [
            {
                "ingredient_id": i.id,
                "name": i.name,
                "unit": i.unit,
                "current_stock": float(i.current_stock),
                "reorder_level": float(i.reorder_level),
                "is_low_stock": float(i.current_stock) <= float(i.reorder_level),
                "cost_per_unit": float(i.cost_per_unit),
                "supplier_name": i.supplier_name or "",
            }
            for i in rows
        ]
        df = pd.DataFrame(data)
    else:  # customers
        customers = db.query(User).filter(User.role == "customer").all()
        data = []
        for c in customers:
            orders = db.query(Order).filter(Order.user_id == c.id, Order.status != "cancelled").all()
            data.append(
                {
                    "customer_id": c.id,
                    "full_name": c.full_name,
                    "email": c.email,
                    "phone": c.phone or "",
                    "is_active": c.is_active,
                    "order_count": len(orders),
                    "total_spend": round(sum(float(o.total_amount) for o in orders), 2),
                    "joined_at": c.created_at.isoformat(),
                }
            )
        df = pd.DataFrame(data)

    return df.to_csv(index=False)
