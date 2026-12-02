import os
from PIL import Image, ImageDraw

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CANTEENS_DIR = os.path.join(BASE_DIR, "frontend", "images", "canteens")
FOOD_DIR = os.path.join(BASE_DIR, "frontend", "images", "food")
os.makedirs(CANTEENS_DIR, exist_ok=True)
os.makedirs(FOOD_DIR, exist_ok=True)

canteens = [
    ("black-bug.jpg", "BLACK BUG", "Mojitos, Sandwiches & Fries", (62, 27, 91), (139, 92, 246)),
    ("cafe-seva.jpg", "CAFE SEVA", "Shop 1 • South Indian Tiffin & Biryani", (180, 83, 9), (245, 158, 11)),
    ("dominos.jpg", "DOMINO'S VEG", "Hot Oven Pizzas & Garlic Bread", (185, 28, 28), (239, 68, 68)),
    ("fresh-juice.jpg", "FRESH JUICE", "100% Pure Fruit Juices & Sugarcane", (21, 128, 61), (34, 197, 94)),
    ("hotspot.jpg", "HOTSPOT", "Maggi, Filter Coffee & Chai", (194, 65, 12), (249, 115, 22)),
    ("hut-cafe.jpg", "HUT CAFE", "Shop 2 • Ice Cream Cones, Swirls & Tiffin", (219, 39, 119), (244, 114, 182)),
    ("rsc-mart.jpg", "RSC MART", "Campus Store • Juices, Snacks & Stationery", (14, 165, 233), (56, 189, 248)),
    ("wok-on.jpg", "WOK ON", "Indo-Chinese Fried Rice, Noodles & Manchurian", (220, 38, 38), (249, 115, 22)),
    ("yippee.jpg", "YIPPEE CORNER", "Signature Yippee Noodles & Quick Bites", (234, 179, 8), (245, 158, 11)),
    ("southern-spice.jpg", "SOUTHERN SPICE", "Traditional Meals & Ghee Roast", (161, 98, 7), (234, 179, 8)),
    ("chaat.jpg", "CAMPUS CHAAT", "Pani Puri, Sev Puri & Pav Bhaji", (190, 24, 93), (236, 72, 153)),
    ("brew-bakes.jpg", "BREW & BAKES", "Espresso, Muffins & Shakes", (67, 56, 202), (99, 102, 241)),
    ("default.jpg", "REC FOOD SPOT", "Rajalakshmi Engineering College", (62, 27, 91), (245, 158, 11))
]

for filename, title, subtitle, col1, col2 in canteens:
    img = Image.new("RGB", (600, 340), color=col1)
    draw = ImageDraw.Draw(img)
    for y in range(340):
        ratio = y / 340.0
        r = int(col1[0] * (1 - ratio) + col2[0] * ratio)
        g = int(col1[1] * (1 - ratio) + col2[1] * ratio)
        b = int(col1[2] * (1 - ratio) + col2[2] * ratio)
        draw.line([(0, y), (600, y)], fill=(r, g, b))
    draw.rectangle([40, 70, 560, 270], fill=(0, 0, 0, 70), outline=(255, 255, 255, 100), width=2)
    draw.text((70, 100), "RAJALAKSHMI ENGINEERING COLLEGE", fill=(251, 191, 36))
    draw.text((70, 135), title, fill=(255, 255, 255))
    draw.text((70, 185), subtitle, fill=(243, 244, 246))
    draw.text((70, 225), "REC CANTEEN CONNECT • PRE-ORDER & FAST PICKUP", fill=(229, 231, 235))
    filepath = os.path.join(CANTEENS_DIR, filename)
    img.save(filepath, "JPEG", quality=90)

# Additional food items
additional_foods = [
    # Wok On
    ("egg-fried-rice.jpg", "Egg Fried Rice", "Wok Fried Rice", (217, 119, 6)),
    ("gobi-fried-rice.jpg", "Gobi Fried Rice", "Wok Fried Rice", (220, 38, 38)),
    ("mushroom-rice.jpg", "Mushroom Rice", "Wok Fried Rice", (180, 83, 9)),
    ("paneer-rice.jpg", "Paneer Fried Rice", "Wok Fried Rice", (234, 179, 8)),
    ("paneer-noodles.jpg", "Paneer Noodles", "Wok Noodles", (249, 115, 22)),
    ("gobi-noodles.jpg", "Gobi Noodles", "Wok Noodles", (220, 38, 38)),
    ("mushroom-noodles.jpg", "Mushroom Noodles", "Wok Noodles", (180, 83, 9)),
    ("gobi-manchurian.jpg", "Gobi Manchurian", "Chinese Starter", (220, 38, 38)),
    ("paneer-manchurian.jpg", "Paneer Manchurian", "Chinese Starter", (249, 115, 22)),
    ("mushroom-manchurian.jpg", "Mushroom Manchurian", "Chinese Starter", (180, 83, 9)),
    # Yippee
    ("classic-yippee.jpg", "Classic Yippee", "Noodles", (234, 179, 8)),
    ("schezwan-yippee.jpg", "Schezwan Yippee", "Spicy Noodles", (220, 38, 38)),
    ("masala-yippee.jpg", "Masala Yippee", "Spicy Noodles", (234, 88, 12)),
    ("cheese-yippee.jpg", "Cheese Yippee", "Cheesy Noodles", (245, 158, 11)),
    ("peri-peri-yippee.jpg", "Peri-Peri Yippee", "Spicy Noodles", (220, 38, 38)),
    ("chilli-garlic-yippee.jpg", "Chilli Garlic Yippee", "Noodles", (185, 28, 28)),
    ("butter-yippee.jpg", "Butter Yippee", "Rich Noodles", (234, 179, 8)),
    ("double-masala-yippee.jpg", "Double Masala Yippee", "Noodles", (194, 65, 12)),
    ("egg-sandwich.jpg", "Egg Sandwich", "Quick Bite", (234, 179, 8)),
    # Hut Cafe
    ("vanilla-cone.jpg", "Vanilla Cone", "Ice Cream", (245, 208, 254)),
    ("chocolate-cone.jpg", "Chocolate Cone", "Ice Cream", (69, 26, 3)),
    ("butterscotch-cone.jpg", "Butterscotch Cone", "Ice Cream", (234, 179, 8)),
    ("strawberry-cone.jpg", "Strawberry Cone", "Ice Cream", (244, 114, 182)),
    ("two-in-one-cone.jpg", "Two-in-One Cone", "Ice Cream", (219, 39, 119)),
    ("vanilla-soft-serve.jpg", "Vanilla Soft Serve", "Swirl", (245, 208, 254)),
    ("chocolate-soft-serve.jpg", "Chocolate Soft Serve", "Swirl", (69, 26, 3)),
    ("twist-soft-serve.jpg", "Choc-Vanilla Twist", "Swirl", (147, 51, 234)),
    ("dairy-milk.jpg", "Dairy Milk", "Chocolate", (76, 29, 149)),
    ("kitkat.jpg", "KitKat Bar", "Chocolate", (220, 38, 38)),
    # RSC Mart
    ("cavins-shake.jpg", "Cavin's Milkshake", "Flavoured Milk", (244, 114, 182)),
    ("frooti.jpg", "Frooti Mango", "Juice", (234, 179, 8)),
    ("paperboat.jpg", "Paper Boat Drink", "Juice", (13, 148, 136)),
    ("tropicana.jpg", "Tropicana Orange", "Juice", (249, 115, 22)),
    ("rec-notebook.jpg", "REC Record Notebook", "Stationery", (62, 27, 91)),
    ("gel-pen-set.jpg", "Gel Pen (Set of 3)", "Stationery", (30, 27, 75)),
    ("exam-pad.jpg", "REC Exam Clipboard", "Stationery", (180, 83, 9)),
    ("scientific-calc.jpg", "Engineering Calculator", "Stationery", (30, 41, 59))
]

for filename, name, cat, col in additional_foods:
    img = Image.new("RGB", (400, 300), color=col)
    draw = ImageDraw.Draw(img)
    for y in range(300):
        factor = 1.0 - (y / 300.0) * 0.35
        r = int(col[0] * factor)
        g = int(col[1] * factor)
        b = int(col[2] * factor)
        draw.line([(0, y), (400, y)], fill=(r, g, b))
    draw.ellipse([100, 40, 300, 240], fill=(255, 255, 255, 50), outline=(255, 255, 255, 180), width=3)
    draw.rectangle([0, 220, 400, 300], fill=(15, 23, 42))
    draw.rectangle([0, 218, 400, 220], fill=(251, 191, 36))
    draw.text((20, 232), name, fill=(255, 255, 255))
    draw.text((20, 264), f"REC CANTEEN CONNECT • {cat.upper()}", fill=(203, 213, 225))
    filepath = os.path.join(FOOD_DIR, filename)
    img.save(filepath, "JPEG", quality=90)

print("Generated all canteen banners and additional menu images!")
