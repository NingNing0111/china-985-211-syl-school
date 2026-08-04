import json

with open("全部公办本科院校.json", "r", encoding="utf-8") as f:
    schools = json.load(f)

with open("level1.json", "r", encoding="utf-8") as f:
    level1_list = json.load(f)

# Build set of level1 names, normalized for matching
def normalize(name):
    return name.replace("（", "(").replace("）", ")")

level1_names = {item["name"] for item in level1_list}
level1_normalized = {normalize(name): name for name in level1_names}

for item in schools:
    name = item["名称"]
    item["是否一本"] = name in level1_names or normalize(name) in level1_normalized

with open("全部公办本科院校.json", "w", encoding="utf-8") as f:
    json.dump(schools, f, ensure_ascii=False, indent=2)

elite_count = sum(1 for r in schools if r["是否双一流"] or r["是否985"] or r["是否211"])
level1_count = sum(1 for r in schools if r["是否一本"])
print(f"Done. {len(schools)} schools total ({elite_count} elite, {level1_count} 一本)")
