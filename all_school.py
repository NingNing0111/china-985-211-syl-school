"""
研究生院校信息爬取
"""
from bs4 import BeautifulSoup
import requests
from urllib.parse import urlparse, parse_qs
from bs4.element import NavigableString
import pandas as pd


main_url = "https://yz.chsi.com.cn/sch/search.do"

headers = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
}

def main():
    resp = requests.get(main_url, headers=headers, timeout=10)
    resp.raise_for_status()
    max_start = get_max_start(resp_text=resp.text)
    print(max_start)
    school = []
    for i in range(0, max_start + 1, 20):
        url = f"{main_url}?start={i}"
        school_resp = requests.get(url=url,headers=headers, timeout=10)
        print(school_resp)
        schoolData = get_all_school(school_resp.text)
        school.extend(schoolData)
    export_to_excel(school, file_name="研究生全部院校.xlsx")

"""
    获取href所有元素
"""
def get_max_start(resp_text):
    soup = BeautifulSoup(resp_text, "html.parser")

    ul = soup.select_one(".ch-page")
    if not ul:
        return 0

    max_start = 0

    for a in ul.select("li a[href]"):
        href = a["href"]

        # 过滤无效链接
        if href == "#" or href.startswith("javascript"):
            continue

        # 解析 query 参数
        parsed = urlparse(href)
        params = parse_qs(parsed.query)

        # 提取 start
        if "start" in params:
            try:
                start_value = int(params["start"][0])
                max_start = max(max_start, start_value)
            except (ValueError, TypeError):
                pass

    return max_start



def get_all_school(resp_text):
    soup = BeautifulSoup(resp_text, "html.parser")

    schools = []

    # 找到所有 class="sch-item"
    for item in soup.select(".sch-item"):
        # 1. 学校名称
        name_el = item.select_one(".js-yxk-yxmc")
        school_name = name_el.get_text(strip=True) if name_el else ""
        # 2. 学校标签
        tag_el = item.select_one(".sch-tag")
        tag_name = tag_el.get_text(strip=True) if tag_el else ""
        # 3. 地点（sch-department 下 i.iconfont）
        location = extract_location(item)
        # 4. 学校Logo
        img_src = ""
        img = item.find("img")
        if img and img.has_attr("src"):
            img_src = img["src"]
        schools.append({
            "schoolName": school_name,
            "location": location,
            "logo": img_src,
            "tag": tag_name
        })

    return schools

def extract_location(item):
    dept = item.select_one(".sch-department")
    if not dept:
        return ""

    for child in dept.children:
        if isinstance(child, NavigableString):
            text = child.strip()
            if text:
                return text   # 北京

    return ""

def export_to_excel(schools, file_name):
    df = pd.DataFrame(schools)

    # 字段映射（核心）
    df = df.rename(columns={
        "schoolName": "学校名称",
        "location": "所在地",
        "logo": "Logo",
        "tag": "标签"
    })

    # 只保留你关心的列（顺序也固定）
    df = df[["学校名称", "所在地", "Logo", "标签"]]

    df.to_excel(file_name, index=False, engine="openpyxl")
    print(f"导出成功：{file_name}")

if __name__ == "__main__":
    main()
