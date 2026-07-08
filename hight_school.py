import json

import requests
from bs4 import BeautifulSoup
import time

BASE_URL = "https://gaokao.chsi.com.cn/sch/search--searchType-1,xlcc-1,yxjbzList%5B0%5D-1,start-{}.dhtml"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

all_schools = []
i = 0

while True:
    url = BASE_URL.format(i)
    print(f"Fetching: i={i} -> {url}")

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        break

    soup = BeautifulSoup(resp.text, "html.parser")
    items = soup.select("div.sch-item span.name.js-yxk-yxmc")

    if not items:
        print(f"No more schools found at i={i}, exiting.")
        break

    names = [item.get_text(strip=True) for item in items]
    all_schools.extend(names)
    print(f"  Got {len(names)} schools: {names[0]} ... {names[-1]}")

    time.sleep(1)
    i += 20

# Write results
output_path = "schools_output.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(all_schools, f, ensure_ascii=False, indent=2)

print(f"\nDone. {len(all_schools)} schools saved to {output_path}")
