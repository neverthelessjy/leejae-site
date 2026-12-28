# 원본 PDF와 문항 대조, 영작 어구 검산, 넘침 확인: python check.py week02
import re, sys, pathlib, fitz
from collections import Counter
from make import load
wk = sys.argv[1]; W, U = load(wk); H = pathlib.Path(__file__).parent
D = pathlib.Path.home() / "내 드라이브(neverthelessjy@gmail.com)/16.교재작업/Secret 문법과 서술형"
n = lambda s: re.sub(r"[^A-Za-z0-9가-힣]", "", re.sub(r"<[^>]+>|&\w+;", "", s).replace("ﬁ", "fi"))
ed = W["ed"] or "기본편"
d = fitz.open(D / f"Secret 문서 {ed}" / f'Secret 문법과 서술형 {W["ed"] + " " if W["ed"] else ""}{W["n"]}주차.pdf')
g = lambda d: re.sub(r"Rank[\d]+", "", n(re.sub(r"Rank [\d, ]+", "", "".join(p.get_text() for p in d))))
src = g(d); o = fitz.open(H / wk / "secret.pdf"); out = n("".join(p.get_text() for p in o))
print("==", W["n"], "주차", len(o), "쪽 |", o.metadata["title"].split("주차")[-1])
words = lambda s: Counter(re.findall(r"[a-z0-9’'-]+", re.sub(r"<[^>]+>|\(.*?\)", "", s).replace("__", "").replace("**", "").lower()))
for u in U:
    assert not u["points"] or all(u.get(k) for k in ("lead", "blanks", "warmans")), u["title"]; u.setdefault("blanks", [])
    nb = [int(x) for p in u["points"] + u["boxes"] for _, r in p["body"] + [("", p["t"])] for x in re.findall(r"\{>?(\d+)[|}]", r)]
    if sorted(nb) != list(range(1, len(u["blanks"]) + 1)): print("빈칸 번호", u["title"], nb, len(u["blanks"]))
    if u["tests"][0]["type"] == "rd":  # 지문형: 지문·지시문·조건·보기·요약문을 원본과 대조하고, <보기> 어구를 검산한다
        for i, it in enumerate(u["tests"][0]["items"], 1):
            for q in [it["s"], it["p"], it["sm"].split(" | ")[1] if it.get("sm") else ""] + it.get("g", "").split(" / ") + it.get("c", []) + it.get("w", []):
                if n(q) not in src: print("원본과 다름", u["no"], i, q[:140])
                if n(q) not in out: print("PDF에 없음", u["no"], i, q[:80])
            for k in ("a", "why", "k", "v", "tr"):
                if not it.get(k): print("빠짐", u["no"], i, k)
            if n(it["a"].split(" (B) ")[0]) not in out or n(it["tr"][-40:]) not in out: print("PDF에 없음", u["no"], i, "정답·해석")
            if it.get("w"):
                a, b = words(re.sub("^\\(([A-Za-z].*?)\\) ", r"\1 ", it["a"]).replace("(danger detector’s)", "")), words(" ".join(it["w"]))
                print(f"  검산 {u['no']}-{i} 추가 {' '.join((a - b).elements())} | 안 씀 {' '.join((b - a).elements())}")
        continue
    for tn, t in enumerate([dict(items=u["warm"], type="warm")] + u["tests"]):
        for i, it in enumerate(t["items"], 1):
            for q in [it["s"], it.get("w", "")] + re.split(r"___|\|", it.get("f", "")):
                if n(q) not in src: print("원본과 다름", u["no"], f"T{tn}-{i}", q[:140])
                if n(q) not in out: print("PDF에 없음", u["no"], f"T{tn}-{i}", q[:80])
            if tn and "a" not in it: print("정답 없음", u["no"], tn, i)
            if tn and it.get("w"):
                a, b = words(it["a"]), words(it["w"]); add, miss = a - b, b - a
                ul = sum((words(x) for x in re.findall("__(.+?)__", it["w"])), Counter())
                if add or miss: print(f"  검산 {u['no']} T{tn}-{i} 추가 {' '.join(add.elements())} | 안 씀 {' '.join(miss.elements())} | 변형가능 {' '.join(ul)}")
