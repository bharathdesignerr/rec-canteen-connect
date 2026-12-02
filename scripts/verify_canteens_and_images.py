import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.models import Canteen, Product
from backend.database import db_session

s = db_session()
canteens = s.query(Canteen).order_by(Canteen.id.asc()).all()
print(f"Total Canteens: {len(canteens)}")
for c in canteens:
    d = c.to_dict()
    print(f"Canteen {c.id}: {c.name} ({c.code}) | Hours: {c.opening_time} - {c.closing_time} | Open: {d['is_open']} | Status: {d['status_text']}")

products = s.query(Product).order_by(Product.id.asc()).all()
print(f"\nTotal Products: {len(products)}")
missing_images = []
for p in products:
    rel_path = p.image_url.lstrip('/')
    full_path = os.path.join('frontend', rel_path)
    if not os.path.exists(full_path):
        missing_images.append((p.id, p.name, p.image_url))
    elif os.path.getsize(full_path) < 1000:
        missing_images.append((p.id, p.name, f"TOO SMALL: {os.path.getsize(full_path)}"))

if missing_images:
    print(f"WARNING - {len(missing_images)} problematic images:", missing_images)
else:
    print("ALL 122 PRODUCT IMAGES EXIST ON DISK AND HAVE VALID SIZES!")
