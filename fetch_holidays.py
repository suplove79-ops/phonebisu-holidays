import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

API_KEY = os.environ["DATA_GO_KR_KEY"]
KST = timezone(timedelta(hours=9))
now = datetime.now(KST)
target_years = [now.year, now.year + 1, now.year + 2]

holidays = {}

for year in target_years:
    url = (
        f"https://apis.data.go.kr/B090041/openapi/service/SpcdeInfoService/getRestDeInfo"
        f"?serviceKey={API_KEY}&solYear={year}&numOfRows=100&_type=json"
    )
    try:
        with urllib.request.urlopen(url, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))
        items = data.get("response", {}).get("body", {}).get("items", "")
        if not items or isinstance(items, str):
            continue
        item_list = items.get("item", [])
        if isinstance(item_list, dict):
            item_list = [item_list]

        for item in item_list:
            if item.get("isHoliday") == "Y":
                locdate = str(item["locdate"])
                date_str = f"{locdate[:4]}-{locdate[4:6]}-{locdate[6:8]}"
                name = item.get("dateName", "공휴일")
                if date_str in holidays and name not in holidays[date_str]:
                    holidays[date_str] += f" / {name}"
                else:
                    holidays[date_str] = name
    except Exception as e:
        print(f"Error fetching {year}: {e}")

output = {
    "updatedAt": now.isoformat(),
    "holidays": dict(sorted(holidays.items())),
}

with open("holidays.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
