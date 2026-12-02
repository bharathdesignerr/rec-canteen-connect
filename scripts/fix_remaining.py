import urllib.request, urllib.parse, json, io, os, time
from PIL import Image, ImageEnhance

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "images"))
FOOD_DIR = os.path.join(BASE_DIR, "food")
CANTEEN_DIR = os.path.join(BASE_DIR, "canteens")
USER_AGENT = "RecCanteenConnectAudit/1.0 (https://rajalakshmi.org; canteen-audit@rajalakshmi.edu.in)"

def fetch_and_save(query, out_path, target_w=600, target_h=420):
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrsearch={urllib.parse.quote(query)}&gsrlimit=5&prop=imageinfo&iiprop=url|mime"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=14) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERROR] {query}: {e}")
        return False

    pages = data.get("query", {}).get("pages", {})
    for pid, pdata in pages.items():
        info = pdata.get("imageinfo", [{}])[0]
        mime = info.get("mime", "")
        img_url = info.get("url", "")
        if not img_url or not any(m in mime for m in ["image/jpeg", "image/png"]):
            continue
        try:
            img_req = urllib.request.Request(img_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(img_req, timeout=15) as img_resp:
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
            t = pdata.get("title", "")[:50]
            print(f"[SUCCESS] {os.path.basename(out_path)} <- {t}")
            return True
        except Exception:
            continue
    print(f"[FAIL] {query}")
    return False

def main():
    canteen_fixes = {
        "black-bug.jpg": "burger french fries",
        "cafe-seva.jpg": "masala dosa sambar",
        "brew-bakes.jpg": "latte art coffee cup",
        "rsc-mart.jpg": "stationery pens notebooks",
        "yippee.jpg": "noodles bowl ramen",
    }
    for fn, q in canteen_fixes.items():
        p = os.path.join(CANTEEN_DIR, fn)
        fetch_and_save(q, p, 800, 480)
        time.sleep(1.1)

    product_fixes = {
        "abc-juice.jpg": "beetroot juice",
        "veg-roll.jpg": "burrito wrap food",
        "coffee-icecream.jpg": "iced coffee vanilla ice cream",
        "classic-maggi.jpg": "instant ramen noodles",
        "cheese-maggi.jpg": "macaroni cheese noodles",
        "lemon-soda.jpg": "fresh lemonade ice glass",
        "cream-bun.jpg": "cream bun sweet roll",
        "kitkat.jpg": "kitkat chocolate",
        "keventers.jpg": "cold coffee glass bottle",
    }
    for fn, q in product_fixes.items():
        p = os.path.join(FOOD_DIR, fn)
        fetch_and_save(q, p, 600, 420)
        time.sleep(1.1)

if __name__ == "__main__":
    main()
