import json

with open("高校985_211_双一流.json", "r", encoding="utf-8") as f:
    elite_list = json.load(f)

with open("全部公办本科院校.json", "r", encoding="utf-8") as f:
    all_names = json.load(f)

# Build lookup from elite list
elite_map = {item["名称"]: item for item in elite_list}

result = []
for name in all_names:
    if name in elite_map:
        result.append(elite_map[name])
    else:
        result.append({
            "名称": name,
            "省份": "",
            "是否双一流": False,
            "是否985": False,
            "是否211": False,
        })

with open("全部公办本科院校.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

elite_count = sum(1 for r in result if r["是否双一流"] or r["是否985"] or r["是否211"])
normal_count = len(result) - elite_count
print(f"Done. {len(result)} schools total ({elite_count} elite, {normal_count} normal)")
