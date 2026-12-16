"""원문(data/raw/*.jsonl)을 읽어 이슈 판별 기준 3가지로 판별하고 data/geo.sqlite 에 저장한다.
판별 기준: Visibility(우리 언급) · Citation Rate(공식 도메인 인용) · Sentiment(POS·NEG·MIX)
Visibility와 Citation Rate는 Nonbrand 프롬프트 데이터에 쓰고 Sentiment는 intent가 Sentiment인 프롬프트 데이터에만 쓴다.
표 3개: runs(답변 1건=1행) / lines(Sentiment 문장 1개=1행) / citations(출처 1개=1행)"""
import json, glob, sqlite3, re, os
from urllib.parse import urlparse
cfg = json.load(open("data/brands.json", encoding="utf-8"))
if os.path.exists("data/geo.sqlite"): os.remove("data/geo.sqlite")
db = sqlite3.connect("data/geo.sqlite")
db.execute("create table runs(run_id,prompt_id,topic,intent,engine,repeat,mentions,has_cite)")
db.execute("create table lines(run_id,brand,line_topic,tag)")
db.execute("create table citations(run_id,domain,dtype)")
def brand_of(s):
    for b, v in cfg["brands"].items():
        if any(a in s for a in v["aliases"]): return b
def topic_of(s):
    for t, kws in cfg["line_topics"].items():
        if any(k in s for k in kws): return t
def tag_of(s):
    p = any(w in s for w in cfg["positive_words"]); n = any(w in s for w in cfg["negative_words"])
    return "MIX" if p and n else "POS" if p else "NEG" if n else None
def domain(u):
    h = urlparse(u).netloc.lower(); return h[4:] if h.startswith("www.") else h
own_dom = {v["official_domain"]: b for b, v in cfg["brands"].items()}
n = 0
for fn in sorted(glob.glob("data/raw/*.jsonl")):
    for line in open(fn, encoding="utf-8"):
        r = json.loads(line)
        if r.get("error"): continue
        n += 1; text = r["answer_text"]; ment = {b: False for b in cfg["brands"]}
        is_sent = r.get("intent") == "Sentiment"
        for s in re.split(r"(?<=[.])\s+", text):
            b = brand_of(s)
            if not b: continue
            ment[b] = True
            t, g = topic_of(s), tag_of(s)
            if is_sent and t and g: db.execute("insert into lines values(?,?,?,?)", (r["run_id"], b, t, g))
        cites = [domain(c["url"]) for c in r["citations"]]
        db.execute("insert into runs values(?,?,?,?,?,?,?,?)", (r["run_id"], r["prompt_id"], r["topic"], r["intent"], r["engine"], r["repeat"], json.dumps(ment, ensure_ascii=False), int(bool(cites))))
        for d in set(cites):
            ty = "공식" if d in own_dom else cfg["domain_types"].get(d, "기타")
            db.execute("insert into citations values(?,?,?)", (r["run_id"], d, ty))
db.commit(); print(f"판별 완료: 답변 {n}건 → data/geo.sqlite")
