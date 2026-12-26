import json
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen

path = Path("prices.json")
data = json.loads(path.read_text())
version = "2026-07-28"
meta = {
    "io.modelcontextprotocol/protocolVersion": version,
    "io.modelcontextprotocol/clientCapabilities": {}
}

def rpc(method, params=None, name=None):
    p = dict(params or {})
    p["_meta"] = meta
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": p}).encode()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": version,
        "Mcp-Method": method
    }
    if name:
        headers["Mcp-Name"] = name
    with urlopen(Request("https://mcp.openfacet.net/", data=payload, headers=headers), timeout=30) as response:
        raw = response.read().decode()
        if "text/event-stream" in response.headers.get("Content-Type", ""):
            messages = [json.loads(line[5:].strip()) for line in raw.splitlines() if line.startswith("data:")]
            result = next((m for m in messages if "result" in m or "error" in m), {})
        else:
            result = json.loads(raw)
    if "error" in result or "result" not in result:
        raise RuntimeError("Risposta OpenFacet non valida: " + str(result.get("error", "")))
    return result["result"]

rpc("initialize", {"protocolVersion": version, "capabilities": {}, "clientInfo": {"name": "monthly-prices", "version": "1.0"}})
result = rpc("tools/call", {"name": "get_diamond_price", "arguments": {
    "carat": 1, "color": "G", "clarity": "VS1", "shape": "round"
}}, "get_diamond_price")
quote = result.get("structuredContent", {})
price = float(quote["total_usd"])
if not 0 < price < 1000000:
    raise ValueError("Prezzo fuori intervallo")
data["natural_usd"] = round(price, 2)
data["natural_checked_at"] = datetime.now(timezone.utc).isoformat()
data["natural_source"] = "OpenFacet"
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
