import os
import sys
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from werkzeug.security import generate_password_hash

from backend.config import Config, BASE_DIR
from backend.models import (
    Base, User, Role, UserRole, Canteen, Category, Product,
    Inventory, Cart, Order, OrderItem, QueueToken, Payment,
    OrderStatusHistory, AuditLog
)

logger = logging.getLogger("rec_canteen")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

engine = None
SessionLocal = None
db_session = None

def get_engine():
    global engine, SessionLocal, db_session
    if engine is not None:
        return engine

    target_url = Config.DATABASE_URL
    is_mysql = "mysql" in target_url
    is_postgres = target_url.startswith("postgresql")

    if is_mysql:
        try:
            logger.info(f"Connecting to MySQL relational database ({Config.MYSQL_USER}@{Config.MYSQL_HOST}:{Config.MYSQL_PORT}/{Config.MYSQL_DATABASE})...")
            # Ensure target MySQL database schema exists
            try:
                import pymysql
                raw_conn = pymysql.connect(
                    host=Config.MYSQL_HOST,
                    port=Config.MYSQL_PORT,
                    user=Config.MYSQL_USER,
                    password=Config.MYSQL_PASSWORD,
                    connect_timeout=1
                )
                with raw_conn.cursor() as cur:
                    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DATABASE}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
                raw_conn.commit()
                raw_conn.close()
            except Exception as dbe:
                logger.debug(f"Pre-check create database note: {dbe}")

            test_engine = create_engine(
                target_url,
                pool_pre_ping=True,
                pool_recycle=3600,
                connect_args={"connect_timeout": 1}
            )
            with test_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            engine = test_engine
            logger.info(f"Successfully connected to MySQL database '{Config.MYSQL_DATABASE}' on {Config.MYSQL_HOST}:{Config.MYSQL_PORT}.")
        except Exception as e:
            logger.warning(f"Could not connect to MySQL ({e}).")
            logger.info("Falling back to local SQLite database to guarantee immediate functionality without downtime.")
            sqlite_path = os.path.join(BASE_DIR, "database", "rec_canteen.db")
            os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)
            engine = create_engine(f"sqlite:///{sqlite_path}", connect_args={"check_same_thread": False})

    elif is_postgres:
        try:
            logger.info(f"Connecting to PostgreSQL at {target_url}...")
            test_engine = create_engine(target_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
            with test_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            engine = test_engine
            logger.info("Successfully connected to PostgreSQL relational database.")
        except Exception as e:
            logger.warning(f"Could not connect to PostgreSQL ({e}).")
            logger.info("Falling back to local SQLite database to guarantee immediate functionality without downtime.")
            sqlite_path = os.path.join(BASE_DIR, "database", "rec_canteen.db")
            os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)
            engine = create_engine(f"sqlite:///{sqlite_path}", connect_args={"check_same_thread": False})
    else:
        engine = create_engine(target_url, connect_args={"check_same_thread": False} if "sqlite" in target_url else {})

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db_session = scoped_session(SessionLocal)
    return engine

# Ensure engine is prepared
get_engine()

def init_db():
    """Initializes tables and ensures seed master data exists."""
    eng = get_engine()
    Base.metadata.create_all(bind=eng)
    try:
        with eng.connect() as conn:
            conn.execute(text("ALTER TABLE canteens ADD COLUMN is_open BOOLEAN DEFAULT 1"))
            conn.commit()
    except Exception:
        pass
    session = db_session()

    try:
        # 1. Ensure Roles
        roles_data = [
            ("admin", "System Administrator with full access to dashboards, canteens, inventory, and orders"),
            ("student", "Student account for browsing menus, pre-ordering, and tracking queue tokens"),
            ("canteen_staff", "Canteen operator for managing kitchen prep and QR ticket redemption")
        ]
        for name, desc in roles_data:
            existing_role = session.query(Role).filter_by(name=name).first()
            if not existing_role:
                session.add(Role(name=name, description=desc))
        session.commit()

        admin_role = session.query(Role).filter_by(name="admin").first()
        student_role = session.query(Role).filter_by(name="student").first()

        # 2. Ensure the Two Designated Administrators
        admin_accounts = [
            (
                "Bharath S (Admin)",
                Config.ADMIN_EMAILS[0],
                Config.ADMIN_1_PASSWORD,
                "251701009",
                "Computer Science & Design"
            ),
            (
                "Abdul Rahim U (Admin)",
                Config.ADMIN_EMAILS[1],
                Config.ADMIN_2_PASSWORD,
                "251701001",
                "Computer Science & Design"
            )
        ]

        for full_name, email, plain_pw, student_id, dept in admin_accounts:
            user = session.query(User).filter_by(email=email).first()
            if not user:
                user = User(
                    full_name=full_name,
                    email=email,
                    password_hash=generate_password_hash(plain_pw),
                    phone="9876543210",
                    student_id=student_id,
                    department=dept,
                    year="2025",
                    is_active=True
                )
                session.add(user)
                session.flush()
                if admin_role and admin_role not in user.roles:
                    user.roles.append(admin_role)
            else:
                # Ensure admin role is attached
                if admin_role and admin_role not in user.roles:
                    user.roles.append(admin_role)

        # 3. Demo Student Account
        student_email = "student@rajalakshmi.edu.in"
        demo_student = session.query(User).filter_by(email=student_email).first()
        if not demo_student:
            demo_student = User(
                full_name="Kavitha R (Student)",
                email=student_email,
                password_hash=generate_password_hash("student123"),
                phone="9876543212",
                student_id="251701045",
                department="Computer Science & Engineering",
                year="2025",
                is_active=True
            )
            session.add(demo_student)
            session.flush()
            if student_role and student_role not in demo_student.roles:
                demo_student.roles.append(student_role)

        session.commit()

        # 4. Check if Master Canteens and Products already exist
        canteen_count = session.query(Canteen).count()
        if canteen_count == 0:
            logger.info("Database is empty. Populating full master canteens, products, and inventory...")
            _seed_master_catalog(session)

    except Exception as e:
        session.rollback()
        logger.error(f"Error during init_db: {e}")
        raise
    finally:
        session.close()


def _seed_master_catalog(session):
    """Populates 12 Canteens, Categories, 89 Products, Inventory, and Sample Orders."""
    categories_data = [
        ("Mojitos & Coolers", "mojitos-coolers", "🍹"),
        ("Cold Drinks & Beverages", "cold-drinks-beverages", "🥤"),
        ("Sandwiches", "sandwiches", "🥪"),
        ("Fries & Potato Sides", "fries-sides", "🍟"),
        ("Burgers & Wraps", "burgers-wraps", "🍔"),
        ("Quick Bites & Snacks", "quick-bites-snacks", "🥟"),
        ("Morning Tiffin", "morning-tiffin", "🥞"),
        ("Main Course & Meals", "main-course-meals", "🍛"),
        ("Noodles & Parotta", "noodles-parotta", "🍜"),
        ("Bakery Items", "bakery-items", "🥐"),
        ("Pizzas & Garlic Breads", "pizzas-garlic-breads", "🍕"),
        ("Desserts & Sweets", "desserts-sweets", "🍰"),
        ("Fresh Fruit Juices", "fresh-fruit-juices", "🧃"),
        ("Sugarcane & Specials", "sugarcane-specials", "🎋"),
        ("Maggi & Hot Beverages", "maggi-hot-beverages", "☕"),
        ("Chaat & Street Delights", "chaat-street-delights", "🍲"),
        ("Healthy Fitness Bowls", "healthy-fitness-bowls", "🥗"),
        ("Wok Fried Rice & Manchurian", "chinese-wok", "🥡"),
        ("Ice Creams & Soft Swirls", "ice-cream-cones", "🍦"),
        ("Campus Mart & Stationery", "stationery-mart", "✏️"),
        ("Yippee Noodles Special", "yippee-noodles", "🍜")
    ]
    cat_map = {}
    for name, slug, icon in categories_data:
        c = Category(name=name, slug=slug, icon=icon)
        session.add(c)
        session.flush()
        cat_map[slug] = c.id

    canteens_data = [
        ("Black Bug", "black-bug", "BB", "Snacks, Sandwiches & Coolers Hub", "Named after REC mascot Aadhi! Signature mojitos, loaded fries, sandwiches, and student quick bites.", "Near Purple Square / Sports Complex", "08:30 AM", "05:30 PM", "/images/canteens/black-bug.jpg"),
        ("Cafe Seva (Shop 1)", "cafe-seva", "CS", "Authentic Tiffin, Biryani & Bakery", "The classic campus hub for crispy dosas, steaming idlis, egg puffs, fragrant veg biryani, and quick snacks.", "Main Academic Block Ground Floor", "08:00 AM", "05:30 PM", "/images/canteens/cafe-seva.jpg"),
        ("Domino's Veg Express", "dominos-veg", "DOM", "Fresh Baked Veg Pizzas & Garlic Bread", "Official campus pizza corner featuring golden corn pizzas, stuffed garlic breads, tacos, and choco lava cakes.", "Food Court Phase 1, Counter 3", "10:00 AM", "05:30 PM", "/images/canteens/dominos.jpg"),
        ("Fresh Juice Corner", "fresh-juice", "FJ", "100% Pure Fruit Juices & Sugarcane", "Refreshing freshly squeezed mosambi, pomegranate, ABC detox juices, fresh sugarcane juice, and cold nannari.", "Central Quadrangle Gazebo", "08:00 AM", "05:30 PM", "/images/canteens/fresh-juice.jpg"),
        ("Hotspot", "hotspot", "HS", "Maggi, Filter Coffee & Quick Chai", "The go-to student hotspot for hot classic cheese Maggi, authentic South Indian filter coffee, and tea breaks.", "Library Avenue Walkway", "08:00 AM", "05:30 PM", "/images/canteens/hotspot.jpg"),
        ("Southern Spice Mess", "southern-spice", "SS", "Traditional South Indian Thali & Tiffin", "Wholesome full meals, ghee roast dosas, medu vadas, and authentic curd rice for heavy lunchtime cravings.", "Main Dining Block Level 1", "07:30 AM", "05:30 PM", "/images/canteens/southern-spice.jpg"),
        ("Campus Chaat Corner", "campus-chaat", "CC", "Crispy Pani Puri, Bhel & Pav Bhaji", "Tangy and spicy Mumbai & Delhi street chaats made fresh with mineral water and hygiene guarantee.", "Near Mechanical Engineering Block", "11:00 AM", "05:30 PM", "/images/canteens/chaat.jpg"),
        ("Brew & Bakes Kiosk", "brew-and-bakes", "BBK", "Artisan Coffee, Muffins & Shakes", "Specialty espresso brews, frothy cappuccinos, blueberry muffins, and rich chocolate thick shakes.", "IT & Biotech Block Lobby", "08:30 AM", "05:30 PM", "/images/canteens/brew-bakes.jpg"),
        ("Hut Cafe (Shop 2)", "hut-cafe", "HC", "Ice Cream Cones, Swirls & Tiffin", "Soft serve ice cream, cones, cups, meals, and evening snacks.", "Central Amenities Block Ground Floor", "08:00 AM", "05:30 PM", "/images/canteens/hut-cafe.jpg"),
        ("RSC Mart", "rsc-mart", "RSC", "Campus Mart • Juices, Snacks & Stationery", "Official campus store for notebooks, geometry boxes, Cavin's, Keventers, chips & daily essentials.", "Student Activity Centre Lobby", "08:00 AM", "05:30 PM", "/images/canteens/rsc-mart.jpg"),
        ("Wok On", "wok-on", "WO", "Wok Tossed Fried Rice & Manchurian", "Indo-Chinese specialties: egg fried rice, paneer noodles, and spicy gobi manchurian.", "Food Court Phase 1, Counter 2", "11:00 AM", "05:30 PM", "/images/canteens/wok-on.jpg"),
        ("Yippee Corner", "yippee", "YIP", "Signature Yippee Noodles & Sandwiches", "Hot sizzling Yippee noodles, peri-peri noodles, egg sandwiches, and quick break snacks.", "Food Court Phase 2, Counter 4", "08:30 AM", "05:30 PM", "/images/canteens/yippee.jpg")
    ]
    canteen_map = {}
    for name, slug, code, tagline, desc, loc, op, cl, img in canteens_data:
        cant = Canteen(
            name=name, slug=slug, code=code, tagline=tagline,
            description=desc, location=loc, opening_time=op,
            closing_time=cl, is_active=True, is_open=True, image_url=img
        )
        session.add(cant)
        session.flush()
        canteen_map[slug] = cant.id

    # Master Products list
    products_data = [
        # Black Bug
        ("black-bug", "mojitos-coolers", "Classic Mint Mojito", "Crisp garden fresh mint muddled with sparkling soda and lime", 70.0, 65.0, True, "/images/food/mint-mojito.jpg", 5),
        ("black-bug", "mojitos-coolers", "Blue Lagoon Mojito", "Vibrant citrus blue cooler with refreshing mint and crushed ice", 80.0, 75.0, True, "/images/food/blue-lagoon.jpg", 5),
        ("black-bug", "mojitos-coolers", "Green Apple Mojito", "Tart crisp green apple blend with fizzy soda and mint", 80.0, None, True, "/images/food/green-apple.jpg", 5),
        ("black-bug", "mojitos-coolers", "Watermelon Mojito", "Fresh sweet watermelon chunks crushed with cooling mint", 75.0, 70.0, True, "/images/food/watermelon-mojito.jpg", 5),
        ("black-bug", "mojitos-coolers", "Strawberry Mojito", "Sweet berry infused refreshing cooler with fizzy soda", 80.0, None, True, "/images/food/strawberry-mojito.jpg", 5),
        ("black-bug", "mojitos-coolers", "Passion Fruit Mojito", "Tropical passion fruit twist with zesty lime and bubbles", 80.0, 75.0, True, "/images/food/passion-fruit.jpg", 5),
        ("black-bug", "mojitos-coolers", "Classic Lemon Soda", "Fizzy sweet and salted lemon refresher", 40.0, None, True, "/images/food/lemon-soda.jpg", 3),
        ("black-bug", "cold-drinks-beverages", "Cold Coffee", "Creamy rich blended chilled espresso topped with chocolate dust", 60.0, 55.0, True, "/images/food/cold-coffee.jpg", 5),
        ("black-bug", "cold-drinks-beverages", "Chocolate Cold Coffee", "Signature cold coffee blended with melted dark chocolate sauce", 70.0, 65.0, True, "/images/food/choc-cold-coffee.jpg", 6),
        ("black-bug", "cold-drinks-beverages", "Iced Lemon Tea", "Brewed black tea infused with real lemon zest and crushed ice", 50.0, None, True, "/images/food/iced-tea.jpg", 4),
        ("black-bug", "sandwiches", "Grilled Veg Sandwich", "Toasted bread packed with cucumbers, tomatoes, capsicum, and spiced green chutney", 65.0, 60.0, True, "/images/food/grilled-veg-sandwich.jpg", 8),
        ("black-bug", "sandwiches", "Cheese Corn Sandwich", "Sweet golden corn and melting mozzarella grilled to golden perfection", 75.0, 70.0, True, "/images/food/cheese-corn-sandwich.jpg", 8),
        ("black-bug", "sandwiches", "Paneer Tikka Sandwich", "Spiced roasted paneer cubes with mint mayo in toasted bread", 85.0, 80.0, True, "/images/food/paneer-tikka-sandwich.jpg", 10),
        ("black-bug", "sandwiches", "Club Veg Sandwich", "Triple-decker layered toasted sandwich with cheese, veggies, and crisps", 90.0, None, True, "/images/food/club-sandwich.jpg", 10),
        ("black-bug", "fries-sides", "Classic Salted French Fries", "Crispy golden potato fingers lightly seasoned with sea salt", 60.0, 55.0, True, "/images/food/salted-fries.jpg", 6),
        ("black-bug", "fries-sides", "Peri Peri Fries", "Crispy fries tossed in zesty African peri peri spice blend", 70.0, 65.0, True, "/images/food/peri-peri-fries.jpg", 6),
        ("black-bug", "fries-sides", "Loaded Cheese Fries", "Golden fries smothered in hot melted cheddar sauce and jalapenos", 95.0, 90.0, True, "/images/food/loaded-fries.jpg", 8),
        ("black-bug", "burgers-wraps", "Veg Burger", "Crispy spiced vegetable patty topped with lettuce, mayo, and tomato", 75.0, 70.0, True, "/images/food/veg-burger.jpg", 10),
        ("black-bug", "burgers-wraps", "Paneer Burger", "Golden breaded spiced paneer patty with creamy house dressing", 95.0, 90.0, True, "/images/food/paneer-burger.jpg", 10),
        ("black-bug", "burgers-wraps", "Spicy Veg Roll", "Whole wheat roll packed with spicy potato chunks and crisp onions", 85.0, None, True, "/images/food/veg-roll.jpg", 8),
        ("black-bug", "quick-bites-snacks", "Veg Nuggets (6 pcs)", "Crunchy golden nuggets served with tangy dipping sauce", 65.0, None, True, "/images/food/nuggets.jpg", 7),
        ("black-bug", "quick-bites-snacks", "Cheese Balls (6 pcs)", "Deep fried crispy cheese balls bursting with gooey melted cheese", 80.0, 75.0, True, "/images/food/cheese-balls.jpg", 8),
        ("black-bug", "quick-bites-snacks", "Nachos with Cheese Dip", "Crispy Mexican corn tortilla chips with hot melted cheese dip", 85.0, None, True, "/images/food/nachos.jpg", 5),
        ("black-bug", "quick-bites-snacks", "Garlic Bread with Cheese", "Toasted herb baguette with garlic butter and melted mozzarella", 80.0, 75.0, True, "/images/food/garlic-bread.jpg", 8),

        # Cafe Seva (Shop 1)
        ("cafe-seva", "morning-tiffin", "Idli (2 pcs)", "Steaming soft rice cakes served with sambar and two fresh chutneys", 35.0, 30.0, True, "/images/food/idli.jpg", 4),
        ("cafe-seva", "morning-tiffin", "Ghee Roast Dosa", "Golden crispy rice crepe smeared with fragrant pure ghee, sambar & chutneys", 45.0, None, True, "/images/food/dosa.jpg", 8),
        ("cafe-seva", "morning-tiffin", "Ven Pongal with Vada", "Melt-in-mouth cumin & pepper tempered rice lentil delicacy with crispy vada", 50.0, 45.0, True, "/images/food/pongal.jpg", 5),
        ("cafe-seva", "morning-tiffin", "Poori Masala (2 pcs)", "Puffy deep-fried golden wheat breads served with spiced potato masala", 45.0, None, True, "/images/food/poori.jpg", 7),
        ("cafe-seva", "main-course-meals", "Sambar Rice with Appalam", "Traditional home-style spiced lentil rice tempered in ghee with crisp appalam", 50.0, 45.0, True, "/images/food/sambar-rice.jpg", 5),
        ("cafe-seva", "main-course-meals", "Curd Rice with Pickle", "Cooling seasoned yogurt rice tempered with mustard, curry leaves & pomegranate", 45.0, 40.0, True, "/images/food/curd-rice.jpg", 4),
        ("cafe-seva", "main-course-meals", "Special Veg Biryani", "Fragrant basmati rice slow-cooked with garden vegetables, served with onion raitha", 80.0, 75.0, True, "/images/food/veg-biryani.jpg", 6),
        ("cafe-seva", "main-course-meals", "Egg Rice", "Fluffy rice stir-fried with scrambled eggs, onions, and southern spices", 75.0, 70.0, False, "/images/food/egg-rice.jpg", 8),
        ("cafe-seva", "noodles-parotta", "Veg Kothu Parotta", "Shredded flaky parottas tossed on hot tawa with spices, veggies, and salna", 85.0, 80.0, True, "/images/food/kothu-parotta.jpg", 10),
        ("cafe-seva", "noodles-parotta", "Veg Fried Noodles", "Wok-tossed noodles with shredded cabbage, carrots, capsicum, and soya sauce", 70.0, 65.0, True, "/images/food/veg-noodles.jpg", 8),
        ("cafe-seva", "noodles-parotta", "Egg Fried Noodles", "Wok-tossed Hakka noodles with egg, spring onions, and oriental spices", 80.0, 75.0, False, "/images/food/egg-noodles.jpg", 9),
        ("cafe-seva", "bakery-items", "Crispy Veg Puff", "Golden baked flaky pastry pocket packed with spiced potatoes and peas", 20.0, None, True, "/images/food/veg-puff.jpg", 3),
        ("cafe-seva", "bakery-items", "Special Egg Puff", "Freshly baked flaky pastry with hard-boiled egg and savory onion gravy", 25.0, None, False, "/images/food/egg-puff.jpg", 3),
        ("cafe-seva", "bakery-items", "Sweet Jam Bun", "Soft bakery sweet bun stuffed with mixed fruit jam and coconut shreds", 25.0, None, True, "/images/food/jam-bun.jpg", 2),
        ("cafe-seva", "bakery-items", "Fresh Cream Bun", "Delicate fluffy bakery bun filled with sweet vanilla fresh cream", 25.0, None, True, "/images/food/cream-bun.jpg", 2),
        ("cafe-seva", "quick-bites-snacks", "Kurkure Masala Munch (Pack)", "Spicy crunchy corn puffs packet", 20.0, None, True, "/images/food/kurkure.jpg", 1),
        ("cafe-seva", "quick-bites-snacks", "Lay's Magic Masala (Pack)", "Classic Indian spiced potato chips packet", 20.0, None, True, "/images/food/lays.jpg", 1),
        ("cafe-seva", "quick-bites-snacks", "Dark Fantasy Choco Fills", "Decadent cookies filled with molten chocolate centre", 40.0, None, True, "/images/food/dark-fantasy.jpg", 1),

        # Domino's Veg Express
        ("dominos-veg", "pizzas-garlic-breads", "Margherita Pizza (Regular)", "Classic crust loaded with 100% real mozzarella cheese and herb tomato sauce", 109.0, 99.0, True, "/images/food/margherita.jpg", 12),
        ("dominos-veg", "pizzas-garlic-breads", "Double Cheese Margherita", "Loaded with extra gooey melted liquid cheese and mozzarella blend", 199.0, 189.0, True, "/images/food/double-cheese.jpg", 14),
        ("dominos-veg", "pizzas-garlic-breads", "Farmhouse Pizza", "Delightful combination of onion, crisp capsicum, grilled tomato, and mushroom", 259.0, 249.0, True, "/images/food/farmhouse.jpg", 15),
        ("dominos-veg", "pizzas-garlic-breads", "Peppy Paneer Pizza", "Chunky paneer cubes, crisp capsicum, and spicy red paprika", 259.0, 249.0, True, "/images/food/peppy-paneer.jpg", 15),
        ("dominos-veg", "pizzas-garlic-breads", "Veg Extravaganza", "Black olives, onion, capsicum, mushroom, corn, tomato, jalapeno & extra cheese", 299.0, 285.0, True, "/images/food/veg-extravaganza.jpg", 15),
        ("dominos-veg", "pizzas-garlic-breads", "Golden Corn Pizza Mania", "Sweet golden American corn with herbs and mozzarella cheese", 89.0, None, True, "/images/food/golden-corn-pizza.jpg", 10),
        ("dominos-veg", "pizzas-garlic-breads", "Garlic Breadsticks", "Baked to golden crispness, brushed with garlic butter and Italian herbs", 109.0, 99.0, True, "/images/food/garlic-breadsticks.jpg", 10),
        ("dominos-veg", "pizzas-garlic-breads", "Classic Stuffed Garlic Bread", "Freshly baked bread stuffed with melted cheese, golden corn, and jalapenos", 159.0, 149.0, True, "/images/food/stuffed-garlic-bread.jpg", 12),
        ("dominos-veg", "pizzas-garlic-breads", "Paneer Tikka Stuffed Garlic Bread", "Filled with marinated paneer tikka, gooey cheese, and spicy mint drizzle", 179.0, 169.0, True, "/images/food/paneer-garlic-bread.jpg", 12),
        ("dominos-veg", "pizzas-garlic-breads", "Taco Mexicana Veg", "Crispy taco folded with harissa veg patty, cheese sauce, and veggies", 139.0, 129.0, True, "/images/food/taco-mexicana.jpg", 10),
        ("dominos-veg", "pizzas-garlic-breads", "White Sauce Veg Pasta", "Penne pasta tossed in velvety garlic cream sauce with sweet corn and olives", 129.0, None, True, "/images/food/white-pasta.jpg", 10),
        ("dominos-veg", "desserts-sweets", "Choco Lava Cake", "Signature warm chocolate cake with molten flowing chocolate centre", 109.0, 99.0, True, "/images/food/choco-lava.jpg", 5),
        ("dominos-veg", "desserts-sweets", "Chocolate Brownie", "Fudgy rich baked chocolate brownie topped with chocolate drizzle", 99.0, 89.0, True, "/images/food/brownie.jpg", 5),

        # Fresh Juice Corner
        ("fresh-juice", "fresh-fruit-juices", "Sweet Lime (Mosambi) Juice", "Freshly squeezed sweet lime juice rich in Vitamin C, no artificial sugar", 55.0, 50.0, True, "/images/food/mosambi-juice.jpg", 4),
        ("fresh-juice", "fresh-fruit-juices", "Watermelon Juice", "Pure thirst-quenching sweet watermelon juice served chilled", 45.0, 40.0, True, "/images/food/watermelon-juice.jpg", 3),
        ("fresh-juice", "fresh-fruit-juices", "Pomegranate (Anar) Juice", "Freshly extracted pure ruby pomegranate pearls juice packed with antioxidants", 75.0, 70.0, True, "/images/food/pomegranate-juice.jpg", 5),
        ("fresh-juice", "fresh-fruit-juices", "ABC Detox Juice", "The ultimate campus health booster combining crisp apple, fresh beetroot, and carrot", 80.0, 75.0, True, "/images/food/abc-juice.jpg", 5),
        ("fresh-juice", "fresh-fruit-juices", "Pineapple Juice", "Tangy sweet tropical pineapple freshly pressed to order", 55.0, 50.0, True, "/images/food/pineapple-juice.jpg", 4),
        ("fresh-juice", "sugarcane-specials", "Fresh Sugarcane Juice", "Crushed cold sugarcane juice served pure with lemon and crushed ice", 35.0, 30.0, True, "/images/food/sugarcane.jpg", 3),
        ("fresh-juice", "sugarcane-specials", "Sugarcane with Ginger & Mint", "Fresh sugarcane juice infused with crushed root ginger and garden mint", 40.0, 35.0, True, "/images/food/sugarcane-ginger.jpg", 3),
        ("fresh-juice", "sugarcane-specials", "Traditional Nannari Sarbath", "Cooling herbal nannari root extract mixed with fresh lime juice and chilled water", 35.0, 30.0, True, "/images/food/nannari.jpg", 2),
        ("fresh-juice", "sugarcane-specials", "Tender Coconut Water", "Pure natural electrolyte tender coconut water served chilled", 45.0, None, True, "/images/food/tender-coconut.jpg", 2),

        # Hotspot
        ("hotspot", "maggi-hot-beverages", "Classic Masala Maggi", "The quintessential college favorite: 2-minute noodles cooked with secret masala", 40.0, 35.0, True, "/images/food/classic-maggi.jpg", 6),
        ("hotspot", "maggi-hot-beverages", "Cheese Masala Maggi", "Hot spicy Maggi smothered in generous grated Amul cheese", 55.0, 50.0, True, "/images/food/cheese-maggi.jpg", 7),
        ("hotspot", "maggi-hot-beverages", "Egg Maggi", "Spicy Maggi noodles tossed with fluffy scrambled egg and chopped onions", 60.0, 55.0, False, "/images/food/egg-maggi.jpg", 8),
        ("hotspot", "maggi-hot-beverages", "South Indian Filter Coffee", "Authentic frothy Kumbakonam style chicory blended filter coffee", 25.0, 20.0, True, "/images/food/filter-coffee.jpg", 3),
        ("hotspot", "maggi-hot-beverages", "Masala Chai", "Aromatic Indian tea brewed with freshly pounded ginger, cardamom, and whole milk", 20.0, None, True, "/images/food/masala-tea.jpg", 3),
        ("hotspot", "maggi-hot-beverages", "Ginger Lemon Tea", "Soothing hot black tea infused with ginger slices and lemon drops", 20.0, None, True, "/images/food/ginger-tea.jpg", 3),

        # Southern Spice Mess
        ("southern-spice", "main-course-meals", "Full South Indian Meals Thali", "Unlimited rice, sambar, rasam, kootu, poriyal, appalam, curd & sweet", 90.0, 85.0, True, "/images/food/meals-thali.jpg", 5),
        ("southern-spice", "morning-tiffin", "Medu Vada (2 pcs)", "Crispy golden lentil fritters served hot with coconut chutney and sambar", 30.0, 25.0, True, "/images/food/medu-vada.jpg", 4),
        ("southern-spice", "morning-tiffin", "Podi Thatte Idli", "Thick Karnataka style flat idli tossed in spicy gun powder and melted ghee", 45.0, 40.0, True, "/images/food/thatte-idli.jpg", 5),

        # Campus Chaat Corner
        ("campus-chaat", "chaat-street-delights", "Pani Puri (6 pcs)", "Crisp puris stuffed with potato-chickpeas and filled with chilled mint water", 40.0, 35.0, True, "/images/food/pani-puri.jpg", 4),
        ("campus-chaat", "chaat-street-delights", "Special Sev Puri", "Crispy flat papdis topped with spiced potatoes, tangy chutneys, and fine sev", 50.0, 45.0, True, "/images/food/sev-puri.jpg", 5),
        ("campus-chaat", "chaat-street-delights", "Mumbai Pav Bhaji", "Thick mashed spiced vegetable curry served with two butter toasted pav buns", 70.0, 65.0, True, "/images/food/pav-bhaji.jpg", 8),

        # Brew & Bakes Kiosk
        ("brew-and-bakes", "cold-drinks-beverages", "Cafe Latte", "Espresso shot topped with steamed milk and delicate foam art", 70.0, 65.0, True, "/images/food/latte.jpg", 5),
        ("brew-and-bakes", "bakery-items", "Blueberry Muffin", "Soft moist vanilla muffin studded with juicy wild blueberries", 55.0, 50.0, True, "/images/food/muffin.jpg", 2),
        ("brew-and-bakes", "cold-drinks-beverages", "Cold Coffee with Ice Cream", "Creamy cold blended coffee crowned with a generous scoop of vanilla ice cream", 85.0, 80.0, True, "/images/food/coffee-icecream.jpg", 5),

        # Hut Cafe (Shop 2)
        ("hut-cafe", "ice-cream-cones", "Vanilla Soft Serve Swirl", "Creamy chilled vanilla soft serve swirl in crisp waffle cone", 35.0, 30.0, True, "/images/food/vanilla-cone.jpg", 2),
        ("hut-cafe", "ice-cream-cones", "Vanilla Chocolate-Dip Cone", "Crisp cone filled with vanilla soft serve dipped in hardening Belgian chocolate", 45.0, 40.0, True, "/images/food/choc-dip-cone.jpg", 2),
        ("hut-cafe", "ice-cream-cones", "Butterscotch Crunch Cone", "Butterscotch ice cream loaded with crunchy praline chunks", 45.0, None, True, "/images/food/butterscotch-cone.jpg", 2),
        ("hut-cafe", "ice-cream-cones", "Vanilla-Chocolate Twist Soft Serve", "Dual swirl of velvety vanilla and rich Dutch chocolate", 40.0, 35.0, True, "/images/food/twist-softserve.jpg", 2),
        ("hut-cafe", "ice-cream-cones", "Chocolate Ice Cream Cup", "Rich chocolate ice cream cup served with wooden spoon", 35.0, None, True, "/images/food/choc-cup.jpg", 1),
        ("hut-cafe", "main-course-meals", "Sambar Rice with Appalam", "Wholesome home-style sambar rice tempered with mustard & ghee", 50.0, 45.0, True, "/images/food/sambar-rice.jpg", 5),
        ("hut-cafe", "main-course-meals", "Special Egg Rice", "Fluffy rice stir fried with scrambled egg, onions and pepper", 75.0, 70.0, False, "/images/food/egg-rice.jpg", 7),
        ("hut-cafe", "noodles-parotta", "Veg Hakka Noodles", "Stir-fried noodles with crisp cabbage, capsicum and carrots", 70.0, 65.0, True, "/images/food/veg-noodles.jpg", 8),
        ("hut-cafe", "sandwiches", "Special Bread Omelette", "Toasted sandwich bread stuffed with double-egg spiced masala omelette", 45.0, 40.0, False, "/images/food/bread-omelette.jpg", 6),
        ("hut-cafe", "bakery-items", "Crispy Egg Puff", "Flaky golden bakery puff stuffed with boiled egg and onion gravy", 25.0, None, False, "/images/food/egg-puff.jpg", 2),
        ("hut-cafe", "desserts-sweets", "Dairy Milk Chocolate (Pack)", "Smooth Cadbury Dairy Milk chocolate bar", 40.0, None, True, "/images/food/dairy-milk.jpg", 1),
        ("hut-cafe", "desserts-sweets", "Nestle KitKat (4 Finger)", "Crispy wafer fingers covered in smooth milk chocolate", 30.0, None, True, "/images/food/kitkat.jpg", 1),

        # RSC Mart (Stationery, Juices & Essentials)
        ("rsc-mart", "stationery-mart", "Classmate Long Record Notebook", "Hardbound ruled record notebook 192 pages for labs and notes", 65.0, 60.0, True, "/images/food/record-notebook.jpg", 1),
        ("rsc-mart", "stationery-mart", "REC Engineering Exam Pad", "Sturdy smooth acrylic clip exam writing pad", 75.0, 70.0, True, "/images/food/exam-pad.jpg", 1),
        ("rsc-mart", "stationery-mart", "Reynolds Ballpoint Pens (Pack of 3)", "Smooth flow blue ballpoint pens for examinations", 30.0, None, True, "/images/food/pens-pack.jpg", 1),
        ("rsc-mart", "stationery-mart", "Camlin Geometry Box", "Precision compass, divider, protractor, set squares and ruler set", 95.0, 90.0, True, "/images/food/geometry-box.jpg", 1),
        ("rsc-mart", "stationery-mart", "Pastel Sticky Notes & Highlighter Set", "Self-adhesive memo pads with neon chisel highlighter", 45.0, None, True, "/images/food/sticky-notes.jpg", 1),
        ("rsc-mart", "cold-drinks-beverages", "Cavin's Chocolate Milkshake", "Rich thick chocolate flavored sterilized milk tetra pack", 40.0, 35.0, True, "/images/food/cavins-choc.jpg", 1),
        ("rsc-mart", "cold-drinks-beverages", "Keventers Cold Coffee (Bottle)", "Chilled classic hazelnut cold coffee bottle", 65.0, 60.0, True, "/images/food/keventers.jpg", 1),
        ("rsc-mart", "cold-drinks-beverages", "Frooti Fresh Mango Drink", "Juicy mango drink with real Alphonso pulp", 20.0, None, True, "/images/food/frooti.jpg", 1),
        ("rsc-mart", "quick-bites-snacks", "Pringles Sour Cream & Onion", "Crunchy stacked potato crisps canister", 110.0, 105.0, True, "/images/food/pringles.jpg", 1),
        ("rsc-mart", "quick-bites-snacks", "Lay's India's Magic Masala", "Crunchy spiced potato chips packet", 20.0, None, True, "/images/food/lays.jpg", 1),
        ("rsc-mart", "quick-bites-snacks", "Kurkure Masala Munch", "Spicy corn and lentil crunchy curls", 20.0, None, True, "/images/food/kurkure.jpg", 1),
        ("rsc-mart", "desserts-sweets", "Cadbury Dairy Milk Silk", "Creamier, smoother, velvet Cadbury silk bar", 85.0, 80.0, True, "/images/food/silk.jpg", 1),

        # Wok On
        ("wok-on", "chinese-wok", "Egg Fried Rice", "Wok-tossed basmati rice with scrambled egg, scallions, and soy spices", 85.0, 80.0, False, "/images/food/egg-fried-rice.jpg", 10),
        ("wok-on", "chinese-wok", "Gobi Fried Rice", "Fragrant rice stir-fried with crispy cauliflower florets and celery", 90.0, 85.0, True, "/images/food/gobi-fried-rice.jpg", 10),
        ("wok-on", "chinese-wok", "Paneer Fried Rice", "Wok-seared paneer cubes tossed with fluffy rice, carrots and spring onions", 105.0, 99.0, True, "/images/food/paneer-fried-rice.jpg", 12),
        ("wok-on", "chinese-wok", "Mushroom Fried Rice", "Button mushrooms sauteed in dark soy sauce, white pepper and basmati rice", 100.0, 95.0, True, "/images/food/mushroom-fried-rice.jpg", 10),
        ("wok-on", "chinese-wok", "Egg Hakka Noodles", "Stir-fried noodles with egg strands, shredded cabbage and mild spices", 90.0, 85.0, False, "/images/food/egg-noodles.jpg", 10),
        ("wok-on", "chinese-wok", "Paneer Schezwan Noodles", "Fiery Schezwan noodles loaded with paneer cubes and red chilies", 105.0, 99.0, True, "/images/food/paneer-noodles.jpg", 11),
        ("wok-on", "chinese-wok", "Crispy Gobi Manchurian (Dry)", "Battered deep fried cauliflower florets tossed in tangy garlic-ginger soy sauce", 95.0, 90.0, True, "/images/food/gobi-manchurian.jpg", 10),
        ("wok-on", "chinese-wok", "Spicy Paneer Manchurian", "Golden paneer cubes tossed in spicy Indo-Chinese chili sauce with peppers", 115.0, 109.0, True, "/images/food/paneer-manchurian.jpg", 12),
        ("wok-on", "chinese-wok", "Mushroom Manchurian Gravy", "Tender mushrooms simmered in thick aromatic Manchurian gravy", 110.0, 105.0, True, "/images/food/mushroom-manchurian.jpg", 12),

        # Yippee Corner
        ("yippee", "yippee-noodles", "Classic Masala Yippee", "Signature non-sticky round noodles cooked with original magic masala", 40.0, 35.0, True, "/images/food/classic-yippee.jpg", 6),
        ("yippee", "yippee-noodles", "Cheese Blast Yippee", "Hot steaming Yippee noodles smothered in velvety melted cheddar & mozzarella", 60.0, 55.0, True, "/images/food/cheese-yippee.jpg", 7),
        ("yippee", "yippee-noodles", "Schezwan Spicy Yippee", "Fiery wok-tossed Yippee noodles with hot schezwan sauce and veggies", 50.0, 45.0, True, "/images/food/schezwan-yippee.jpg", 6),
        ("yippee", "yippee-noodles", "Peri-Peri Masala Yippee", "Zesty African peri-peri spiced Yippee noodles with capsicum", 55.0, 50.0, True, "/images/food/peri-yippee.jpg", 6),
        ("yippee", "yippee-noodles", "Butter Tadka Yippee", "Rich Amul butter tempered Yippee with aromatic garlic and green chilies", 50.0, 45.0, True, "/images/food/butter-yippee.jpg", 6),
        ("yippee", "yippee-noodles", "Double Masala Yippee", "Extra spicy double sachet masala seasoned noodles with crunchy onion topping", 45.0, 40.0, True, "/images/food/double-masala-yippee.jpg", 6),
        ("yippee", "sandwiches", "Yippee Bread Omelette", "Campus favorite fluffy egg omelette toasted inside golden bread slices", 45.0, 40.0, False, "/images/food/bread-omelette.jpg", 6),
        ("yippee", "sandwiches", "Grilled Cheese Sandwich", "Golden grilled bread layered with spiced veggies and melted cheese", 65.0, 60.0, True, "/images/food/grilled-veg-sandwich.jpg", 7),
        ("yippee", "fries-sides", "Peri Peri French Fries", "Crispy deep-fried potato fries dusted with tangy peri-peri seasoning", 65.0, 60.0, True, "/images/food/peri-peri-fries.jpg", 6)
    ]

    for c_slug, cat_slug, name, desc, price, disc, is_veg, img, prep in products_data:
        canteen_id = canteen_map.get(c_slug)
        category_id = cat_map.get(cat_slug)
        p = Product(
            canteen_id=canteen_id,
            category_id=category_id,
            name=name,
            description=desc,
            price=price,
            discount_price=disc,
            is_veg=is_veg,
            image_url=img,
            prep_time_minutes=prep,
            is_active=True
        )
        session.add(p)
        session.flush()

        # Seed initial inventory
        initial_stock = 35 if p.id % 4 != 0 else 5  # Give a few items low stock for alerts
        inv = Inventory(
            product_id=p.id,
            quantity=initial_stock,
            low_stock_threshold=10,
            is_sold_out=False
        )
        session.add(inv)

    session.commit()
    logger.info(f"Seeded {len(products_data)} products across 12 canteens with inventory!")
