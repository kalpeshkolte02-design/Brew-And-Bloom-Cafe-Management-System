"""Product and recipe schemas."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class RecipeItemIn(BaseModel):
    ingredient_id: int
    quantity_required: float = Field(..., gt=0)


class ProductCreate(BaseModel):
    category_id: int
    name: str = Field(..., min_length=2, max_length=140)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    image_path: Optional[str] = Field(default=None, max_length=255)
    allergens: Optional[str] = Field(default=None, max_length=255)
    prep_time_minutes: int = Field(default=5, ge=1, le=120)
    calories: Optional[int] = Field(default=None, ge=0)
    is_available: bool = True
    is_featured: bool = False
    recipes: List[RecipeItemIn] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = Field(default=None, min_length=2, max_length=140)
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    image_path: Optional[str] = Field(default=None, max_length=255)
    allergens: Optional[str] = Field(default=None, max_length=255)
    prep_time_minutes: Optional[int] = Field(default=None, ge=1, le=120)
    calories: Optional[int] = Field(default=None, ge=0)
    is_available: Optional[bool] = None
    is_featured: Optional[bool] = None
    recipes: Optional[List[RecipeItemIn]] = None


class RecipeItemOut(BaseModel):
    ingredient_id: int
    ingredient_name: str
    unit: str
    quantity_required: float


class ProductOut(BaseModel):
    id: int
    category_id: int
    category_name: Optional[str] = None
    name: str
    slug: str
    description: Optional[str] = None
    price: float
    image_path: Optional[str] = None
    allergens: Optional[str] = None
    prep_time_minutes: int
    calories: Optional[int] = None
    is_available: bool
    is_featured: bool
    in_stock: bool = True
    avg_rating: Optional[float] = None
    review_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}
