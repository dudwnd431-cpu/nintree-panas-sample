import sqlite3, json, collections
c=sqlite3.connect('data/geo.sqlite')
runs=c.execute("select * from runs where intent!='Sentiment'").fetchall()  # Visibility·Citation Rate는 Nonbrand 데이터만
import json as _j
_cfg=_j.load(open('data/brands.json',encoding='utf-8'))
BR=list(_cfg['brands']); SH={b:v.get('short',b) for b,v in _cfg['brands'].items()}; SB=[SH[b] for b in BR]
ENG=sorted(set(r[4] for r in runs))
TOP=list(dict.fromkeys(r[2] for r in runs)); INT=[i for i in ['발견','필요·기준','후기','비교','추천','구매','지원'] if i in {r[3] for r in runs}]
STOP=['위치·접근','조식','객실 크기','가성비','청결','직원 서비스']
M={r[0]:json.loads(r[6]) for r in runs}
def vis(rs,b): return sum(M[r[0]][b] for r in rs)/len(rs) if rs else 0
cit=collections.defaultdict(list)
for rid,d,t in c.execute('select * from citations'): cit[rid].append((d,t))
OWN={v['official_domain']:b for b,v in _cfg['brands'].items()}
def onsite(rs,b):
    w=[r for r in rs if cit[r[0]]]
    return sum(any(d in OWN and OWN[d]==b for d,_ in cit[r[0]]) for r in w)/len(w) if w else 0
def pct(x): return f'{x*100:.0f}%'
def gapof(rs):
    o=vis(rs,BR[0]); comp=max(vis(rs,b) for b in BR[1:]); w=max(BR[1:],key=lambda b:vis(rs,b)); return (o-comp)*100,w
CSS='''*{box-sizing:border-box}body{margin:0;font-family:Pretendard,'Noto Sans CJK KR','Noto Sans KR',sans-serif;background:#f6f7f4;color:#111;font-size:14px}
header{background:#111;color:#fff;padding:14px 24px}header b{font-size:18px}header span{color:#9fb78d;margin-left:10px;font-size:12px}
nav{display:flex;gap:4px;padding:10px 24px 0;border-bottom:1px solid #c2d5b3;background:#fff}nav a{padding:8px 16px;border-radius:8px 8px 0 0;color:#555;font-weight:600}nav a.on{background:#678254;color:#fff}
main{padding:18px 24px}.filters{display:flex;gap:10px;margin-bottom:14px}.pill{background:#fff;border:1px solid #c2d5b3;border-radius:16px;padding:4px 12px;font-size:12px}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin-bottom:14px}.kpi{background:#fff;border:1px solid #c2d5b3;border-radius:8px;padding:12px;text-align:center}.kpi b{font-size:26px;display:block}.kpi i{font-style:normal;color:#666;font-size:12px}
.card{background:#fff;border:1px solid #c2d5b3;border-radius:8px;padding:14px;margin-bottom:14px}.card h3{margin:0 0 10px;font-size:14px}
table{border-collapse:collapse;width:100%}th{background:#111;color:#fff;padding:7px 8px;font-size:12px}td{padding:7px 8px;border-bottom:1px solid #e4efdc;text-align:center;font-size:13px}td.l{text-align:left;font-weight:700;background:#f3f9ef}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}small{display:block;font-size:10px;color:#444;font-weight:400}
.bar{height:16px;background:#c2d5b3;border-radius:3px}.bar.me{background:#678254}.row{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12px}.row span{width:110px}
.neg{color:#d6453d}.note{font-size:11px;color:#666;margin-top:6px}'''
def hexmix(t,tgt):
    return '#%02x%02x%02x'%tuple(int(255*(1-t)+x*t) for x in tgt)
def sc_col(s): return hexmix(min(abs(s),1)*.75,(0x67,0x82,0x54) if s>=0 else (0xf6,0x41,0x2a))
def tabs(on):
    names=[('overview','개요'),('gap','토픽 × 인텐트 맵'),('senti','감성 히트맵'),('cite','인용 도메인'),('items','개선 아이템')]
    return '<nav>'+''.join(f'<a class="{"on" if k==on else ""}" href="#{k}">{n}</a>' for k,n in names)+'</nav>'
def line_svg(series,cols,w=330,h=170,mn=0,mx=60,lab='%'):
    n=len(series[0])
    if n<2: return '<div class="note">수집을 2회 이상 반복하면 회차별 추이가 표시됩니다 (이번 수집: 1회)</div>'
    px=lambda i:30+i*(w-50)/(n-1); py=lambda v:h-25-(v-mn)/(mx-mn)*(h-45)
    s=f'<svg width="{w}" height="{h}">'
    for g in range(5):
        v=mn+(mx-mn)*g/4; s+=f'<line x1="30" x2="{w-15}" y1="{py(v)}" y2="{py(v)}" stroke="#e4efdc"/><text x="2" y="{py(v)+4}" font-size="10" fill="#666">{v:.0f}</text>'
    for i in range(n): s+=f'<text x="{px(i)-8}" y="{h-6}" font-size="10" fill="#666">{i+1}회</text>'
    for ser,col in zip(series,cols):
        s+='<polyline fill="none" stroke="%s" stroke-width="2.5" points="%s"/>'%(col,' '.join(f'{px(i):.0f},{py(v):.0f}' for i,v in enumerate(ser)))
        for i,v in enumerate(ser): s+=f'<circle cx="{px(i):.0f}" cy="{py(v):.0f}" r="3.5" fill="{col}"/><text x="{px(i)-8:.0f}" y="{py(v)-8:.0f}" font-size="10">{v:.0f}</text>'
    return s+'</svg>'
# ---- overview
allr=runs; o=vis(allr,BR[0])*100; g,w=gapof(allr)
topb=max(BR[1:],key=lambda b:vis(allr,b)); tp=vis(allr,topb)*100
hascite=sum(r[7] for r in allr)/len(allr)*100; on=onsite(allr,BR[0])*100
ov='<div class="filters"><span class="pill">기간: 반복 '+str(max(r[5] for r in runs))+'회</span><span class="pill">엔진: 전체</span><span class="pill">브랜드: 분리</span></div><div class="kpis">'
for v,l,red in [(f'{len(allr):,}','분석 응답',0),(f'{o:.0f}%','우리 언급률',0),(f'{tp:.0f}%',f'1위 경쟁 ({SH[topb]})',0),(f'{g:+.0f}%p','Visibility Gap',1),(f'{hascite:.0f}%','인용 있는 응답',0),(f'{on:.0f}%','공식 사이트 인용 점유율',0)]:
    ov+=f'<div class="kpi"><b class="{"neg" if red else ""}">{v}</b><i>{l}</i></div>'
ov+='</div><div class="card"><h3>엔진별 요약</h3><table><tr><th>엔진</th><th>응답</th><th>우리 언급률</th><th>1위 경쟁</th><th>Gap(%p)</th><th>인용 있는 응답</th><th>공식 사이트 인용 점유율</th></tr>'
for e in ENG+['전체']:
    rs=[r for r in allr if e=='전체' or r[4]==e]; gg,ww=gapof(rs)
    ov+=f'<tr><td class="l">{e}</td><td>{len(rs)}</td><td>{pct(vis(rs,BR[0]))}</td><td>{SH[ww]} {pct(vis(rs,ww))}</td><td class="neg">{gg:+.0f}</td><td>{pct(sum(r[7] for r in rs)/len(rs))}</td><td>{pct(onsite(rs,BR[0]))}</td></tr>'
ov+='</table></div><div class="grid3">'
rounds=[[r for r in allr if r[5]==k] for k in range(1,max(r[5] for r in runs)+1)]
ov+='<div class="card"><h3>우리 언급률 vs 1위 경쟁 (%)</h3>'+line_svg([[vis(x,BR[0])*100 for x in rounds],[vis(x,topb)*100 for x in rounds]],['#678254','#999'])+'</div>'
ov+='<div class="card"><h3>Visibility Gap (%p)</h3>'+line_svg([[gapof(x)[0] for x in rounds]],['#f6412a'],mn=-20,mx=0)+'</div>'
ov+='<div class="card"><h3>공식 사이트 인용 점유율 (%)</h3>'+line_svg([[onsite(x,BR[0])*100 for x in rounds]],['#678254'],mn=0,mx=30)+'</div></div>'
# ---- gap map
gm='<div class="filters"><span class="pill">지표: Visibility Gap(%p)</span><span class="pill">엔진: 전체</span><span class="pill">언급률 기준</span></div><div class="card"><table><tr><th>토픽</th>'+''.join(f'<th>{i}</th>' for i in INT)+'<th>전체</th></tr>'
for t in TOP:
    gm+=f'<tr><td class="l">{t}</td>'
    for i in INT+[None]:
        rs=[r for r in allr if r[2]==t and (i is None or r[3]==i)]
        if not rs: gm+='<td>—</td>'; continue
        gg,ww=gapof(rs)
        gm+=f'<td style="background:{hexmix(min(abs(gg)/25,1)*.75,(0x67,0x82,0x54) if gg>=0 else (0xf6,0x41,0x2a))}"><b>{gg:+.0f}</b><small>{"1위 "+SH[ww] if gg<0 else "우위"}</small></td>'
    gm+='</tr>'
gm+='</table><div class="note">Gap = 우리 언급률 − 1위 경쟁 언급률. 붉은 칸이 개선 후보입니다. — 는 질문이 없는 구조적 공백입니다.</div></div>'
# ---- sentiment
L=c.execute('select r.run_id,l.brand,l.line_topic,l.tag,r.engine from lines l join runs r using(run_id) where r.intent=\'Sentiment\'').fetchall()  # Sentiment는 Sentiment 프롬프트 데이터만
def sc(ls):
    p=sum(1 for x in ls if x[3]=='POS'); n=sum(1 for x in ls if x[3]=='NEG'); return ((p-n)/(p+n) if p+n else 0),p,n
sn='<div class="filters"><span class="pill">보기: 모델 통합 · 토픽 × 브랜드</span><span class="pill">지표: Sentiment Score (POS−NEG)/(POS+NEG)</span></div><div class="card"><table><tr><th>토픽</th>'+''.join(f'<th>{b}</th>' for b in SB)+'</tr>'
for t in STOP:
    sn+=f'<tr><td class="l">{t}</td>'
    for b in BR:
        s,p,n=sc([x for x in L if x[2]==t and x[1]==b]); sn+=f'<td style="background:{sc_col(s)}"><b>{s:+.2f}</b><small>POS {p} · NEG {n}</small></td>'
    sn+='</tr>'
sn+='</table></div><div class="grid3">'
for e in ENG:
    sn+=f'<div class="card"><h3>{e}</h3><table><tr><th></th>'+''.join(f'<th>{SH[b]}</th>' for b in BR)+'</tr>'
    for t in STOP:
        sn+=f'<tr><td class="l" style="font-size:11px">{t}</td>'
        for b in BR:
            s,_,_=sc([x for x in L if x[2]==t and x[1]==b and x[4]==e]); sn+=f'<td style="background:{sc_col(s)};font-size:11px">{s:+.2f}</td>'
        sn+='</tr>'
    sn+='</table></div>'
sn+='</div>'
# ---- citation
dc=collections.Counter(); dt={}
for rid,ls in cit.items():
    for d in set(x[0] for x in ls): dc[d]+=1; dt[d]=[x[1] for x in ls if x[0]==d][0]
tc=collections.Counter()
for rid,ls in cit.items():
    for t in set(x[1] for x in ls): tc[t]+=1
tot=sum(tc.values())
ci='<div class="filters"><span class="pill">엔진: 전체</span><span class="pill">도메인 타입: 전체</span><span class="pill">링크 유형: Direct · Indirect</span></div><div style="display:grid;grid-template-columns:1.1fr 1fr;gap:14px"><div class="card"><h3>인용 도메인 순위</h3><table><tr><th>#</th><th>도메인</th><th>타입</th><th>인용 응답 수</th></tr>'
for k,(d,n) in enumerate(dc.most_common(8),1):
    ci+=f'<tr><td>{k}</td><td class="l" style="background:{"#e4efdc" if d in OWN and OWN[d]=="나인트리 명동 2" else "#fff"}">{d}</td><td>{dt[d]}</td><td>{n}</td></tr>'
ci+='</table></div><div class="card"><h3>도메인 타입별 비중</h3>'
for t,n in tc.most_common():
    ci+=f'<div class="row"><span>{t}</span><div class="bar {"me" if t=="공식" else ""}" style="width:{n/tot*320:.0f}px"></div>{n/tot*100:.0f}%</div>'
ci+='<div class="note">초록 막대 = 공식 사이트(우리+경쟁 포함)</div></div></div>'

cells=[]
for t in TOP:
    for i in INT:
        rs=[r for r in runs if r[2]==t and r[3]==i]; g,w=gapof(rs)
        if g<0: cells.append((g,t,i,w,vis(rs,BR[0])*100,vis(rs,w)*100,onsite(rs,BR[0])*100,onsite(rs,w)*100))
cells.sort()
it='<div class="filters"><span class="pill">대상: Gap &lt; 0 인 칸 %d개</span></div><div class="card"><h3>개선 아이템 후보 (Gap이 큰 순)</h3><table><tr><th>ID</th><th>대상 (토픽 × 인텐트)</th><th>1위 경쟁</th><th>언급률 우리 vs 1위</th><th>Gap</th><th>공식 사이트 인용 우리 / 1위</th><th>근거(자동 생성)</th></tr>'%len(cells)
for k,(g,t,i,w,o,x,so,sx) in enumerate(cells[:8],1):
    why='경쟁 공식 사이트가 근거로 더 자주 인용됨' if sx>so else '외부 채널(후기·OTA) 설명 보강'
    it+=f'<tr><td>{k:02d}</td><td class="l">{t} × {i}</td><td>{SH[w]}</td><td>{o:.0f}% vs {x:.0f}%</td><td class="neg">{g:+.0f}</td><td>{so:.0f}% / {sx:.0f}%</td><td style="text-align:left">{why}</td></tr>'
it+='</table><div class="note">자동 목록은 후보입니다. 실제로 고칠 항목은 사람이 정합니다.</div></div>'

import os
os.makedirs('dashboard',exist_ok=True)
tabs_=[('overview','개요',ov),('gap','토픽 × 인텐트 맵',gm),('senti','감성 히트맵',sn),('cite','인용 도메인',ci),('items','개선 아이템',it)]
nav='<nav>'+''.join(f'<a data-t="{k}" onclick="show(\'{k}\')">{n}</a>' for k,n,_ in tabs_)+'</nav>'
secs=''.join(f'<main id="{k}" style="display:none">{b}</main>' for k,_,b in tabs_)
js="<script>function show(k){document.querySelectorAll('main').forEach(m=>m.style.display=m.id==k?'block':'none');document.querySelectorAll('nav a').forEach(a=>a.className=a.dataset.t==k?'on':'');}show('overview')</script>"
open('dashboard/index.html','w',encoding='utf-8').write(f'<html><head><meta charset="utf-8"><title>AI 답변 대시보드</title><style>{CSS}nav a{{cursor:pointer}}</style></head><body><header><b>나인트리 명동 2 · AI 답변 대시보드</b><span>연습용 가짜 엔진 데이터</span></header>{nav}{secs}{js}</body></html>')
print('대시보드 생성 완료: dashboard/index.html')
