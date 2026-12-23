"""Mリーグ牌譜の取得・更新。新しい試合だけ追加する。 python update.py"""
import json, time, urllib.parse, urllib.request
from pathlib import Path
from collections import Counter
import re

BASE = "https://m-league.konoui.dev/data/v2"
OUT = Path(__file__).parent / "data" / "mleague"   # 他団体は data/<名前>/ に分ける

def norm(t): return (t-50)*10+5 if t>50 else t

def junchan(c, pair=False, seq=False):
    if not +c: return pair and seq
    t=min(+c); v=t%10
    if t>40: return False
    for tiles,isp,iss in (([t,t],True,False),([t,t,t],False,False),([t,t+1,t+2],False,True)):
        if isp and pair: continue
        if not (v==1 or v==9 or (iss and v==7)) or (iss and v not in (1,7)): continue
        if all(c[x]>=tiles.count(x) for x in tiles):
            d=c.copy(); d.subtract(tiles)
            if junchan(d,pair or isp,seq or iss): return True
    return False

def yaku(L):
    res=L[-1]
    if res[0]!="和了": return []
    h=[list(map(norm,L[4+p*3])) for p in range(4)]; m=[[] for _ in range(4)]
    tp=[0]*4; dp=[0]*4; p=L[0][0]%4; last=None; called=False; double=set(); kan=[False]*4; rin=[False]*4; drawn=None
    nums=lambda x:[norm(int(a)) for a in re.findall(r"\d\d",x)]
    while True:
        if tp[p]>=len(L[5+p*3]): break
        t=L[5+p*3][tp[p]]; tp[p]+=1
        rin[p]=kan[p]; kan[p]=False
        if isinstance(t,int): drawn=norm(t); h[p].append(drawn)
        else:
            i=re.search("[a-z]",t).start(); ts=nums(t); own=ts[:]; own.pop(i//2)
            for x in own: h[p].remove(x)
            m[p].append(ts); called=True; drawn=None
            if t[i]=="m": kan[p]=True; dp[p]+=1; continue
        if dp[p]>=len(L[6+p*3]): break
        d=L[6+p*3][dp[p]]; dp[p]+=1
        if isinstance(d,str) and ("a" in d or "k" in d):
            x=norm(int(d[re.search("[ak]",d).start()+1:][:2])); kan[p]=True; called=True
            if "a" in d:
                h[p]=[y for y in h[p] if y!=x]; m[p].append([x]*4)
            else:
                h[p].remove(x); next(g for g in m[p] if g[0]==x).append(x); last=(p,x,True)
            continue
        if isinstance(d,str):
            d=int(d[1:])
            if dp[p]==1 and not called: double.add(p)
        d=drawn if d==60 else norm(d); h[p].remove(d); last=(p,d,False)
        nx=(p+1)%4
        for o in (1,2,3):
            q=(p+o)%4
            c=L[5+q*3][tp[q]] if tp[q]<len(L[5+q*3]) else 0
            if isinstance(c,str):
                i=re.search("[a-z]",c).start()
                if c[i] in "pm" and norm(int(c[i+1:i+3]))==d and (p-q)%4==(1 if i==0 else 2 if i==2 else 3)%4: nx=q
        p=nx
    out=set()
    for info in res[2::2]:
        w,f,score=info[0],info[1],info[3]
        hand=h[w]+([last[1]] if w!=f else [])
        tiles=hand+[x for g in m[w] for x in g]
        suits={x//10 for x in tiles}
        ends=all(x>40 or x%10 in (1,9) for x in tiles)
        if "役満" in score: out.add("役満")
        if len(suits-{4})==1: out.add("ホンイツ" if 4 in suits else "清一色")
        if ends and 4 in suits and len(suits)>1: out.add("混老頭")
        if all(any(x<40 and x%10 in (1,9) for x in g) for g in m[w]):
            if junchan(Counter(hand),seq=any(len(set(g))>1 for g in m[w])): out.add("ジュンチャン")
        if w in double: out.add("ダブリー")
        if w==f and rin[w]: out.add("嶺上開花")
        if w!=f and last[2]: out.add("槍槓")
    return sorted(out)

def get(path):
    req = urllib.request.Request(f"{BASE}/{path}", headers={"User-Agent": "paifu-viewer"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

(OUT / "games").mkdir(parents=True, exist_ok=True)
index = []
for season in get("index.json")["seasons"]:
    for stage in get(f"seasons/{season}.json")["stages"]:
        for day in stage["days"]:
            for table in day["tables"]:
                for m in table["matches"]:
                    gid = m["gameId"]
                    f = OUT / "games" / f"{gid}.json"
                    if not f.exists() or not json.loads(f.read_text("utf-8"))["rounds"]:
                        f.write_text(json.dumps(get(f"games/{gid}.json"), ensure_ascii=False), "utf-8")
                        print("追加", gid); time.sleep(0.3)   # サーバーに負荷をかけない
                    g = json.loads(f.read_text("utf-8"))
                    rounds = []
                    for r in g["rounds"]:
                        log = json.loads(urllib.parse.unquote(r["payload"]))["log"][0]
                        try: y = yaku(log)
                        except Exception as e: y = []; print("役判定できず", gid, r["round"], e)
                        rounds.append([r["round"], y, "役満" in y])
                    if not rounds: continue   # 中身がまだ無い試合は載せない
                    index.append(dict(id=gid, season=season, stage=stage["stage"], date=g["date"],
                                      players=g["players"], rounds=rounds))
(OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False), "utf-8")
print(len(index), "半荘")
