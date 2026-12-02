import urllib.request, io, os, sys, time
from PIL import Image, ImageEnhance

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "images", "food"))
os.makedirs(BASE_DIR, exist_ok=True)

USER_AGENT = "RecCanteenConnectAudit/1.0 (https://rajalakshmi.org; canteen-audit@rajalakshmi.edu.in)"

IMAGE_URLS = {
    "mint-mojito.jpg": "https://upload.wikimedia.org/wikipedia/commons/5/54/15-09-26-RalfR-WLC-0072.jpg",
    "cheese-corn-sandwich.jpg": "https://upload.wikimedia.org/wikipedia/commons/3/39/Corn_cheese_Sandwich.jpg",
    "grilled-veg-sandwich.jpg": "https://upload.wikimedia.org/wikipedia/commons/c/cc/Vegetable_Sandwich_2.jpg",
    "cold-coffee.jpg": "https://upload.wikimedia.org/wikipedia/commons/1/1e/Iced_Coffee_in_Glass_-_Sunshine_Coffee_-_Laramie_Cafe_%2853838344552%29.jpg",
    "choc-cold-coffee.jpg": "https://upload.wikimedia.org/wikipedia/commons/7/7e/Mocha_coffee.jpg",
    "paneer-tikka-sandwich.jpg": "https://upload.wikimedia.org/wikipedia/commons/3/34/Paneer_sandwich.jpg",
    "veg-burger.jpg": "https://upload.wikimedia.org/wikipedia/commons/a/a0/Veggie_burger.jpg",
    "nuggets.jpg": "https://upload.wikimedia.org/wikipedia/commons/a/a9/Nuggets.jpg",
    "nachos.jpg": "https://upload.wikimedia.org/wikipedia/commons/8/87/Nachos-cheese.jpg",
    "veg-biryani.jpg": "https://upload.wikimedia.org/wikipedia/commons/0/09/Vegetable_Biryani_IMG_001.jpg",
    "egg-rice.jpg": "https://upload.wikimedia.org/wikipedia/commons/c/c9/Egg_Fried_Rice.jpg",
    "veg-puff.jpg": "https://upload.wikimedia.org/wikipedia/commons/a/a2/Karipap_Daging.jpg",
    "egg-puff.jpg": "https://upload.wikimedia.org/wikipedia/commons/0/04/Puff_pastry.jpg",
    "cream-bun.jpg": "https://upload.wikimedia.org/wikipedia/commons/1/1e/Cream_bun.jpg",
    "dark-fantasy.jpg": "https://upload.wikimedia.org/wikipedia/commons/5/50/Chocolate_chip_cookies.jpg",
    "kurkure.jpg": "https://upload.wikimedia.org/wikipedia/commons/8/8c/Namkeen.jpg",
    "lays.jpg": "https://upload.wikimedia.org/wikipedia/commons/6/65/Potato_chips.jpg",
    "stuffed-garlic-bread.jpg": "https://upload.wikimedia.org/wikipedia/commons/1/13/Garlic_bread_with_cheese.jpg",
    "taco-mexicana.jpg": "https://upload.wikimedia.org/wikipedia/commons/d/d4/02_Vegetarian_Taco_-_California_Taqueria.jpg",
    "paneer-garlic-bread.jpg": "https://upload.wikimedia.org/wikipedia/commons/4/4b/Garlic_bread.jpg",
    "golden-corn-pizza.jpg": "https://upload.wikimedia.org/wikipedia/commons/2/2b/Sweet_corn_pizza.jpg",
    "sugarcane.jpg": "https://upload.wikimedia.org/wikipedia/commons/6/63/Sugarcanejuice.jpg",
    "sugarcane-ginger.jpg": "https://upload.wikimedia.org/wikipedia/commons/f/f9/Glass_of_sugarcane_juice.jpg",
    "classic-maggi.jpg": "https://upload.wikimedia.org/wikipedia/commons/0/02/Veg_Maggi_2.jpg",
    "cheese-maggi.jpg": "https://upload.wikimedia.org/wikipedia/commons/f/f1/Chilli_ramen_noodles.jpg",
    "egg-maggi.jpg": "https://upload.wikimedia.org/wikipedia/commons/7/7f/HomeCookedRamenNoodles.jpg",
    "thatte-idli.jpg": "https://upload.wikimedia.org/wikipedia/commons/1/11/Idli_Sambar.JPG",
    "coffee-icecream.jpg": "https://upload.wikimedia.org/wikipedia/commons/a/ac/Affogato_al_Caffe.jpg",
    "bread-omelette.jpg": "https://upload.wikimedia.org/wikipedia/commons/5/57/Egg_sandwich.jpg",
    "dairy-milk.jpg": "https://upload.wikimedia.org/wikipedia/commons/5/5e/Cadbury-Dairy-Milk-Caramel-Bar.jpg",
    "silk.jpg": "https://upload.wikimedia.org/wikipedia/commons/c/cc/Chocolate_bar.jpg"
}

def process_and_save(img_bytes, out_path, target_w=600, target_h=420):
    im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    w, h = im.size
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
    im = enhancer.enhance(1.08)
    enhancer = ImageEnhance.Contrast(im)
    im = enhancer.enhance(1.04)
    im.save(out_path, "JPEG", quality=92, optimize=True)

success_count = 0
for filename, url in IMAGE_URLS.items():
    out_path = os.path.join(BASE_DIR, filename)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
        process_and_save(data, out_path)
        print(f"[OK] {filename} ({len(data)} bytes) -> {out_path}")
        success_count += 1
        time.sleep(0.4)
    except Exception as e:
        print(f"[FAIL] {filename}: {e}")

print(f"\nCompleted {success_count}/{len(IMAGE_URLS)} image replacements!")
