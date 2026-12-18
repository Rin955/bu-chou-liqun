# -*- coding: utf-8 -*-
import re, sys

path = "report/模板.doc"
raw = open(path, "rb").read()
print("size:", len(raw), "magic:", raw[:8].hex())

# 抽取 UTF-16LE 文本片段（Word 97 .doc 正文一般按 UTF-16LE 存）
text = raw.decode("utf-16-le", errors="ignore")
# 只保留中英文、数字、常见标点
chunks = re.findall(r"[\u4e00-\u9fffA-Za-z0-9（）()《》、，。：；！？,.:; \-\r\n%／/]{4,}", text)
seen = set()
out = []
for c in chunks:
    c = c.strip()
    if len(c) >= 4 and c not in seen:
        seen.add(c)
        out.append(c)

with open("report/template_text.txt", "w", encoding="utf-8") as f:
    for c in out:
        f.write(c.replace("\r", "\n") + "\n")
print("chunks:", len(out))
