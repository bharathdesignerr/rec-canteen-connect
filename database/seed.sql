-- REC Canteen Connect - Seed Data
-- Initial Master Data for Rajalakshmi Engineering College (REC)

-- 1. ROLES
INSERT INTO roles (id, name, description) VALUES
(1, 'admin', 'System Administrator with full access to dashboards, canteens, inventory, and orders'),
(2, 'student', 'Student account for browsing menus, pre-ordering, and tracking queue tokens'),
(3, 'canteen_staff', 'Canteen operator for managing kitchen prep and QR ticket redemption')
ON CONFLICT (id) DO NOTHING;

-- 2. INITIAL USERS
-- Admin 1: bharath.s.2025.csd@rajalakshmi.edu.in / password: 251701009
-- Admin 2: abdulrahim.u.2025.csd@rajalakshmi.edu.in / password: 251701001
-- Demo Student: student@rajalakshmi.edu.in / password: student123
INSERT INTO users (id, full_name, email, password_hash, phone, student_id, department, year, is_active) VALUES
(1, 'Bharath S (Admin)', 'bharath.s.2025.csd@rajalakshmi.edu.in', 'scrypt:32768:8:1$JmJI8Ut9RKgIZMYe$e36a781cff5a6b0076063e07336d8e88cbe45a42c7ea642a9814ce8c7579c7c5d2c370e3e47884d6d2cd7b0d4a3b491a3488c9868a309acc0a3e30bdeb2442a5', '9876543210', '251701009', 'Computer Science & Design', '2025', TRUE),
(2, 'Abdul Rahim U (Admin)', 'abdulrahim.u.2025.csd@rajalakshmi.edu.in', 'scrypt:32768:8:1$cyNfGPzxfc0BfR2Z$56440640118b694ab2398fd444e27b72bd7ba927a1ae2a5dfe927d7a0b48442004db48d81051863cbc61537adf7d0d17ade43f8913970dfc28ab931c11227ef3', '9876543211', '251701001', 'Computer Science & Design', '2025', TRUE),
(3, 'Kavitha R (Student)', 'student@rajalakshmi.edu.in', 'scrypt:32768:8:1$JmJI8Ut9RKgIZMYe$e36a781cff5a6b0076063e07336d8e88cbe45a42c7ea642a9814ce8c7579c7c5d2c370e3e47884d6d2cd7b0d4a3b491a3488c9868a309acc0a3e30bdeb2442a5', '9876543212', '251701045', 'Computer Science & Engineering', '2025', TRUE)
ON CONFLICT (id) DO NOTHING;

-- 3. ASSIGN ROLES
INSERT INTO user_roles (user_id, role_id) VALUES
(1, 1),
(2, 1),
(3, 2)
ON CONFLICT DO NOTHING;

-- 4. CATEGORIES
INSERT INTO categories (id, name, slug, icon) VALUES
(1, 'Mojitos & Coolers', 'mojitos-coolers', '🍹'),
(2, 'Cold Drinks & Beverages', 'cold-drinks-beverages', '🥤'),
(3, 'Sandwiches', 'sandwiches', '🥪'),
(4, 'Fries & Potato Sides', 'fries-sides', '🍟'),
(5, 'Burgers & Wraps', 'burgers-wraps', '🍔'),
(6, 'Quick Bites & Snacks', 'quick-bites-snacks', '🥟'),
(7, 'Morning Tiffin', 'morning-tiffin', '🥞'),
(8, 'Main Course & Meals', 'main-course-meals', '🍛'),
(9, 'Noodles & Parotta', 'noodles-parotta', '🍜'),
(10, 'Bakery Items', 'bakery-items', '🥐'),
(11, 'Pizzas & Garlic Breads', 'pizzas-garlic-breads', '🍕'),
(12, 'Desserts & Sweets', 'desserts-sweets', '🍰'),
(13, 'Fresh Fruit Juices', 'fresh-fruit-juices', '🧃'),
(14, 'Sugarcane & Specials', 'sugarcane-specials', '🎋'),
(15, 'Maggi & Hot Beverages', 'maggi-hot-beverages', '☕'),
(16, 'Chaat & Street Delights', 'chaat-street-delights', '🍲'),
(17, 'Healthy Fitness Bowls', 'healthy-fitness-bowls', '🥗')
ON CONFLICT (id) DO NOTHING;

-- 5. CANTEENS (12 Campuses Food Spots)
INSERT INTO canteens (id, name, slug, code, tagline, description, location, opening_time, closing_time, is_active, image_url) VALUES
(1, 'Black Bug', 'black-bug', 'BB', 'Snacks, Sandwiches & Coolers Hub', 'Named after REC mascot Aadhi! Signature mojitos, loaded fries, sandwiches, and student quick bites.', 'Near Purple Square / Sports Complex', '08:30 AM', '07:30 PM', TRUE, '/images/canteens/black-bug.jpg'),
(2, 'Cafe Seva (Shop 1)', 'cafe-seva', 'CS', 'Authentic Tiffin, Biryani & Bakery', 'The classic campus hub for crispy dosas, steaming idlis, egg puffs, fragrant veg biryani, and quick snacks.', 'Main Academic Block Ground Floor', '08:00 AM', '07:00 PM', TRUE, '/images/canteens/cafe-seva.jpg'),
(3, 'Domino''s Veg Express', 'dominos-veg', 'DOM', 'Fresh Baked Veg Pizzas & Garlic Bread', 'Official campus pizza corner featuring golden corn pizzas, stuffed garlic breads, tacos, and choco lava cakes.', 'Food Court Phase 1, Counter 3', '10:00 AM', '08:00 PM', TRUE, '/images/canteens/dominos.jpg'),
(4, 'Fresh Juice Corner', 'fresh-juice', 'FJ', '100% Pure Fruit Juices & Sugarcane', 'Refreshing freshly squeezed mosambi, pomegranate, ABC detox juices, fresh sugarcane juice, and cold nannari.', 'Central Quadrangle Gazebo', '08:00 AM', '06:30 PM', TRUE, '/images/canteens/fresh-juice.jpg'),
(5, 'Hotspot', 'hotspot', 'HS', 'Maggi, Filter Coffee & Quick Chai', 'The go-to student hotspot for hot classic cheese Maggi, authentic South Indian filter coffee, and tea breaks.', 'Library Avenue Walkway', '08:00 AM', '07:30 PM', TRUE, '/images/canteens/hotspot.jpg'),
(6, 'Southern Spice Mess', 'southern-spice', 'SS', 'Traditional South Indian Thali & Tiffin', 'Wholesome full meals, ghee roast dosas, medu vadas, and authentic curd rice for heavy lunchtime cravings.', 'Main Dining Block Level 1', '07:30 AM', '04:00 PM', TRUE, '/images/canteens/southern-spice.jpg'),
(7, 'Campus Chaat Corner', 'campus-chaat', 'CC', 'Crispy Pani Puri, Bhel & Pav Bhaji', 'Tangy and spicy Mumbai & Delhi street chaats made fresh with mineral water and hygiene guarantee.', 'Near Mechanical Engineering Block', '11:00 AM', '07:00 PM', TRUE, '/images/canteens/chaat.jpg'),
(8, 'Brew & Bakes Kiosk', 'brew-and-bakes', 'BBK', 'Artisan Coffee, Muffins & Shakes', 'Specialty espresso brews, frothy cappuccinos, blueberry muffins, and rich chocolate thick shakes.', 'IT & Biotech Block Lobby', '08:30 AM', '06:00 PM', TRUE, '/images/canteens/brew-bakes.jpg'),
(9, 'Roll & Shawarma Hub', 'roll-shawarma-hub', 'RSH', 'Kathi Rolls, Paneer Wraps & Frankies', 'Smoky paneer tikka rolls, falafel wraps, and spicy schezwan frankies made fresh to order.', 'Food Court Phase 2, Counter 1', '10:30 AM', '07:30 PM', TRUE, '/images/canteens/rolls.jpg'),
(10, 'Ice Cream & Waffles Spot', 'ice-cream-waffles', 'ICW', 'Belgian Waffles & Sundae Delights', 'Warm crisp waffles drenched in melted chocolate, Death by Chocolate sundaes, and fresh fruit bowls.', 'Central Amenities Block Ground Floor', '11:00 AM', '08:00 PM', TRUE, '/images/canteens/waffles.jpg'),
(11, 'Night Owl Express', 'night-owl', 'NOE', 'Late Night Bites & Hostel Snacks', 'Hot bread omelette, bun butter jam, double cheese Maggi, and horlicks for evening study sessions.', 'Hostel Campus Entrance Gate', '05:00 PM', '10:30 PM', TRUE, '/images/canteens/night-owl.jpg'),
(12, 'Healthy Harvest Bar', 'healthy-harvest', 'HHB', 'Fresh Fruit Bowls, Salads & Smoothies', 'Nutritious fitness meals, sprout salads, protein smoothies, and millet khichdi for health-conscious campus stars.', 'Gym & Indoor Stadium Foyer', '07:30 AM', '06:00 PM', TRUE, '/images/canteens/healthy-harvest.jpg')
ON CONFLICT (id) DO NOTHING;

-- 6. PRODUCTS (Accurately mapped from uploaded menus)

-- CANTEEN 1: BLACK BUG (Menu from PDF)
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
-- Mojitos & Coolers
(1, 1, 1, 'Classic Mint Mojito', 'Crisp garden fresh mint muddled with sparkling soda and lime', 70.00, 65.00, TRUE, '/images/food/mint-mojito.jpg', 5, TRUE),
(2, 1, 1, 'Blue Lagoon Mojito', 'Vibrant citrus blue cooler with refreshing mint and crushed ice', 80.00, 75.00, TRUE, '/images/food/blue-lagoon.jpg', 5, TRUE),
(3, 1, 1, 'Green Apple Mojito', 'Tart crisp green apple blend with fizzy soda and mint', 80.00, NULL, TRUE, '/images/food/green-apple.jpg', 5, TRUE),
(4, 1, 1, 'Watermelon Mojito', 'Fresh sweet watermelon chunks crushed with cooling mint', 75.00, 70.00, TRUE, '/images/food/watermelon-mojito.jpg', 5, TRUE),
(5, 1, 1, 'Strawberry Mojito', 'Sweet berry infused refreshing cooler with fizzy soda', 80.00, NULL, TRUE, '/images/food/strawberry-mojito.jpg', 5, TRUE),
(6, 1, 1, 'Passion Fruit Mojito', 'Tropical passion fruit twist with zesty lime and bubbles', 80.00, 75.00, TRUE, '/images/food/passion-fruit.jpg', 5, TRUE),
(7, 1, 1, 'Classic Lemon Soda', 'Fizzy sweet and salted lemon refresher', 40.00, NULL, TRUE, '/images/food/lemon-soda.jpg', 3, TRUE),
-- Cold Drinks
(8, 1, 2, 'Cold Coffee', 'Creamy rich blended chilled espresso topped with chocolate dust', 60.00, 55.00, TRUE, '/images/food/cold-coffee.jpg', 5, TRUE),
(9, 1, 2, 'Chocolate Cold Coffee', 'Signature cold coffee blended with melted dark chocolate sauce', 70.00, 65.00, TRUE, '/images/food/choc-cold-coffee.jpg', 6, TRUE),
(10, 1, 2, 'Iced Lemon Tea', 'Brewed black tea infused with real lemon zest and crushed ice', 50.00, NULL, TRUE, '/images/food/iced-tea.jpg', 4, TRUE),
-- Sandwiches
(11, 1, 3, 'Grilled Veg Sandwich', 'Toasted bread packed with cucumbers, tomatoes, capsicum, and spiced green chutney', 65.00, 60.00, TRUE, '/images/food/grilled-veg-sandwich.jpg', 8, TRUE),
(12, 1, 3, 'Cheese Corn Sandwich', 'Sweet golden corn and melting mozzarella grilled to golden perfection', 75.00, 70.00, TRUE, '/images/food/cheese-corn-sandwich.jpg', 8, TRUE),
(13, 1, 3, 'Paneer Tikka Sandwich', 'Spiced roasted paneer cubes with mint mayo in toasted bread', 85.00, 80.00, TRUE, '/images/food/paneer-tikka-sandwich.jpg', 10, TRUE),
(14, 1, 3, 'Club Veg Sandwich', 'Triple-decker layered toasted sandwich with cheese, veggies, and crisps', 90.00, NULL, TRUE, '/images/food/club-sandwich.jpg', 10, TRUE),
-- Fries & Potato Sides
(15, 1, 4, 'Classic Salted French Fries', 'Crispy golden potato fingers lightly seasoned with sea salt', 60.00, 55.00, TRUE, '/images/food/salted-fries.jpg', 6, TRUE),
(16, 1, 4, 'Peri Peri Fries', 'Crispy fries tossed in zesty African peri peri spice blend', 70.00, 65.00, TRUE, '/images/food/peri-peri-fries.jpg', 6, TRUE),
(17, 1, 4, 'Loaded Cheese Fries', 'Golden fries smothered in hot melted cheddar sauce and jalapenos', 95.00, 90.00, TRUE, '/images/food/loaded-fries.jpg', 8, TRUE),
-- Burgers & Wraps
(18, 1, 5, 'Veg Burger', 'Crispy spiced vegetable patty topped with lettuce, mayo, and tomato', 75.00, 70.00, TRUE, '/images/food/veg-burger.jpg', 10, TRUE),
(19, 1, 5, 'Paneer Burger', 'Golden breaded spiced paneer patty with creamy house dressing', 95.00, 90.00, TRUE, '/images/food/paneer-burger.jpg', 10, TRUE),
(20, 1, 5, 'Spicy Veg Roll', 'Whole wheat roll packed with spicy potato chunks and crisp onions', 85.00, NULL, TRUE, '/images/food/veg-roll.jpg', 8, TRUE),
-- Quick Bites
(21, 1, 6, 'Veg Nuggets (6 pcs)', 'Crunchy golden nuggets served with tangy dipping sauce', 65.00, NULL, TRUE, '/images/food/nuggets.jpg', 7, TRUE),
(22, 1, 6, 'Cheese Balls (6 pcs)', 'Deep fried crispy cheese balls bursting with gooey melted cheese', 80.00, 75.00, TRUE, '/images/food/cheese-balls.jpg', 8, TRUE),
(23, 1, 6, 'Nachos with Cheese Dip', 'Crispy Mexican corn tortilla chips with hot melted cheese dip', 85.00, NULL, TRUE, '/images/food/nachos.jpg', 5, TRUE),
(24, 1, 6, 'Garlic Bread with Cheese', 'Toasted herb baguette with garlic butter and melted mozzarella', 80.00, 75.00, TRUE, '/images/food/garlic-bread.jpg', 8, TRUE);

-- CANTEEN 2: CAFE SEVA (SHOP 1) (Menu from PDF)
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(25, 2, 7, 'Idli (2 pcs)', 'Steaming soft rice cakes served with sambar and two fresh chutneys', 35.00, 30.00, TRUE, '/images/food/idli.jpg', 4, TRUE),
(26, 2, 7, 'Ghee Roast Dosa', 'Golden crispy rice crepe smeared with fragrant pure ghee, sambar & chutneys', 45.00, NULL, TRUE, '/images/food/dosa.jpg', 8, TRUE),
(27, 2, 7, 'Ven Pongal with Vada', 'Melt-in-mouth cumin & pepper tempered rice lentil delicacy with crispy vada', 50.00, 45.00, TRUE, '/images/food/pongal.jpg', 5, TRUE),
(28, 2, 7, 'Poori Masala (2 pcs)', 'Puffy deep-fried golden wheat breads served with spiced potato masala', 45.00, NULL, TRUE, '/images/food/poori.jpg', 7, TRUE),
(29, 2, 8, 'Sambar Rice with Appalam', 'Traditional home-style spiced lentil rice tempered in ghee with crisp appalam', 50.00, 45.00, TRUE, '/images/food/sambar-rice.jpg', 5, TRUE),
(30, 2, 8, 'Curd Rice with Pickle', 'Cooling seasoned yogurt rice tempered with mustard, curry leaves & pomegranate', 45.00, 40.00, TRUE, '/images/food/curd-rice.jpg', 4, TRUE),
(31, 2, 8, 'Special Veg Biryani', 'Fragrant basmati rice slow-cooked with garden vegetables, served with onion raitha', 80.00, 75.00, TRUE, '/images/food/veg-biryani.jpg', 6, TRUE),
(32, 2, 8, 'Egg Rice', 'Fluffy rice stir-fried with scrambled eggs, onions, and southern spices', 75.00, 70.00, FALSE, '/images/food/egg-rice.jpg', 8, TRUE),
(33, 2, 9, 'Veg Kothu Parotta', 'Shredded flaky parottas tossed on hot tawa with spices, veggies, and salna', 85.00, 80.00, TRUE, '/images/food/kothu-parotta.jpg', 10, TRUE),
(34, 2, 9, 'Veg Fried Noodles', 'Wok-tossed noodles with shredded cabbage, carrots, capsicum, and soya sauce', 70.00, 65.00, TRUE, '/images/food/veg-noodles.jpg', 8, TRUE),
(35, 2, 9, 'Egg Fried Noodles', 'Wok-tossed Hakka noodles with egg, spring onions, and oriental spices', 80.00, 75.00, FALSE, '/images/food/egg-noodles.jpg', 9, TRUE),
(36, 2, 10, 'Crispy Veg Puff', 'Golden baked flaky pastry pocket packed with spiced potatoes and peas', 20.00, NULL, TRUE, '/images/food/veg-puff.jpg', 3, TRUE),
(37, 2, 10, 'Special Egg Puff', 'Freshly baked flaky pastry with hard-boiled egg and savory onion gravy', 25.00, NULL, FALSE, '/images/food/egg-puff.jpg', 3, TRUE),
(38, 2, 10, 'Sweet Jam Bun', 'Soft bakery sweet bun stuffed with mixed fruit jam and coconut shreds', 25.00, NULL, TRUE, '/images/food/jam-bun.jpg', 2, TRUE),
(39, 2, 10, 'Fresh Cream Bun', 'Delicate fluffy bakery bun filled with sweet vanilla fresh cream', 25.00, NULL, TRUE, '/images/food/cream-bun.jpg', 2, TRUE),
(40, 2, 6, 'Kurkure Masala Munch (Pack)', 'Spicy crunchy corn puffs packet', 20.00, NULL, TRUE, '/images/food/kurkure.jpg', 1, TRUE),
(41, 2, 6, 'Lay''s Magic Masala (Pack)', 'Classic Indian spiced potato chips packet', 20.00, NULL, TRUE, '/images/food/lays.jpg', 1, TRUE),
(42, 2, 6, 'Dark Fantasy Choco Fills', 'Decadent cookies filled with molten chocolate centre', 40.00, NULL, TRUE, '/images/food/dark-fantasy.jpg', 1, TRUE);

-- CANTEEN 3: DOMINO'S VEG (Menu from PDF)
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(43, 3, 11, 'Margherita Pizza (Regular)', 'Classic crust loaded with 100% real mozzarella cheese and herb tomato sauce', 109.00, 99.00, TRUE, '/images/food/margherita.jpg', 12, TRUE),
(44, 3, 11, 'Double Cheese Margherita', 'Loaded with extra gooey melted liquid cheese and mozzarella blend', 199.00, 189.00, TRUE, '/images/food/double-cheese.jpg', 14, TRUE),
(45, 3, 11, 'Farmhouse Pizza', 'Delightful combination of onion, crisp capsicum, grilled tomato, and mushroom', 259.00, 249.00, TRUE, '/images/food/farmhouse.jpg', 15, TRUE),
(46, 3, 11, 'Peppy Paneer Pizza', 'Chunky paneer cubes, crisp capsicum, and spicy red paprika', 259.00, 249.00, TRUE, '/images/food/peppy-paneer.jpg', 15, TRUE),
(47, 3, 11, 'Veg Extravaganza', 'Black olives, onion, capsicum, mushroom, corn, tomato, jalapeno & extra cheese', 299.00, 285.00, TRUE, '/images/food/veg-extravaganza.jpg', 15, TRUE),
(48, 3, 11, 'Golden Corn Pizza Mania', 'Sweet golden American corn with herbs and mozzarella cheese', 89.00, NULL, TRUE, '/images/food/golden-corn-pizza.jpg', 10, TRUE),
(49, 3, 11, 'Garlic Breadsticks', 'Baked to golden crispness, brushed with garlic butter and Italian herbs', 109.00, 99.00, TRUE, '/images/food/garlic-breadsticks.jpg', 10, TRUE),
(50, 3, 11, 'Classic Stuffed Garlic Bread', 'Freshly baked bread stuffed with melted cheese, golden corn, and jalapenos', 159.00, 149.00, TRUE, '/images/food/stuffed-garlic-bread.jpg', 12, TRUE),
(51, 3, 11, 'Paneer Tikka Stuffed Garlic Bread', 'Filled with marinated paneer tikka, gooey cheese, and spicy mint drizzle', 179.00, 169.00, TRUE, '/images/food/paneer-garlic-bread.jpg', 12, TRUE),
(52, 3, 11, 'Taco Mexicana Veg', 'Crispy taco folded with harissa veg patty, cheese sauce, and veggies', 139.00, 129.00, TRUE, '/images/food/taco-mexicana.jpg', 10, TRUE),
(53, 3, 11, 'White Sauce Veg Pasta', 'Penne pasta tossed in velvety garlic cream sauce with sweet corn and olives', 129.00, NULL, TRUE, '/images/food/white-pasta.jpg', 10, TRUE),
(54, 3, 12, 'Choco Lava Cake', 'Signature warm chocolate cake with molten flowing chocolate centre', 109.00, 99.00, TRUE, '/images/food/choco-lava.jpg', 5, TRUE),
(55, 3, 12, 'Chocolate Brownie', 'Fudgy rich baked chocolate brownie topped with chocolate drizzle', 99.00, 89.00, TRUE, '/images/food/brownie.jpg', 5, TRUE);

-- CANTEEN 4: FRESH JUICE CORNER (Menu from PDF)
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(56, 4, 13, 'Sweet Lime (Mosambi) Juice', 'Freshly squeezed sweet lime juice rich in Vitamin C, no artificial sugar', 55.00, 50.00, TRUE, '/images/food/mosambi-juice.jpg', 4, TRUE),
(57, 4, 13, 'Watermelon Juice', 'Pure thirst-quenching sweet watermelon juice served chilled', 45.00, 40.00, TRUE, '/images/food/watermelon-juice.jpg', 3, TRUE),
(58, 4, 13, 'Pomegranate (Anar) Juice', 'Freshly extracted pure ruby pomegranate pearls juice packed with antioxidants', 75.00, 70.00, TRUE, '/images/food/pomegranate-juice.jpg', 5, TRUE),
(59, 4, 13, 'ABC Detox Juice (Apple Beetroot Carrot)', 'The ultimate campus health booster combining crisp apple, fresh beetroot, and carrot', 80.00, 75.00, TRUE, '/images/food/abc-juice.jpg', 5, TRUE),
(60, 4, 13, 'Pineapple Juice', 'Tangy sweet tropical pineapple freshly pressed to order', 55.00, 50.00, TRUE, '/images/food/pineapple-juice.jpg', 4, TRUE),
(61, 4, 14, 'Fresh Sugarcane Juice', 'Crushed cold sugarcane juice served pure with lemon and crushed ice', 35.00, 30.00, TRUE, '/images/food/sugarcane.jpg', 3, TRUE),
(62, 4, 14, 'Sugarcane with Ginger & Mint', 'Fresh sugarcane juice infused with crushed root ginger and garden mint', 40.00, 35.00, TRUE, '/images/food/sugarcane-ginger.jpg', 3, TRUE),
(63, 4, 14, 'Traditional Nannari Sarbath', 'Cooling herbal nannari root extract mixed with fresh lime juice and chilled water', 35.00, 30.00, TRUE, '/images/food/nannari.jpg', 2, TRUE),
(64, 4, 14, 'Tender Coconut Water', 'Pure natural electrolyte tender coconut water served chilled', 45.00, NULL, TRUE, '/images/food/tender-coconut.jpg', 2, TRUE);

-- CANTEEN 5: HOTSPOT (Menu from PDF)
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(65, 5, 15, 'Classic Masala Maggi', 'The quintessential college favorite: 2-minute noodles cooked with secret masala', 40.00, 35.00, TRUE, '/images/food/classic-maggi.jpg', 6, TRUE),
(66, 5, 15, 'Cheese Masala Maggi', 'Hot spicy Maggi smothered in generous grated Amul cheese', 55.00, 50.00, TRUE, '/images/food/cheese-maggi.jpg', 7, TRUE),
(67, 5, 15, 'Egg Maggi', 'Spicy Maggi noodles tossed with fluffy scrambled egg and chopped onions', 60.00, 55.00, FALSE, '/images/food/egg-maggi.jpg', 8, TRUE),
(68, 5, 15, 'South Indian Filter Coffee', 'Authentic frothy Kumbakonam style chicory blended filter coffee', 25.00, 20.00, TRUE, '/images/food/filter-coffee.jpg', 3, TRUE),
(69, 5, 15, 'Masala Chai', 'Aromatic Indian tea brewed with freshly pounded ginger, cardamom, and whole milk', 20.00, NULL, TRUE, '/images/food/masala-tea.jpg', 3, TRUE),
(70, 5, 15, 'Ginger Lemon Tea', 'Soothing hot black tea infused with ginger slices and lemon drops', 20.00, NULL, TRUE, '/images/food/ginger-tea.jpg', 3, TRUE);

-- CANTEEN 6: SOUTHERN SPICE MESS
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(71, 6, 8, 'Full South Indian Meals Thali', 'Unlimited rice, sambar, rasam, kootu, poriyal, appalam, curd & sweet', 90.00, 85.00, TRUE, '/images/food/meals-thali.jpg', 5, TRUE),
(72, 6, 7, 'Medu Vada (2 pcs)', 'Crispy golden lentil fritters served hot with coconut chutney and sambar', 30.00, 25.00, TRUE, '/images/food/medu-vada.jpg', 4, TRUE),
(73, 6, 7, 'Podi Thatte Idli', 'Thick Karnataka style flat idli tossed in spicy gun powder and melted ghee', 45.00, 40.00, TRUE, '/images/food/thatte-idli.jpg', 5, TRUE);

-- CANTEEN 7: CAMPUS CHAAT CORNER
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(74, 7, 16, 'Pani Puri (6 pcs)', 'Crisp puris stuffed with potato-chickpeas and filled with chilled mint water', 40.00, 35.00, TRUE, '/images/food/pani-puri.jpg', 4, TRUE),
(75, 7, 16, 'Special Sev Puri', 'Crispy flat papdis topped with spiced potatoes, tangy chutneys, and fine sev', 50.00, 45.00, TRUE, '/images/food/sev-puri.jpg', 5, TRUE),
(76, 7, 16, 'Mumbai Pav Bhaji', 'Thick mashed spiced vegetable curry served with two butter toasted pav buns', 70.00, 65.00, TRUE, '/images/food/pav-bhaji.jpg', 8, TRUE);

-- CANTEEN 8: BREW & BAKES KIOSK
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(77, 8, 2, 'Cafe Latte', 'Espresso shot topped with steamed milk and delicate foam art', 70.00, 65.00, TRUE, '/images/food/latte.jpg', 5, TRUE),
(78, 8, 10, 'Blueberry Muffin', 'Soft moist vanilla muffin studded with juicy wild blueberries', 55.00, 50.00, TRUE, '/images/food/muffin.jpg', 2, TRUE),
(79, 8, 2, 'Cold Coffee with Ice Cream', 'Creamy cold blended coffee crowned with a generous scoop of vanilla ice cream', 85.00, 80.00, TRUE, '/images/food/coffee-icecream.jpg', 5, TRUE);

-- CANTEEN 9: ROLL & SHAWARMA HUB
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(80, 9, 5, 'Paneer Tikka Kathi Roll', 'Tandoor seasoned paneer wrapped in flaky parotta with mint mayo and onions', 90.00, 85.00, TRUE, '/images/food/kathi-roll.jpg', 8, TRUE),
(81, 9, 5, 'Falafel Hummus Wrap', 'Crispy golden chickpea patties wrapped in pita with garlic dip and salad', 85.00, 80.00, TRUE, '/images/food/falafel-wrap.jpg', 8, TRUE);

-- CANTEEN 10: ICE CREAM & WAFFLES SPOT
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(82, 10, 12, 'Belgian Chocolate Waffle', 'Freshly baked golden waffle smothered in warm melted Belgian dark chocolate', 120.00, 110.00, TRUE, '/images/food/waffle.jpg', 9, TRUE),
(83, 10, 12, 'Death By Chocolate Sundae', 'Layers of dark chocolate cake, vanilla ice cream, hot fudge sauce & nuts', 110.00, 100.00, TRUE, '/images/food/dbc-sundae.jpg', 6, TRUE);

-- CANTEEN 11: NIGHT OWL EXPRESS
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(84, 11, 10, 'Bun Butter Jam', 'Soft sweet bun toasted and slathered with salted Amul butter and mixed fruit jam', 35.00, 30.00, TRUE, '/images/food/bun-butter-jam.jpg', 3, TRUE),
(85, 11, 8, 'Special Bread Omelette', 'Fluffy spiced two-egg masala omelette wrapped inside golden toasted bread slices', 45.00, 40.00, FALSE, '/images/food/bread-omelette.jpg', 6, TRUE),
(86, 11, 15, 'Hot Badam Milk', 'Steaming hot saffron and almond milk garnished with roasted pistachio slivers', 35.00, NULL, TRUE, '/images/food/badam-milk.jpg', 3, TRUE);

-- CANTEEN 12: HEALTHY HARVEST BAR
INSERT INTO products (id, canteen_id, category_id, name, description, price, discount_price, is_veg, image_url, prep_time_minutes, is_active) VALUES
(87, 12, 17, 'Fresh Seasonal Fruit Bowl', 'Mix of diced papaya, watermelon, apple, pomegranate, and pineapple with chia seeds', 60.00, 55.00, TRUE, '/images/food/fruit-bowl.jpg', 4, TRUE),
(88, 12, 17, 'Sprout & Corn Salad Bowl', 'Steamed sprouted moong, sweet corn, grated carrot, lemon dressing & chaat masala', 50.00, 45.00, TRUE, '/images/food/sprout-salad.jpg', 4, TRUE),
(89, 12, 17, 'Whey Protein Berry Smoothie', 'Whey isolate blended with chilled skim milk, mixed berries, and banana', 90.00, 85.00, TRUE, '/images/food/protein-smoothie.jpg', 5, TRUE)
ON CONFLICT (id) DO NOTHING;

-- 7. INITIAL INVENTORY (Stocks for all 89 products)
INSERT INTO inventory (product_id, quantity, low_stock_threshold, is_sold_out, last_restocked_at)
SELECT id, 40 + (id % 30), 10, FALSE, CURRENT_TIMESTAMP
FROM products
ON CONFLICT (product_id) DO NOTHING;

-- Set a couple of sample items with lower stock for low-stock alerts demonstration
UPDATE inventory SET quantity = 4 WHERE product_id IN (12, 45, 58, 66);

-- 8. SAMPLE DEMO ORDERS & QUEUE TOKENS
INSERT INTO orders (id, order_number, user_id, canteen_id, subtotal, tax_fee, total_amount, payment_status, order_status, payment_method, pickup_notes, estimated_prep_minutes, created_at) VALUES
(1, 'REC-ORD-20261025-001', 3, 1, 130.00, 0.00, 130.00, 'Paid', 'Ready for Pickup', 'PAY_AT_PICKUP', 'Less ice in mojito please', 10, CURRENT_TIMESTAMP - INTERVAL '25 minutes'),
(2, 'REC-ORD-20261025-002', 3, 2, 75.00, 0.00, 75.00, 'Pending', 'Preparing', 'PAY_AT_PICKUP', 'Extra chutney for idli', 8, CURRENT_TIMESTAMP - INTERVAL '12 minutes'),
(3, 'REC-ORD-20261025-003', 3, 3, 248.00, 0.00, 248.00, 'Paid', 'Accepted', 'PAY_AT_PICKUP', 'Please slice into 6 pieces', 15, CURRENT_TIMESTAMP - INTERVAL '5 minutes')
ON CONFLICT (id) DO NOTHING;

INSERT INTO order_items (id, order_id, product_id, product_name, unit_price, quantity, subtotal) VALUES
(1, 1, 1, 'Classic Mint Mojito', 65.00, 1, 65.00),
(2, 1, 11, 'Grilled Veg Sandwich', 65.00, 1, 65.00),
(3, 2, 25, 'Idli (2 pcs)', 35.00, 1, 35.00),
(4, 2, 30, 'Curd Rice with Pickle', 40.00, 1, 40.00),
(5, 3, 43, 'Margherita Pizza (Regular)', 99.00, 1, 99.00),
(6, 3, 50, 'Classic Stuffed Garlic Bread', 149.00, 1, 149.00)
ON CONFLICT (id) DO NOTHING;

INSERT INTO queue_tokens (id, order_id, token_number, canteen_code, sequence_number, qr_data, qr_image_url, is_called, created_at) VALUES
(1, 1, 'REC-BB-001', 'BB', 1, 'REC-TOKEN:REC-BB-001|ORD:REC-ORD-20261025-001|CANTEEN:1|TIME:1730000000', '/qr/REC-BB-001.png', TRUE, CURRENT_TIMESTAMP - INTERVAL '25 minutes'),
(2, 2, 'REC-CS-002', 'CS', 2, 'REC-TOKEN:REC-CS-002|ORD:REC-ORD-20261025-002|CANTEEN:2|TIME:1730000800', '/qr/REC-CS-002.png', FALSE, CURRENT_TIMESTAMP - INTERVAL '12 minutes'),
(3, 3, 'REC-DOM-003', 'DOM', 3, 'REC-TOKEN:REC-DOM-003|ORD:REC-ORD-20261025-003|CANTEEN:3|TIME:1730001200', '/qr/REC-DOM-003.png', FALSE, CURRENT_TIMESTAMP - INTERVAL '5 minutes')
ON CONFLICT (id) DO NOTHING;

INSERT INTO payments (id, order_id, payment_reference, amount, payment_method, status, verified_at, created_at) VALUES
(1, 1, 'PAY-REC-001-CASH', 130.00, 'PAY_AT_PICKUP', 'Paid', CURRENT_TIMESTAMP - INTERVAL '20 minutes', CURRENT_TIMESTAMP - INTERVAL '25 minutes'),
(2, 2, 'PAY-REC-002-PEND', 75.00, 'PAY_AT_PICKUP', 'Pending', NULL, CURRENT_TIMESTAMP - INTERVAL '12 minutes'),
(3, 3, 'PAY-REC-003-DEMOUPI', 248.00, 'UPI_DEMO', 'Paid', CURRENT_TIMESTAMP - INTERVAL '4 minutes', CURRENT_TIMESTAMP - INTERVAL '5 minutes')
ON CONFLICT (id) DO NOTHING;

INSERT INTO order_status_history (order_id, status, changed_by, comment, created_at) VALUES
(1, 'Placed', 'student@rajalakshmi.edu.in', 'Order placed by student', CURRENT_TIMESTAMP - INTERVAL '25 minutes'),
(1, 'Accepted', 'bharath.s.2025.csd@rajalakshmi.edu.in', 'Order accepted by Black Bug counter', CURRENT_TIMESTAMP - INTERVAL '22 minutes'),
(1, 'Preparing', 'bharath.s.2025.csd@rajalakshmi.edu.in', 'Kitchen started preparation', CURRENT_TIMESTAMP - INTERVAL '18 minutes'),
(1, 'Ready for Pickup', 'bharath.s.2025.csd@rajalakshmi.edu.in', 'Order token REC-BB-001 called for pickup', CURRENT_TIMESTAMP - INTERVAL '5 minutes'),
(2, 'Placed', 'student@rajalakshmi.edu.in', 'Order placed by student', CURRENT_TIMESTAMP - INTERVAL '12 minutes'),
(2, 'Accepted', 'abdulrahim.u.2025.csd@rajalakshmi.edu.in', 'Order confirmed by Cafe Seva', CURRENT_TIMESTAMP - INTERVAL '10 minutes'),
(2, 'Preparing', 'abdulrahim.u.2025.csd@rajalakshmi.edu.in', 'Tiffin in preparation', CURRENT_TIMESTAMP - INTERVAL '8 minutes'),
(3, 'Placed', 'student@rajalakshmi.edu.in', 'Order placed by student', CURRENT_TIMESTAMP - INTERVAL '5 minutes'),
(3, 'Accepted', 'system', 'Instant order confirmation', CURRENT_TIMESTAMP - INTERVAL '4 minutes')
ON CONFLICT DO NOTHING;

INSERT INTO audit_logs (user_email, action, entity_type, entity_id, details, ip_address, created_at) VALUES
('system', 'INITIAL_SEED', 'SYSTEM', '1', 'Initial REC Canteen Connect database seeded with 12 canteens and 89 items', '127.0.0.1', CURRENT_TIMESTAMP);
