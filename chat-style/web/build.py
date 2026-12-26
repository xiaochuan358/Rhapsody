"""从 skills/chat-style 生成网页版 index.html。用法：python web/build.py"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "chat-style"
read = lambda p: p.read_text(encoding="utf-8")

skill = read(SKILL / "SKILL.md")
files = {int(n): f for n, f in re.findall(r"^\| (\d+) \|.*\| (styles/\S+\.md) \|$", skill, re.M)}
alias = {int(n): a.strip() for n, a in re.findall(r"^\| (\d+) \| [^|]+ \|([^|]*)\| styles/", skill, re.M)}

styles = []
for group, line in re.findall(r"^> \*\*(.+?)\*\*：(\d.*)$", skill, re.M):
    items = []
    for n, name in re.findall(r"(\d+) ([^　\n]+)", line):
        text = read(SKILL / files[int(n)])
        intro = text.split("\n\n")[1].strip()
        items.append({"n": int(n), "name": name, "alias": alias[int(n)], "intro": intro, "text": text})
    styles.append({"group": group, "items": items})
assert sum(len(g["items"]) for g in styles) == len(files), "菜单和风格表对不上"

guanxi = read(SKILL / "modes" / "guanxi.md")
relations = []
for part in guanxi.split("### ")[1:]:
    rows = re.findall(r"^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$", part, re.M)
    relations.append({"group": part.split("\n")[0],
                      "items": [{"name": a, "how": b, "eg": c} for a, b, c in rows if a != "关系"]})

section = lambda title: skill.split(f"## {title}\n")[1].split("\n## ")[0].strip()
data = {
    "styles": styles,
    "relations": relations,
    "craft": section("怎么把口吻做像"),
    "limits": section("口吻不能改变的东西"),
    "guanxi": guanxi[guanxi.index("## 几种关系一起选"):],
    "lianren": read(SKILL / "modes" / "lianren.md"),
    "hunda": read(SKILL / "modes" / "hunda.md"),
}
blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
page = read(ROOT / "web" / "template.html")
assert page.count("/*DATA*/null") == 1
(ROOT / "index.html").write_text(page.replace("/*DATA*/null", blob), encoding="utf-8", newline="\n")
print(f"已生成 index.html：{len(files)} 种风格，{sum(len(r['items']) for r in relations)} 种关系")
