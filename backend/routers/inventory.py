"""Admin Inventory Management endpoints."""
from datetime import datetime
from decimal import Decimal
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.security import require_admin
from backend.database.connection import get_db
from backend.models.ingredient import Ingredient
from backend.models.user import User
from backend.schemas.ingredient import (
    IngredientCreate,
    IngredientOut,
    IngredientUpdate,
    RestockRequest,
)
from backend.services.notification_service import create_and_push_notification
from backend.websocket.manager import ws_manager

router = APIRouter(prefix="/api/inventory", tags=["Inventory"])


def _serialize_ingredient(ing: Ingredient) -> IngredientOut:
    return IngredientOut(
        id=ing.id,
        name=ing.name,
        unit=ing.unit,
        current_stock=float(ing.current_stock),
        reorder_level=float(ing.reorder_level),
        cost_per_unit=float(ing.cost_per_unit),
        supplier_name=ing.supplier_name,
        is_low_stock=float(ing.current_stock) <= float(ing.reorder_level),
        last_restocked_at=ing.last_restocked_at,
        updated_at=ing.updated_at,
    )


@router.get("", response_model=List[IngredientOut])
def list_ingredients(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    items = db.query(Ingredient).order_by(Ingredient.name.asc()).all()
    return [_serialize_ingredient(i) for i in items]


@router.post("", response_model=IngredientOut, status_code=status.HTTP_201_CREATED)
def create_ingredient(
    payload: IngredientCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if db.query(Ingredient).filter(Ingredient.name == payload.name.strip()).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ingredient already exists.")

    ing = Ingredient(
        name=payload.name.strip(),
        unit=payload.unit.strip(),
        current_stock=payload.current_stock,
        reorder_level=payload.reorder_level,
        cost_per_unit=payload.cost_per_unit,
        supplier_name=payload.supplier_name,
        last_restocked_at=datetime.utcnow(),
    )
    db.add(ing)
    db.commit()
    db.refresh(ing)
    return _serialize_ingredient(ing)


@router.put("/{ingredient_id}", response_model=IngredientOut)
async def update_ingredient(
    ingredient_id: int,
    payload: IngredientUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    ing = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingredient not found.")

    for field in ["name", "unit", "current_stock", "reorder_level", "cost_per_unit", "supplier_name"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(ing, field, val)

    db.commit()
    db.refresh(ing)

    if float(ing.current_stock) <= float(ing.reorder_level):
        await ws_manager.broadcast_to_admins(
            "inventory_alert",
            {
                "ingredient_id": ing.id,
                "name": ing.name,
                "current_stock": float(ing.current_stock),
                "reorder_level": float(ing.reorder_level),
                "unit": ing.unit,
            },
        )
        await create_and_push_notification(
            db,
            title=f"Low Stock Alert: {ing.name}",
            message=f"Stock is {ing.current_stock} {ing.unit} (reorder level: {ing.reorder_level} {ing.unit}).",
            target_role="admin",
            notification_type="inventory",
            reference_id=str(ing.id),
        )
    return _serialize_ingredient(ing)


@router.post("/{ingredient_id}/restock", response_model=IngredientOut)
async def restock_ingredient(
    ingredient_id: int,
    payload: RestockRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    ing = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingredient not found.")

    ing.current_stock = Decimal(str(ing.current_stock)) + Decimal(str(payload.quantity_added))
    ing.last_restocked_at = datetime.utcnow()
    db.commit()
    db.refresh(ing)
    await ws_manager.broadcast_all("menu_updated", {"action": "inventory_restocked", "ingredient_id": ing.id})
    return _serialize_ingredient(ing)
