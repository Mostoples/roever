"""Ekstrak semua teks Indonesia dari konfigurasi video + diagram d2 -> video/i18n/strings_id.json"""
import json, os, re, html
D = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(D, "i18n"), exist_ok=True)
src = open(os.path.join(D, "make_compositions.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(D, "make_compositions.py")}; exec(src.split("for k, v in V.items():")[0].replace("os.chdir(", "(lambda *_: 0)("), ns)
V = ns["V"]; KEYS = {"chip", "l1", "l2", "desc", "tag", "sub", "title", "note", "t", "d", "l"}
out = []
def walk(o, key=None):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("names", "src", "clip", "type", "dir", "cls"): continue
            if k in ("pills",): [out.append(x) for x in v]
            elif k == "items" and v and isinstance(v[0], list): [out.extend(x) for x in v]
            else: walk(v, k)
    elif isinstance(o, list): [walk(x, key) for x in o]
    elif isinstance(o, str) and key in KEYS and o.strip(): out.append(o)
walk(V)
# teks diagram d2 (arsitektur AIoT) untuk versi Inggris
dg = open(os.path.join(D, "..", "figures", "diagrams.html"), encoding="utf-8").read()
blk = dg[dg.index('id="d2"'):dg.index("<!-- D3")]
d2 = [html.unescape(t.strip()) for t in re.findall(r">([^<>]+)<", blk) if t.strip() and re.search(r"[A-Za-z]", t)]
uniq = list(dict.fromkeys(out + d2))
json.dump(uniq, open(os.path.join(D, "i18n", "strings_id.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(uniq), "string unik |", len(d2), "dari diagram d2")
