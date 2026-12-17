"""Database initialization and idempotent seed script."""
from datetime import datetime, timedelta
from decimal import Decimal
import sys
from sqlalchemy import create_engine, text

from backend.core.config import settings
from backend.core.logging_config import logger
from backend.core.security import hash_password
from backend.database.connection import Base, engine, SessionLocal
from backend.models import (
    User,
    Category,
    Product,
    Ingredient,
    ProductIngredient,
    Promo,
    CafeSetting,
)


def create_mysql_database_if_needed() -> None:
    if settings.database_url.startswith("sqlite"):
        return
    if not settings.is_db_configured:
        raise RuntimeError(
            "MySQL credentials are not configured. Copy .env.example to .env and set DB_PASSWORD."
        )
    server_engine = create_engine(settings.server_base_url, pool_pre_ping=True)
    with server_engine.connect() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{settings.DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
        conn.commit()
    server_engine.dispose()
    logger.info("Ensured MySQL database '%s' exists.", settings.DB_NAME)


def seed_database() -> None:
    db = SessionLocal()
    try:
        # 1. Cafe Settings
        default_settings = {
            "cafe_name": "Brew & Bloom",
            "tagline": "Artisan Coffee, Botanical Teas & Fresh Bakery",
            "opening_hours": "07:30 AM - 10:00 PM",
            "address": "42 Botanical Lane, Bandra West, Mumbai",
            "phone": "+91 22 4890 1122",
            "tax_rate": "0.05",
            "total_tables": "12",
        }
        for key, val in default_settings.items():
            if not db.query(CafeSetting).filter(CafeSetting.setting_key == key).first():
                db.add(CafeSetting(setting_key=key, setting_value=val))

        # 2. Demo Admin & Customer Users
        if not db.query(User).filter(User.email == "admin@brewandbloom.com").first():
            db.add(
                User(
                    full_name="Aarav Mehta (Cafe Manager)",
                    email="admin@brewandbloom.com",
                    phone="+91 98200 11100",
                    password_hash=hash_password("Admin@123"),
                    role="admin",
                    is_active=True,
                    preferences="Roastery & Operations Lead",
                )
            )
        if not db.query(User).filter(User.email == "customer@brewandbloom.com").first():
            db.add(
                User(
                    full_name="Maya Kapoor",
                    email="customer@brewandbloom.com",
                    phone="+91 98200 22200",
                    password_hash=hash_password("Customer@123"),
                    role="customer",
                    is_active=True,
                    preferences="Oat milk, less sugar, window seating",
                )
            )
        db.flush()

        # 3. Categories
        categories_data = [
            ("Espresso & Coffee", "espresso-coffee", "Single-origin espresso shots, silky lattes, and artisan pour-overs.", "assets/icons/cat_coffee.png", 1),
            ("Specialty Teas", "specialty-teas", "Ceremonial matcha, calming botanical infusions, and loose-leaf classics.", "assets/icons/cat_tea.png", 2),
            ("Fresh Bakery", "fresh-bakery", "Warm laminated pastries, muffins, and decadent Belgian cocoa tarts.", "assets/icons/cat_bakery.png", 3),
            ("Savory Kitchen", "savory-kitchen", "Artisan sourdough toasts and herb-grilled cafe paninis.", "assets/icons/cat_kitchen.png", 4),
            ("Cold Beverages", "cold-beverages", "Slow-steeped cold brews and chilled oat-milk espresso creations.", "assets/icons/cat_cold.png", 5),
        ]
        cat_map = {}
        for name, slug, desc, icon, order in categories_data:
            cat = db.query(Category).filter(Category.slug == slug).first()
            if not cat:
                cat = Category(name=name, slug=slug, description=desc, icon_path=icon, display_order=order, is_active=True)
                db.add(cat)
                db.flush()
            cat_map[slug] = cat

        # 4. Ingredients
        ingredients_data = [
            ("Arabica Espresso Beans", "grams", Decimal("5000.00"), Decimal("800.00"), Decimal("1.80"), "Chikmagalur Roasters"),
            ("Whole Dairy Milk", "ml", Decimal("12000.00"), Decimal("2500.00"), Decimal("0.08"), "Bloom Dairy Co."),
            ("Oat Milk", "ml", Decimal("6000.00"), Decimal("1500.00"), Decimal("0.16"), "Nordic Oat Barista"),
            ("Ceremonial Matcha Powder", "grams", Decimal("800.00"), Decimal("150.00"), Decimal("4.50"), "Uji Leaf Imports"),
            ("French Butter Croissant Dough", "pcs", Decimal("40.00"), Decimal("10.00"), Decimal("55.00"), "Artisan Bakehouse"),
            ("Wild Blueberries & Flour Mix", "portions", Decimal("35.00"), Decimal("8.00"), Decimal("40.00"), "Artisan Bakehouse"),
            ("Belgian Dark Chocolate 70%", "grams", Decimal("2200.00"), Decimal("400.00"), Decimal("1.40"), "Cocoa Atelier"),
            ("Sourdough Artisan Loaf", "slices", Decimal("60.00"), Decimal("12.00"), Decimal("25.00"), "Wild Yeast Bakery"),
            ("Hass Avocado", "pcs", Decimal("28.00"), Decimal("6.00"), Decimal("75.00"), "Green Valley Farms"),
            ("Herb Paneer & Panini Bread", "portions", Decimal("30.00"), Decimal("8.00"), Decimal("85.00"), "Green Valley Farms"),
            ("Chamomile Loose Blossoms", "grams", Decimal("600.00"), Decimal("120.00"), Decimal("2.20"), "Himalayan Tea Guild"),
            ("Bergamot Earl Grey Leaves", "grams", Decimal("750.00"), Decimal("150.00"), Decimal("1.90"), "Himalayan Tea Guild"),
            ("Caramel Syrup", "ml", Decimal("2500.00"), Decimal("500.00"), Decimal("0.25"), "Sweet Craft Co."),
        ]
        ing_map = {}
        for name, unit, stock, reorder, cost, supplier in ingredients_data:
            ing = db.query(Ingredient).filter(Ingredient.name == name).first()
            if not ing:
                ing = Ingredient(
                    name=name,
                    unit=unit,
                    current_stock=stock,
                    reorder_level=reorder,
                    cost_per_unit=cost,
                    supplier_name=supplier,
                    last_restocked_at=datetime.utcnow(),
                )
                db.add(ing)
                db.flush()
            ing_map[name] = ing

        # 5. Products
        products_data = [
            ("espresso-coffee", "Artisan Espresso", "artisan-espresso", "Double-shot single-origin Chikmagalur espresso with velvety crema and notes of dark cocoa.", Decimal("180.00"), "assets/images/espresso.png", "None", 4, 15, True),
            ("espresso-coffee", "Velvet Cappuccino", "velvet-cappuccino", "Rich double espresso crowned with steamed microfoam and a dusting of organic cocoa.", Decimal("240.00"), "assets/images/cappuccino.png", "Dairy", 5, 140, True),
            ("cold-beverages", "Iced Caramel Latte", "iced-caramel-latte", "Chilled espresso poured over ice, creamy oat milk, and house-made salted caramel drizzle.", Decimal("290.00"), "assets/images/iced_latte.png", "Oats", 5, 210, True),
            ("specialty-teas", "Ceremonial Matcha Latte", "ceremonial-matcha-latte", "Stone-ground Uji ceremonial green tea whisked to order with silky steamed milk.", Decimal("310.00"), "assets/images/matcha_latte.png", "Dairy (Oat option)", 6, 160, True),
            ("cold-beverages", "18-Hour Cold Brew", "18-hour-cold-brew", "Slow-steeped coarse-ground Arabica served crisp over clear ice with chocolatey finish.", Decimal("250.00"), "assets/images/cold_brew.png", "None", 3, 10, False),
            ("fresh-bakery", "Butter Croissant", "butter-croissant", "Flaky, golden-brown French laminated pastry baked fresh every morning.", Decimal("210.00"), "assets/images/butter_croissant.png", "Gluten, Dairy", 4, 320, True),
            ("fresh-bakery", "Wild Blueberry Muffin", "wild-blueberry-muffin", "Tender vanilla crumb bursting with wild blueberries and a crisp demerara sugar top.", Decimal("195.00"), "assets/images/blueberry_muffin.png", "Gluten, Dairy, Eggs", 3, 360, False),
            ("fresh-bakery", "Dark Ganache Tart", "dark-ganache-tart", "Crisp cocoa shortcrust filled with smooth 70% Belgian dark chocolate ganache.", Decimal("280.00"), "assets/images/chocolate_tart.png", "Gluten, Dairy", 4, 410, True),
            ("savory-kitchen", "Sourdough Avocado Toast", "sourdough-avocado-toast", "Toasted wild-yeast sourdough topped with smashed Hass avocado, dukkah spice, and microgreens.", Decimal("360.00"), "assets/images/avocado_toast.png", "Gluten, Sesame", 8, 390, True),
            ("savory-kitchen", "Herb Grilled Paneer Panini", "herb-grilled-paneer-panini", "Pressed artisan panini with pesto-marinated cottage cheese, roasted peppers, and aged cheddar.", Decimal("340.00"), "assets/images/paneer_panini.png", "Gluten, Dairy", 10, 480, False),
            ("specialty-teas", "Chamomile Blossom Tea", "chamomile-blossom-tea", "Whole dried chamomile blossoms steeped in a glass pot for a soothing floral aroma.", Decimal("200.00"), "assets/images/chamomile_tea.png", "None", 5, 5, False),
            ("specialty-teas", "Bergamot Earl Grey", "bergamot-earl-grey", "Fragrant black tea leaves infused with cold-pressed Italian bergamot oil.", Decimal("210.00"), "assets/images/earl_grey.png", "None", 5, 5, False),
        ]
        prod_map = {}
        for cat_slug, name, slug, desc, price, img, allergens, prep, cal, featured in products_data:
            prod = db.query(Product).filter(Product.slug == slug).first()
            if not prod:
                prod = Product(
                    category_id=cat_map[cat_slug].id,
                    name=name,
                    slug=slug,
                    description=desc,
                    price=price,
                    image_path=img,
                    allergens=allergens,
                    prep_time_minutes=prep,
                    calories=cal,
                    is_available=True,
                    is_featured=featured,
                )
                db.add(prod)
                db.flush()
            prod_map[slug] = prod

        # 6. Product-Ingredient Links
        recipe_links = [
            ("artisan-espresso", "Arabica Espresso Beans", Decimal("18.00")),
            ("velvet-cappuccino", "Arabica Espresso Beans", Decimal("18.00")),
            ("velvet-cappuccino", "Whole Dairy Milk", Decimal("180.00")),
            ("iced-caramel-latte", "Arabica Espresso Beans", Decimal("18.00")),
            ("iced-caramel-latte", "Oat Milk", Decimal("200.00")),
            ("iced-caramel-latte", "Caramel Syrup", Decimal("25.00")),
            ("ceremonial-matcha-latte", "Ceremonial Matcha Powder", Decimal("4.00")),
            ("ceremonial-matcha-latte", "Whole Dairy Milk", Decimal("200.00")),
            ("18-hour-cold-brew", "Arabica Espresso Beans", Decimal("24.00")),
            ("butter-croissant", "French Butter Croissant Dough", Decimal("1.00")),
            ("wild-blueberry-muffin", "Wild Blueberries & Flour Mix", Decimal("1.00")),
            ("dark-ganache-tart", "Belgian Dark Chocolate 70%", Decimal("80.00")),
            ("sourdough-avocado-toast", "Sourdough Artisan Loaf", Decimal("2.00")),
            ("sourdough-avocado-toast", "Hass Avocado", Decimal("1.00")),
            ("herb-grilled-paneer-panini", "Herb Paneer & Panini Bread", Decimal("1.00")),
            ("chamomile-blossom-tea", "Chamomile Loose Blossoms", Decimal("5.00")),
            ("bergamot-earl-grey", "Bergamot Earl Grey Leaves", Decimal("5.00")),
        ]
        for p_slug, i_name, qty in recipe_links:
            p = prod_map[p_slug]
            ing = ing_map[i_name]
            exists = (
                db.query(ProductIngredient)
                .filter(ProductIngredient.product_id == p.id, ProductIngredient.ingredient_id == ing.id)
                .first()
            )
            if not exists:
                db.add(ProductIngredient(product_id=p.id, ingredient_id=ing.id, quantity_required=qty))

        # 7. Promos
        promos_data = [
            ("BLOOM15", "15% off your artisan order above ₹400", "percentage", Decimal("15.00"), Decimal("400.00"), 500, 90),
            ("WELCOME50", "Flat ₹50 off on orders above ₹250", "fixed", Decimal("50.00"), Decimal("250.00"), 1000, 180),
            ("MORNINGBREW", "10% off morning coffee & bakery", "percentage", Decimal("10.00"), Decimal("200.00"), 300, 60),
        ]
        for code, desc, dtype, dval, min_amt, max_u, days in promos_data:
            if not db.query(Promo).filter(Promo.code == code).first():
                db.add(
                    Promo(
                        code=code,
                        description=desc,
                        discount_type=dtype,
                        discount_value=dval,
                        min_order_amount=min_amt,
                        max_uses=max_u,
                        is_active=True,
                        expires_at=datetime.utcnow() + timedelta(days=days),
                    )
                )

        db.commit()
        logger.info("Database schema and seed data initialized successfully.")
    except Exception as exc:
        db.rollback()
        logger.error("Error seeding database: %s", str(exc))
        raise
    finally:
        db.close()


def init_all() -> None:
    create_mysql_database_if_needed()
    Base.metadata.create_all(bind=engine)
    seed_database()


if __name__ == "__main__":
    try:
        init_all()
        print("Brew & Bloom database initialized and seeded successfully!")
    except Exception as e:
        print(f"Initialization failed: {e}", file=sys.stderr)
        sys.exit(1)
