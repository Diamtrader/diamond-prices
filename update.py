import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

path = Path("prices.json")
data = json.loads(path.read_text(encoding="utf-8"))

url = "https://data.openfacet.net/matrix.json"
request = Request(url, headers={"Accept": "application/json"})

with urlopen(request, timeout=30) as response:
    matrix = json.load(response)

colors = matrix["r"]
clarities = matrix["c"]

def is_one_carat(key):
    try:
        return float(key) == 1.0
    except (ValueError, TypeError):
        return False

band = next(
    (key for key in matrix["l"] if is_one_carat(key)),
    None
)

if band is None:
    raise ValueError("Fascia da 1 carato non disponibile")

row = colors.index("G")
col = clarities.index("VS1")
values = matrix["l"][band]

if len(values) != len(colors) * len(clarities):
    raise ValueError("Formato matrice inatteso")

price = math.exp(float(values[row * len(clarities) + col]))

if not math.isfinite(price) or not 0 < price < 1000000:
    raise ValueError("Prezzo fuori intervallo")

data["natural_usd"] = round(price, 2)
data["natural_checked_at"] = datetime.now(timezone.utc).isoformat()
data["natural_source"] = "OpenFacet matrix, 1 ct G VS1"
data["natural_source_timestamp"] = matrix.get("ts")

path.write_text(
    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Prezzo naturale aggiornato:", data["natural_usd"], "USD")
