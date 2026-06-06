import os
import time
from apify_client import ApifyClient

# Simple env loader
if os.path.exists(".env"):
    with open(".env") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")
client = ApifyClient(APIFY_API_TOKEN)

run_input = {
    "startUrls": [
        {"url": "https://www.booking.com/searchresults.html?ss=The+River+Inn&dest_id=20021296&dest_type=city"}
    ],
    "checkIn": "2026-07-07",
    "checkOut": "2026-07-09",
    "currency": "USD",
    "language": "en-us",
    "maxItems": 1
}

run = client.actor("oeiQgfg5fsmIJB7Cn").start(run_input=run_input)
run_id = run["id"]

while True:
    status = client.run(run_id).get()["status"]
    print(f"Status: {status}")
    if status in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
        break
    time.sleep(2)

if status == "SUCCEEDED":
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"Got {len(items)} items")
    if items:
        print(f"Price: {items[0].get('price')}")
