import urllib.request, urllib.parse, json, io, os, sys, time
from PIL import Image, ImageEnhance

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FOOD_DIR = os.path.join(BASE_DIR, "frontend", "images", "food")
os.makedirs(FOOD_DIR, exist_ok=True)

USER_AGENT = "RecCanteenConnectApp/1.0 (https://rajalakshmi.org; canteen-bot@rajalakshmi.edu.in) Python-urllib/3.11"

DISH_SEARCH_MAP = {
    # Black Bug
    "mint-mojito.jpg": "mint mojito glass",
    "blue-lagoon.jpg": "blue lagoon cocktail",
    "green-apple.jpg": "green apple cocktail glass",
    "watermelon-mojito.jpg": "watermelon cooler glass",
    "strawberry-mojito.jpg": "strawberry drink glass",
    "passion-fruit.jpg": "passion fruit juice glass",
    "lemon-soda.jpg": "lemon soda glass",
    "cold-coffee.jpg": "iced coffee glass chocolate",
    "choc-cold-coffee.jpg": "iced mocha glass",
    "iced-tea.jpg": "iced tea glass lemon",
    "grilled-veg-sandwich.jpg": "grilled vegetable sandwich",
    "cheese-corn-sandwich.jpg": "cheese sandwich toast",
    "paneer-tikka-sandwich.jpg": "paneer sandwich grilled",
    "club-sandwich.jpg": "club sandwich fries",
    "salted-fries.jpg": "french fries golden",
    "peri-peri-fries.jpg": "seasoned french fries",
    "loaded-fries.jpg": "cheese fries",
    "veg-burger.jpg": "veggie burger lettuce",
    "paneer-burger.jpg": "burger sesame bun",
    "veg-roll.jpg": "kathi roll frankie",
    "nuggets.jpg": "fried nuggets dip",
    "cheese-balls.jpg": "cheese balls snack",
    "nachos.jpg": "nachos cheese dip",
    "garlic-bread.jpg": "garlic bread herbs",

    # Cafe Seva (Shop 1)
    "idli.jpg": "idli sambar",
    "dosa.jpg": "masala dosa",
    "pongal.jpg": "ven pongal",
    "poori.jpg": "poori masala",
    "sambar-rice.jpg": "sambar sadam",
    "curd-rice.jpg": "curd rice",
    "veg-biryani.jpg": "dum biryani plate",
    "egg-rice.jpg": "egg fried rice bowl",
    "kothu-parotta.jpg": "kothu parotta",
    "veg-noodles.jpg": "hakka noodles vegetable",
    "egg-noodles.jpg": "egg noodles",
    "veg-puff.jpg": "curry puff",
    "egg-puff.jpg": "egg puff",
    "jam-bun.jpg": "sweet bun bakery",
    "cream-bun.jpg": "cream bun",
    "kurkure.jpg": "namkeen snack bowl",
    "lays.jpg": "potato chips bowl",
    "dark-fantasy.jpg": "chocolate cookies",

    # Domino's Veg Express
    "margherita.jpg": "margherita originale",
    "double-cheese.jpg": "cheese pizza",
    "farmhouse.jpg": "vegetarian pizza",
    "peppy-paneer.jpg": "paneer pizza",
    "veg-extravaganza.jpg": "vegetable pizza olives",
    "golden-corn-pizza.jpg": "corn pizza",
    "garlic-breadsticks.jpg": "garlic breadsticks",
    "stuffed-garlic-bread.jpg": "stuffed garlic bread",
    "paneer-garlic-bread.jpg": "garlic bread",
    "taco-mexicana.jpg": "taco plate",
    "white-pasta.jpg": "penne pasta white sauce",
    "choco-lava.jpg": "molten chocolate lava cake",
    "brownie.jpg": "chocolate brownie",

    # Fresh Juice Corner
    "mosambi-juice.jpg": "citrus juice glass",
    "watermelon-juice.jpg": "watermelon juice",
    "pomegranate-juice.jpg": "pomegranate juice",
    "abc-juice.jpg": "beetroot juice glass",
    "pineapple-juice.jpg": "pineapple juice",
    "sugarcane.jpg": "sugarcane juice",
    "sugarcane-ginger.jpg": "sugarcane juice",
    "nannari.jpg": "lemon iced drink",
    "tender-coconut.jpg": "tender coconut",

    # Hotspot
    "classic-maggi.jpg": "instant noodles bowl",
    "cheese-maggi.jpg": "cheese noodles",
    "egg-maggi.jpg": "ramen egg bowl",
    "filter-coffee.jpg": "south indian filter coffee",
    "masala-tea.jpg": "masala chai glass",
    "ginger-tea.jpg": "ginger tea glass",

    # Southern Spice Mess
    "meals-thali.jpg": "south indian thali",
    "medu-vada.jpg": "medu vada",
    "thatte-idli.jpg": "idli plate",

    # Campus Chaat Corner
    "pani-puri.jpg": "pani puri",
    "sev-puri.jpg": "sev puri",
    "pav-bhaji.jpg": "pav bhaji",

    # Brew & Bakes Kiosk
    "latte.jpg": "cafe latte foam",
    "muffin.jpg": "blueberry muffin",
    "coffee-icecream.jpg": "affogato coffee ice cream",

    # Hut Cafe (Shop 2)
    "vanilla-cone.jpg": "soft serve ice cream cone",
    "choc-dip-cone.jpg": "chocolate ice cream cone",
    "butterscotch-cone.jpg": "ice cream cone waffle",
    "twist-softserve.jpg": "twist soft serve",
    "choc-cup.jpg": "chocolate ice cream cup",
    "bread-omelette.jpg": "omelette sandwich",
    "dairy-milk.jpg": "chocolate bar",
    "kitkat.jpg": "kitkat bar",

    # RSC Mart
    "record-notebook.jpg": "notebook spiral",
    "exam-pad.jpg": "clipboard document",
    "pens-pack.jpg": "pens set",
    "geometry-box.jpg": "drawing compass ruler",
    "sticky-notes.jpg": "sticky notes post it",
    "cavins-choc.jpg": "chocolate milkshake",
    "keventers.jpg": "coffee glass bottle",
    "frooti.jpg": "mango drink",
    "pringles.jpg": "potato crisps",
    "silk.jpg": "chocolate bar chunks",

    # Wok On
    "egg-fried-rice.jpg": "egg fried rice",
    "gobi-fried-rice.jpg": "fried rice bowl",
    "paneer-fried-rice.jpg": "fried rice vegetables",
    "mushroom-fried-rice.jpg": "mushroom fried rice",
    "paneer-noodles.jpg": "fried noodles vegetables",
    "gobi-manchurian.jpg": "gobi manchurian",
    "paneer-manchurian.jpg": "chilli paneer",
    "mushroom-manchurian.jpg": "manchurian gravy",

    # Yippee Corner
    "classic-yippee.jpg": "noodles bowl",
    "cheese-yippee.jpg": "cheesy noodles",
    "schezwan-yippee.jpg": "spicy noodles",
    "peri-yippee.jpg": "noodles bowl peppers",
    "butter-yippee.jpg": "butter noodles",
    "double-masala-yippee.jpg": "curry noodles"
}

def fetch_image_from_query(query, out_path):
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrsearch={urllib.parse.quote(query)}&gsrlimit=3&prop=imageinfo&iiprop=url|mime"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    
    pages = data.get("query", {}).get("pages", {})
    for pid, pdata in pages.items():
        info = pdata.get("imageinfo", [{}])[0]
        mime = info.get("mime", "")
        img_url = info.get("url", "")
        if not img_url:
            continue
        if any(m in mime for m in ["image/jpeg", "image/png", "image/webp"]):
            img_req = urllib.request.Request(img_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(img_req, timeout=15) as img_resp:
                img_data = img_resp.read()
            im = Image.open(io.BytesIO(img_data)).convert("RGB")
            w, h = im.size
            if w < 200 or h < 150:
                continue
            
            target_ratio = 600.0 / 420.0
            curr_ratio = w / float(h)
            if curr_ratio > target_ratio:
                new_w = int(h * target_ratio)
                left = (w - new_w) // 2
                im = im.crop((left, 0, left + new_w, h))
            else:
                new_h = int(w / target_ratio)
                top = (h - new_h) // 2
                im = im.crop((0, top, w, top + new_h))
            
            im = im.resize((600, 420), Image.Resampling.LANCZOS)
            enhancer = ImageEnhance.Color(im)
            im = enhancer.enhance(1.1)
            enhancer = ImageEnhance.Contrast(im)
            im = enhancer.enhance(1.06)
            
            im.save(out_path, "JPEG", quality=88, optimize=True)
            return pdata.get("title")
    return None

def main():
    print(f"Total dishes to process: {len(DISH_SEARCH_MAP)}")
    completed = 0
    for filename, query in DISH_SEARCH_MAP.items():
        out_path = os.path.join(FOOD_DIR, filename)
        # Check if already downloaded and good size (> 20KB)
        if os.path.exists(out_path) and os.path.getsize(out_path) > 20000:
            completed += 1
            continue
        
        try:
            title = fetch_image_from_query(query, out_path)
            if title:
                print(f"[SUCCESS] {filename} <- {title}", flush=True)
                completed += 1
            else:
                print(f"[NOT FOUND] {filename} for query: {query}", flush=True)
        except Exception as e:
            print(f"[ERROR] {filename}: {e}", flush=True)
        
        time.sleep(1.2) # Polite rate limiting
    
    print(f"\nFinal count of downloaded high-res photos: {completed}/{len(DISH_SEARCH_MAP)}")

if __name__ == "__main__":
    main()
