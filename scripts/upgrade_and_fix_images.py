import urllib.request, urllib.parse, json, io, os, time
from PIL import Image, ImageEnhance

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "images"))
FOOD_DIR = os.path.join(BASE_DIR, "food")
CANTEEN_DIR = os.path.join(BASE_DIR, "canteens")
os.makedirs(FOOD_DIR, exist_ok=True)
os.makedirs(CANTEEN_DIR, exist_ok=True)

USER_AGENT = "RecCanteenConnectAudit/1.0 (https://rajalakshmi.org; canteen-audit@rajalakshmi.edu.in)"

def fetch_and_save(query, out_path, target_w=600, target_h=420):
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrsearch={urllib.parse.quote(query)}&gsrlimit=5&prop=imageinfo&iiprop=url|mime"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=14) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERROR] Query '{query}': {e}", flush=True)
        return False

    pages = data.get("query", {}).get("pages", {})
    for pid, pdata in pages.items():
        info = pdata.get("imageinfo", [{}])[0]
        mime = info.get("mime", "")
        img_url = info.get("url", "")
        if not img_url or not any(m in mime for m in ["image/jpeg", "image/png", "image/webp"]):
            continue
        try:
            img_req = urllib.request.Request(img_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(img_req, timeout=18) as img_resp:
                img_data = img_resp.read()
            im = Image.open(io.BytesIO(img_data)).convert("RGB")
            w, h = im.size
            if w < 240 or h < 160:
                continue
            target_ratio = target_w / float(target_h)
            curr_ratio = w / float(h)
            if curr_ratio > target_ratio:
                new_w = int(h * target_ratio)
                left = (w - new_w) // 2
                im = im.crop((left, 0, left + new_w, h))
            else:
                new_h = int(w / target_ratio)
                top = (h - new_h) // 2
                im = im.crop((0, top, w, top + new_h))
            im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
            enhancer = ImageEnhance.Color(im)
            im = enhancer.enhance(1.1)
            enhancer = ImageEnhance.Contrast(im)
            im = enhancer.enhance(1.05)
            im.save(out_path, "JPEG", quality=90, optimize=True)
            title = pdata.get("title", "")[:45]
            print(f"[SUCCESS] {os.path.basename(out_path)} <- {title}", flush=True)
            return True
        except Exception:
            continue
    print(f"[FAIL] No valid image found for query: {query}", flush=True)
    return False

PRODUCT_TARGETS = {
    "margherita.jpg": "pizza margherita",
    "abc-juice.jpg": "beetroot juice glass",
    "egg-puff.jpg": "curry puff",
    "cream-bun.jpg": "cream bun sweet",
    "green-apple.jpg": "apple cocktail drink glass",
    "veg-roll.jpg": "kathi roll wrap",
    "sambar-rice.jpg": "sambar rice",
    "coffee-icecream.jpg": "affogato coffee ice cream",
    "exam-pad.jpg": "writing clipboard",
    "kitkat.jpg": "kitkat chocolate bar",
    "keventers.jpg": "milkshake bottle glass",
    "frooti.jpg": "mango juice drink glass",
    "classic-maggi.jpg": "instant noodles bowl soup",
    "cheese-maggi.jpg": "cheesy ramen bowl noodles",
    "egg-maggi.jpg": "ramen egg noodles bowl",
    "stuffed-garlic-bread.jpg": "garlic bread cheese melted",
    "taco-mexicana.jpg": "crispy taco beef cheese",
    "lemon-soda.jpg": "lemonade glass ice mint",
    "grilled-cheese-sandwich.jpg": "grilled cheese sandwich",
    "yippee-bread-omelette.jpg": "omelette sandwich toast",
    "hut-sambar-rice.jpg": "sambar rice bowl",
    "hut-egg-rice.jpg": "egg fried rice",
    "hut-veg-noodles.jpg": "veg noodles stir fry",
    "hut-egg-puff.jpg": "puff pastry curry"
}

CANTEEN_TARGETS = {
    "black-bug.jpg": "burger fries milkshake table",
    "cafe-seva.jpg": "south indian breakfast idli dosa",
    "dominos.jpg": "fresh pizza baked cheese",
    "fresh-juice.jpg": "tropical fruit juices smoothies",
    "hotspot.jpg": "south indian filter coffee cup",
    "southern-spice.jpg": "south indian thali banana leaf",
    "chaat.jpg": "pani puri street food",
    "brew-bakes.jpg": "cappuccino latte art muffin",
    "hut-cafe.jpg": "ice cream sundae waffle cone",
    "rsc-mart.jpg": "stationery shop books store",
    "wok-on.jpg": "fried rice wok asian",
    "yippee.jpg": "spicy ramen noodle bowl"
}

def main():
    print("=== 1. AUDITING & REPLACING PRODUCT IMAGES ===")
    for fn, q in PRODUCT_TARGETS.items():
        p = os.path.join(FOOD_DIR, fn)
        fetch_and_save(q, p, 600, 420)
        time.sleep(1.1)

    print("\n=== 2. GENERATING HIGH-RES CANTEEN BANNER IMAGES ===")
    for fn, q in CANTEEN_TARGETS.items():
        p = os.path.join(CANTEEN_DIR, fn)
        fetch_and_save(q, p, 800, 480)
        time.sleep(1.1)

    print("\n[COMPLETED] All targeted product & canteen images processed.")

if __name__ == "__main__":
    main()
