"""Inventory validation, deduction, and low-stock alert logic."""
from decimal import Decimal
from typing import Dict, List, Tuple
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.models.ingredient import Ingredient
from backend.models.product import Product, ProductIngredient


def is_product_in_stock(db: Session, product: Product, quantity: int = 1) -> Tuple[bool, str]:
    """Verify whether all mapped ingredients have sufficient stock for the requested quantity."""
    links = db.query(ProductIngredient).filter(ProductIngredient.product_id == product.id).all()
    for link in links:
        ing = db.query(Ingredient).filter(Ingredient.id == link.ingredient_id).first()
        if not ing:
            continue
        needed = Decimal(str(link.quantity_required)) * Decimal(quantity)
        if Decimal(str(ing.current_stock)) < needed:
            return False, f"Insufficient '{ing.name}' for '{product.name}'."
    return True, ""


def validate_and_deduct_inventory(db: Session, order_items_spec: List[Tuple[Product, int]]) -> List[Ingredient]:
    """
    Validate ingredient quantities across all items in an order and deduct them atomically.
    Returns any ingredients that fell at or below their reorder_level.
    """
    required_totals: Dict[int, Decimal] = {}
    for product, qty in order_items_spec:
        links = db.query(ProductIngredient).filter(ProductIngredient.product_id == product.id).all()
        for link in links:
            needed = Decimal(str(link.quantity_required)) * Decimal(qty)
            required_totals[link.ingredient_id] = required_totals.get(link.ingredient_id, Decimal("0")) + needed

    low_stock_alerts: List[Ingredient] = []
    for ing_id, needed in required_totals.items():
        ing = db.query(Ingredient).filter(Ingredient.id == ing_id).first()
        if not ing:
            continue
        current = Decimal(str(ing.current_stock))
        if current < needed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient inventory for '{ing.name}'. Available: {current} {ing.unit}, Required: {needed} {ing.unit}.",
            )
        ing.current_stock = current - needed
        if ing.current_stock <= Decimal(str(ing.reorder_level)):
            low_stock_alerts.append(ing)

    return low_stock_alerts
