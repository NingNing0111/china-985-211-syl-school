"""
爬取985、211、双一流院校
目前应该统一为双一流
"""

from bs4 import BeautifulSoup
import requests
import pandas as pd
import json

url_985 = "https://www.dxsbb.com/news/1591.html"
url_211 = "https://www.dxsbb.com/news/2799.html"
url_syl = "https://www.dxsbb.com/news/47700.html"

request_headers = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
}




def main():
    school_985 = extra_data(url_985)
    school_211 = extra_data(url_211)
    school_syl = extra_data(url_syl)
    merged = merge_schools(school_985, school_211, school_syl)
    export_to_excel(merged)
    export_to_json(merged)

def extra_data(url):
    resp = requests.get(url, headers=request_headers)
    resp.encoding = resp.apparent_encoding
    soup = BeautifulSoup(resp.text, "lxml")

    table = find_table(soup)
    if not table:
        print("未找到 table:", url)
        return []

    tbody = table.find("tbody")
    trs = tbody.find_all("tr")
    if not trs:
        return []

    # 表头在第一行
    headers = [td.get_text(strip=True).replace(" ", "") for td in trs[0].find_all("td")]
    print(url, headers)
    header_index = {h: i for i, h in enumerate(headers)}

    result = []
    for tr in trs[1:]:
        cells = [td.get_text(strip=True).replace(" ", "") for td in tr.find_all("td")]
        if len(cells) < len(headers):
            continue

        result.append({
            "名称": cells[header_index.get("名称")],
            "省份": cells[header_index.get("省份")],
        })

    return result
def find_table(soup):
    boxes = soup.select(".tablebox")

    # 优先第二个
    if len(boxes) > 1:
        table = boxes[1].find("table")
        if table:
            return table

    # 回退到第一个
    if len(boxes) > 0:
        table = boxes[0].find("table")
        if table:
            return table

    return None



def merge_schools(school_985, school_211, school_syl):
    school_map = {}

    def upsert(school, is_985=False, is_211=False, is_syl=False):
        key = (school["名称"], school["省份"])

        if key not in school_map:
            school_map[key] = {
                "名称": school["名称"],
                "省份": school["省份"],
                "是否双一流": False,
                "是否985": False,
                "是否211": False,
            }

        if is_985:
            school_map[key]["是否985"] = True
        if is_211:
            school_map[key]["是否211"] = True
        if is_syl:
            school_map[key]["是否双一流"] = True

    # 985
    for s in school_985:
        upsert(s, is_985=True)

    # 211
    for s in school_211:
        upsert(s, is_211=True)

    # 双一流
    for s in school_syl:
        upsert(s, is_syl=True)

    return list(school_map.values())

def export_to_excel(data, filename="高校985_211_双一流.xlsx"):
    df = pd.DataFrame(data)

    # 调整列顺序（可选）
    columns = ["名称", "省份", "是否双一流", "是否985", "是否211"]
    df = df[columns]

    df.to_excel(filename, index=False)
    print(f"✅ 已导出 Excel：{filename}")

def export_to_json(data, filename="高校985_211_双一流.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ 已导出 JSON：{filename}")

if __name__ == "__main__":
    main()