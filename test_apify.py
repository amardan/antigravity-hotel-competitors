import os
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

ta_run_input = {
    "query": "Washington DC",
    "includeHotels": True,
    "includeRestaurants": False,
    "includeAttractions": False,
    "maxItemsPerQuery": 50,
    "language": "en",
    "currency": "USD"
}

run = client.actor("dbEyMBriog95Fv8CW").call(run_input=ta_run_input)
items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
print(f"Discovered {len(items)} items")

hotel_count = sum(1 for item in items if item.get("type") == "HOTEL")
print(f"Discovered {hotel_count} hotels")

if hotel_count > 0:
    print(items[0].get("name"))
