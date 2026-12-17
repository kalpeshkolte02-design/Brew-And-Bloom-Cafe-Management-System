"""Menu, Category, and Product endpoints with real-time WebSocket updates."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.core.security import require_admin
from backend.database.connection import get_db
from backend.models.category import Category
from backend.models.product import Product, ProductIngredient
from backend.models.review import Review
from backend.models.user import User
from backend.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from backend.schemas.product import ProductCreate, ProductOut, ProductUpdate
from backend.services.inventory_service import is_product_in_stock
from backend.utils.helpers import slugify
from backend.websocket.manager import ws_manager

router = APIRouter(prefix="/api/menu", tags=["Menu & Categories"])


def _serialize_product(db: Session, product: Product) -> ProductOut:
    in_stock, _ = is_product_in_stock(db, product, 1)
    rev_stats = (
        db.query(func.avg(Review.rating), func.count(Review.id))
        .filter(Review.product_id == product.id, Review.is_visible.is_(True))
        .first()
    )
    avg_rating = round(float(rev_stats[0]), 2) if rev_stats and rev_stats[0] is not None else None
    review_count = int(rev_stats[1]) if rev_stats and rev_stats[1] else 0
    return ProductOut(
        id=product.id,
        category_id=product.category_id,
        category_name=product.category.name if product.category else None,
        name=product.name,
        slug=product.slug,
        description=product.description,
        price=float(product.price),
        image_path=product.image_path,
        allergens=product.allergens,
        prep_time_minutes=product.prep_time_minutes,
        calories=product.calories,
        is_available=product.is_available,
        is_featured=product.is_featured,
        in_stock=in_stock,
        avg_rating=avg_rating,
        review_count=review_count,
        created_at=product.created_at,
    )


@router.get("/categories", response_model=List[CategoryOut])
def list_categories(include_inactive: bool = False, db: Session = Depends(get_db)):
    q = db.query(Category)
    if not include_inactive:
        q = q.filter(Category.is_active.is_(True))
    return q.order_by(Category.display_order.asc(), Category.name.asc()).all()


@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    slug = slugify(payload.name)
    if db.query(Category).filter((Category.name == payload.name) | (Category.slug == slug)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category already exists.")

    cat = Category(
        name=payload.name.strip(),
        slug=slug,
        description=payload.description,
        icon_path=payload.icon_path,
        display_order=payload.display_order,
        is_active=payload.is_active,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    await ws_manager.broadcast_all("menu_updated", {"action": "category_created", "category_id": cat.id})
    return cat


@router.put("/categories/{category_id}", response_model=CategoryOut)
async def update_category(
    category_id: int,
    payload: CategoryUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")

    if payload.name is not None:
        cat.name = payload.name.strip()
        cat.slug = slugify(payload.name)
    if payload.description is not None:
        cat.description = payload.description
    if payload.icon_path is not None:
        cat.icon_path = payload.icon_path
    if payload.display_order is not None:
        cat.display_order = payload.display_order
    if payload.is_active is not None:
        cat.is_active = payload.is_active

    db.commit()
    db.refresh(cat)
    await ws_manager.broadcast_all("menu_updated", {"action": "category_updated", "category_id": cat.id})
    return cat


@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")
    if db.query(Product).filter(Product.category_id == category_id).count() > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete category that still has products. Deactivate it or reassign products first.",
        )
    db.delete(cat)
    db.commit()
    await ws_manager.broadcast_all("menu_updated", {"action": "category_deleted", "category_id": category_id})
    return {"message": "Category deleted."}


@router.get("/products", response_model=List[ProductOut])
def list_products(
    category_id: Optional[int] = None,
    search: Optional[str] = Query(default=None, max_length=100),
    featured_only: bool = False,
    available_only: bool = False,
    db: Session = Depends(get_db),
):
    q = db.query(Product).join(Category, Product.category_id == Category.id)
    if category_id is not None:
        q = q.filter(Product.category_id == category_id)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter((Product.name.ilike(term)) | (Product.description.ilike(term)))
    if featured_only:
        q = q.filter(Product.is_featured.is_(True))
    if available_only:
        q = q.filter(Product.is_available.is_(True), Category.is_active.is_(True))

    products = q.order_by(Product.is_featured.desc(), Product.name.asc()).all()
    return [_serialize_product(db, p) for p in products]


@router.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    return _serialize_product(db, product)


@router.post("/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if not db.query(Category).filter(Category.id == payload.category_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")

    slug = slugify(payload.name)
    if db.query(Product).filter(Product.slug == slug).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A product with this name already exists.")

    prod = Product(
        category_id=payload.category_id,
        name=payload.name.strip(),
        slug=slug,
        description=payload.description,
        price=payload.price,
        image_path=payload.image_path or "assets/images/espresso.png",
        allergens=payload.allergens,
        prep_time_minutes=payload.prep_time_minutes,
        calories=payload.calories,
        is_available=payload.is_available,
        is_featured=payload.is_featured,
    )
    db.add(prod)
    db.flush()

    for r in payload.recipes:
        db.add(
            ProductIngredient(
                product_id=prod.id,
                ingredient_id=r.ingredient_id,
                quantity_required=r.quantity_required,
            )
        )

    db.commit()
    db.refresh(prod)
    await ws_manager.broadcast_all("menu_updated", {"action": "product_created", "product_id": prod.id, "name": prod.name})
    return _serialize_product(db, prod)


@router.put("/products/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")

    for field in [
        "category_id",
        "description",
        "price",
        "image_path",
        "allergens",
        "prep_time_minutes",
        "calories",
        "is_available",
        "is_featured",
    ]:
        val = getattr(payload, field)
        if val is not None:
            setattr(prod, field, val)

    if payload.name is not None:
        prod.name = payload.name.strip()
        prod.slug = slugify(payload.name)

    if payload.recipes is not None:
        db.query(ProductIngredient).filter(ProductIngredient.product_id == prod.id).delete()
        for r in payload.recipes:
            db.add(
                ProductIngredient(
                    product_id=prod.id,
                    ingredient_id=r.ingredient_id,
                    quantity_required=r.quantity_required,
                )
            )

    db.commit()
    db.refresh(prod)
    await ws_manager.broadcast_all(
        "menu_updated",
        {
            "action": "product_updated",
            "product_id": prod.id,
            "name": prod.name,
            "is_available": prod.is_available,
        },
    )
    return _serialize_product(db, prod)


@router.delete("/products/{product_id}")
async def delete_product(
    product_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    prod.is_available = False
    db.commit()
    await ws_manager.broadcast_all("menu_updated", {"action": "product_unavailable", "product_id": product_id})
    return {"message": f"Product '{prod.name}' marked unavailable."}
