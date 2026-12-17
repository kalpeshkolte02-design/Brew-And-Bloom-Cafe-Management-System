"""Sales analytics and KPI response schemas."""
from typing import Dict, List
from pydantic import BaseModel


class DailyRevenuePoint(BaseModel):
    date: str
    revenue: float
    orders: int


class TopProductPoint(BaseModel):
    product_name: str
    quantity_sold: int
    revenue: float


class CategoryRevenuePoint(BaseModel):
    category_name: str
    revenue: float
    orders: int


class DashboardKPIs(BaseModel):
    today_revenue: float
    total_revenue: float
    active_orders: int
    today_orders: int
    pending_reservations: int
    low_stock_count: int
    total_customers: int
    avg_order_value: float
    status_breakdown: Dict[str, int]
    order_type_breakdown: Dict[str, int]
    daily_revenue: List[DailyRevenuePoint]
    top_products: List[TopProductPoint]
    category_revenue: List[CategoryRevenuePoint]
