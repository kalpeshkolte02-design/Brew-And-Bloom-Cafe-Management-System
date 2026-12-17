-- ============================================================
-- Brew & Bloom - Sample Seed Data
-- Note: Default demo user passwords are created via backend/database/init_db.py
-- or can be registered directly through the Customer Application.
-- ============================================================

USE brew_and_bloom;

-- Cafe Operational Settings
INSERT INTO cafe_settings (setting_key, setting_value) VALUES
('cafe_name', 'Brew & Bloom'),
('tagline', 'Artisan Coffee, Botanical Teas & Fresh Bakery'),
('opening_hours', '07:30 AM - 10:00 PM'),
('address', '42 Botanical Lane, Bandra West, Mumbai'),
('phone', '+91 22 4890 1122'),
('tax_rate', '0.05'),
('total_tables', '12')
ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value);

-- Categories
INSERT INTO categories (name, slug, description, icon_path, display_order, is_active) VALUES
('Espresso & Coffee', 'espresso-coffee', 'Single-origin espresso shots, silky lattes, and artisan pour-overs.', 'assets/icons/cat_coffee.png', 1, TRUE),
('Specialty Teas', 'specialty-teas', 'Ceremonial matcha, calming botanical infusions, and loose-leaf classics.', 'assets/icons/cat_tea.png', 2, TRUE),
('Fresh Bakery', 'fresh-bakery', 'Warm laminated pastries, muffins, and decadent Belgian cocoa tarts.', 'assets/icons/cat_bakery.png', 3, TRUE),
('Savory Kitchen', 'savory-kitchen', 'Artisan sourdough toasts and herb-grilled cafe paninis.', 'assets/icons/cat_kitchen.png', 4, TRUE),
('Cold Beverages', 'cold-beverages', 'Slow-steeped cold brews and chilled oat-milk espresso creations.', 'assets/icons/cat_cold.png', 5, TRUE)
ON DUPLICATE KEY UPDATE description = VALUES(description);

-- Ingredients
INSERT INTO ingredients (name, unit, current_stock, reorder_level, cost_per_unit, supplier_name, last_restocked_at) VALUES
('Arabica Espresso Beans', 'grams', 5000.00, 800.00, 1.80, 'Chikmagalur Roasters', NOW()),
('Whole Dairy Milk', 'ml', 12000.00, 2500.00, 0.08, 'Bloom Dairy Co.', NOW()),
('Oat Milk', 'ml', 6000.00, 1500.00, 0.16, 'Nordic Oat Barista', NOW()),
('Ceremonial Matcha Powder', 'grams', 800.00, 150.00, 4.50, 'Uji Leaf Imports', NOW()),
('French Butter Croissant Dough', 'pcs', 40.00, 10.00, 55.00, 'Artisan Bakehouse', NOW()),
('Wild Blueberries & Flour Mix', 'portions', 35.00, 8.00, 40.00, 'Artisan Bakehouse', NOW()),
('Belgian Dark Chocolate 70%', 'grams', 2200.00, 400.00, 1.40, 'Cocoa Atelier', NOW()),
('Sourdough Artisan Loaf', 'slices', 60.00, 12.00, 25.00, 'Wild Yeast Bakery', NOW()),
('Hass Avocado', 'pcs', 28.00, 6.00, 75.00, 'Green Valley Farms', NOW()),
('Herb Paneer & Panini Bread', 'portions', 30.00, 8.00, 85.00, 'Green Valley Farms', NOW()),
('Chamomile Loose Blossoms', 'grams', 600.00, 120.00, 2.20, 'Himalayan Tea Guild', NOW()),
('Bergamot Earl Grey Leaves', 'grams', 750.00, 150.00, 1.90, 'Himalayan Tea Guild', NOW()),
('Caramel Syrup', 'ml', 2500.00, 500.00, 0.25, 'Sweet Craft Co.', NOW())
ON DUPLICATE KEY UPDATE current_stock = VALUES(current_stock);

-- Products (prices in INR)
INSERT INTO products (category_id, name, slug, description, price, image_path, allergens, prep_time_minutes, calories, is_available, is_featured) VALUES
((SELECT id FROM categories WHERE slug='espresso-coffee'), 'Artisan Espresso', 'artisan-espresso', 'Double-shot single-origin Chikmagalur espresso with velvety crema and notes of dark cocoa.', 180.00, 'assets/images/espresso.png', 'None', 4, 15, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='espresso-coffee'), 'Velvet Cappuccino', 'velvet-cappuccino', 'Rich double espresso crowned with steamed microfoam and a dusting of organic cocoa.', 240.00, 'assets/images/cappuccino.png', 'Dairy', 5, 140, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='cold-beverages'), 'Iced Caramel Latte', 'iced-caramel-latte', 'Chilled espresso poured over ice, creamy oat milk, and house-made salted caramel drizzle.', 290.00, 'assets/images/iced_latte.png', 'Oats', 5, 210, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='specialty-teas'), 'Ceremonial Matcha Latte', 'ceremonial-matcha-latte', 'Stone-ground Uji ceremonial green tea whisked to order with silky steamed milk.', 310.00, 'assets/images/matcha_latte.png', 'Dairy (Oat option)', 6, 160, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='cold-beverages'), '18-Hour Cold Brew', '18-hour-cold-brew', 'Slow-steeped coarse-ground Arabica served crisp over clear ice with chocolatey finish.', 250.00, 'assets/images/cold_brew.png', 'None', 3, 10, TRUE, FALSE),
((SELECT id FROM categories WHERE slug='fresh-bakery'), 'Butter Croissant', 'butter-croissant', 'Flaky, golden-brown French laminated pastry baked fresh every morning.', 210.00, 'assets/images/butter_croissant.png', 'Gluten, Dairy', 4, 320, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='fresh-bakery'), 'Wild Blueberry Muffin', 'wild-blueberry-muffin', 'Tender vanilla crumb bursting with wild blueberries and a crisp demerara sugar top.', 195.00, 'assets/images/blueberry_muffin.png', 'Gluten, Dairy, Eggs', 3, 360, TRUE, FALSE),
((SELECT id FROM categories WHERE slug='fresh-bakery'), 'Dark Ganache Tart', 'dark-ganache-tart', 'Crisp cocoa shortcrust filled with smooth 70% Belgian dark chocolate ganache.', 280.00, 'assets/images/chocolate_tart.png', 'Gluten, Dairy', 4, 410, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='savory-kitchen'), 'Sourdough Avocado Toast', 'sourdough-avocado-toast', 'Toasted wild-yeast sourdough topped with smashed Hass avocado, dukkah spice, and microgreens.', 360.00, 'assets/images/avocado_toast.png', 'Gluten, Sesame', 8, 390, TRUE, TRUE),
((SELECT id FROM categories WHERE slug='savory-kitchen'), 'Herb Grilled Paneer Panini', 'herb-grilled-paneer-panini', 'Pressed artisan panini with pesto-marinated cottage cheese, roasted peppers, and aged cheddar.', 340.00, 'assets/images/paneer_panini.png', 'Gluten, Dairy', 10, 480, TRUE, FALSE),
((SELECT id FROM categories WHERE slug='specialty-teas'), 'Chamomile Blossom Tea', 'chamomile-blossom-tea', 'Whole dried chamomile blossoms steeped in a glass pot for a soothing floral aroma.', 200.00, 'assets/images/chamomile_tea.png', 'None', 5, 5, TRUE, FALSE),
((SELECT id FROM categories WHERE slug='specialty-teas'), 'Bergamot Earl Grey', 'bergamot-earl-grey', 'Fragrant black tea leaves infused with cold-pressed Italian bergamot oil.', 210.00, 'assets/images/earl_grey.png', 'None', 5, 5, TRUE, FALSE)
ON DUPLICATE KEY UPDATE price = VALUES(price);

-- Product -> Ingredient Recipes
INSERT IGNORE INTO product_ingredients (product_id, ingredient_id, quantity_required) VALUES
((SELECT id FROM products WHERE slug='artisan-espresso'), (SELECT id FROM ingredients WHERE name='Arabica Espresso Beans'), 18.00),
((SELECT id FROM products WHERE slug='velvet-cappuccino'), (SELECT id FROM ingredients WHERE name='Arabica Espresso Beans'), 18.00),
((SELECT id FROM products WHERE slug='velvet-cappuccino'), (SELECT id FROM ingredients WHERE name='Whole Dairy Milk'), 180.00),
((SELECT id FROM products WHERE slug='iced-caramel-latte'), (SELECT id FROM ingredients WHERE name='Arabica Espresso Beans'), 18.00),
((SELECT id FROM products WHERE slug='iced-caramel-latte'), (SELECT id FROM ingredients WHERE name='Oat Milk'), 200.00),
((SELECT id FROM products WHERE slug='iced-caramel-latte'), (SELECT id FROM ingredients WHERE name='Caramel Syrup'), 25.00),
((SELECT id FROM products WHERE slug='ceremonial-matcha-latte'), (SELECT id FROM ingredients WHERE name='Ceremonial Matcha Powder'), 4.00),
((SELECT id FROM products WHERE slug='ceremonial-matcha-latte'), (SELECT id FROM ingredients WHERE name='Whole Dairy Milk'), 200.00),
((SELECT id FROM products WHERE slug='18-hour-cold-brew'), (SELECT id FROM ingredients WHERE name='Arabica Espresso Beans'), 24.00),
((SELECT id FROM products WHERE slug='butter-croissant'), (SELECT id FROM ingredients WHERE name='French Butter Croissant Dough'), 1.00),
((SELECT id FROM products WHERE slug='wild-blueberry-muffin'), (SELECT id FROM ingredients WHERE name='Wild Blueberries & Flour Mix'), 1.00),
((SELECT id FROM products WHERE slug='dark-ganache-tart'), (SELECT id FROM ingredients WHERE name='Belgian Dark Chocolate 70%'), 80.00),
((SELECT id FROM products WHERE slug='sourdough-avocado-toast'), (SELECT id FROM ingredients WHERE name='Sourdough Artisan Loaf'), 2.00),
((SELECT id FROM products WHERE slug='sourdough-avocado-toast'), (SELECT id FROM ingredients WHERE name='Hass Avocado'), 1.00),
((SELECT id FROM products WHERE slug='herb-grilled-paneer-panini'), (SELECT id FROM ingredients WHERE name='Herb Paneer & Panini Bread'), 1.00),
((SELECT id FROM products WHERE slug='chamomile-blossom-tea'), (SELECT id FROM ingredients WHERE name='Chamomile Loose Blossoms'), 5.00),
((SELECT id FROM products WHERE slug='bergamot-earl-grey'), (SELECT id FROM ingredients WHERE name='Bergamot Earl Grey Leaves'), 5.00);

-- Promotional Offers
INSERT INTO promos (code, description, discount_type, discount_value, min_order_amount, max_uses, is_active, expires_at) VALUES
('BLOOM15', '15% off your artisan order above ₹400', 'percentage', 15.00, 400.00, 500, TRUE, DATE_ADD(NOW(), INTERVAL 90 DAY)),
('WELCOME50', 'Flat ₹50 off on orders above ₹250', 'fixed', 50.00, 250.00, 1000, TRUE, DATE_ADD(NOW(), INTERVAL 180 DAY)),
('MORNINGBREW', '10% off morning coffee & bakery', 'percentage', 10.00, 200.00, 300, TRUE, DATE_ADD(NOW(), INTERVAL 60 DAY))
ON DUPLICATE KEY UPDATE is_active = VALUES(is_active);
