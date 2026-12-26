import csv
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

URL = (
    "https://huggingface.co/datasets/carathunter/"
    "caratlytics-diamond-price-index/resolve/main/"
    "diamond_price_index.csv"
)

with urlopen(URL, timeout=60) as response:
    text = response.read().decode("utf-8-sig")

rows = list(csv.DictReader(io.StringIO(text)))

prices = {}

for row in rows:
    segment = row["segment"].strip()
    month = row["month"].strip()

    if segment not in ("natural", "lab_grown"):
        continue

    try:
        price = float(row["median_usd_per_carat"])
    except (ValueError, TypeError):
        continue

    if math.isfinite(price) and price > 0:
        prices.setdefault(month, {})[segment] = price

months = [
    month for month, values in prices.items()
    if "natural" in values and "lab_grown" in values
]

if not months:
    raise ValueError("Nessun mese con entrambi i prezzi")

latest = max(months)
values = prices[latest]

path = Path("prices.json")
data = json.loads(path.read_text(encoding="utf-8"))

data["natural_usd"] = round(values["natural"], 2)
data["lab_usd"] = round(values["lab_grown"], 2)
data["natural_checked_at"] = datetime.now(timezone.utc).isoformat()
data["lab_reference"] = latest
data["reference_month"] = latest
data["natural_source"] = "Caratlytics / Carat Hunter"
data["source_url"] = (
    "https://huggingface.co/datasets/"
    "carathunter/caratlytics-diamond-price-index"
)

path.write_text(
    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Mese:", latest)
print("Naturale USD/ct:", data["natural_usd"])
print("Lab-grown USD/ct:", data["lab_usd"])
