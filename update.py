"""Mリーグ牌譜の取得・更新。新しい試合だけ追加する。 python update.py"""
import json, time, urllib.parse, urllib.request
from pathlib import Path
from collections import Counter
import re, subprocess

BASE = "https://m-league.konoui.dev/data/v2"
OUT = Path(__file__).parent / "data" / "mleague"   # 他団体は data/<名前>/ に分ける

def norm(t): return (t-50)*10+5 if t>50 else t

def wins(L):
    res=L[-1]
    if res[0]!="和了": return []
    h=[list(L[4+p*3]) for p in range(4)]; m=[[] for _ in range(4)]
    tp=[0]*4; dp=[0]*4; p=L[0][0]%4; last=None; called=False; double=set(); kan=[False]*4; rin=[False]*4; drawn=None; ip=[False]*4; ric=[False]*4; wall=70; op=[[] for _ in range(4)]
    nums=lambda x:[int(a) for a in re.findall(r"\d\d",x)]
    def rm(q,x): h[q].remove(x if x in h[q] else next(y for y in h[q] if norm(y)==norm(x)))
    while True:
        if tp[p]>=len(L[5+p*3]): break
        t=L[5+p*3][tp[p]]; tp[p]+=1
        rin[p]=kan[p]; kan[p]=False
        if isinstance(t,int): drawn=t; wall-=1; h[p].append(t)
        else:
            i=re.search("[a-z]",t).start(); ts=nums(t); own=ts[:]; own.pop(i//2)
            for x in own: rm(p,x)
            ip=[False]*4; op[p].append(True)
            m[p].append(ts); called=True; drawn=None
            if t[i]=="m": kan[p]=True; dp[p]+=1; continue
        if dp[p]>=len(L[6+p*3]): break
        d=L[6+p*3][dp[p]]; dp[p]+=1
        if isinstance(d,str) and ("a" in d or "k" in d):
            x=int(d[re.search("[ak]",d).start()+1:][:2]); kan[p]=True; called=True; ip=[False]*4
            if "a" in d:
                four=[y for y in h[p] if norm(y)==norm(x)]; h[p]=[y for y in h[p] if norm(y)!=norm(x)]; m[p].append(four); op[p].append(False)
            else:
                rm(p,x); next(g for g in m[p] if norm(g[0])==norm(x)).append(x); last=(p,x,True)
            continue
        if isinstance(d,str):
            d=int(d[1:]); ric[p]=ip[p]=True
            if dp[p]==1 and not called: double.add(p)
        if not (isinstance(L[6+p*3][dp[p]-1],str)): ip[p]=False
        d=drawn if d==60 else d; rm(p,d); last=(p,d,False)
        nx=(p+1)%4
        for o in (1,2,3):
            q=(p+o)%4
            c=L[5+q*3][tp[q]] if tp[q]<len(L[5+q*3]) else 0
            if isinstance(c,str):
                i=re.search("[a-z]",c).start()
                if c[i] in "pm" and norm(int(c[i+1:i+3]))==norm(d) and (p-q)%4==(3 if i==0 else 2 if i==2 else 1): nx=q
        p=nx
    out=[]
    for info in res[2::2]:
        w,f=info[0],info[1]; tsumo=w==f; win=drawn if tsumo else last[1]
        out.append(dict(h=h[w]+([] if tsumo else [win]), w=win, m=[[g,o] for g,o in zip(m[w],op[w])], tsumo=tsumo, riichi=ric[w], double=w in double,
            ippatsu=ip[w], rinshan=tsumo and rin[w], chankan=not tsumo and last[2], last=wall<=0, first=tsumo and dp[w]==0 and not called,
            seat=(w-L[0][0])%4, round=L[0][0]//4, dora=L[2], ura=L[3], score=info[3]))
    return out

def get(path):
    req = urllib.request.Request(f"{BASE}/{path}", headers={"User-Agent": "paifu-viewer"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

(OUT / "games").mkdir(parents=True, exist_ok=True)
index, ctx = [], {}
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
                    rounds, ws = [], []
                    for r in g["rounds"]:
                        log = json.loads(urllib.parse.unquote(r["payload"]))["log"][0]
                        try: y = wins(log)
                        except Exception as e: y = []; print("役判定できず", gid, r["round"], e)
                        rounds.append([r["round"], [], False]); ws.append(y)
                    if not rounds: continue   # 中身がまだ無い試合は載せない
                    ctx[gid] = ws; index.append(dict(id=gid, season=season, stage=stage["stage"], date=g["date"],
                                      players=g["players"], rounds=rounds))
(OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False), "utf-8")
subprocess.run(["node", "yaku.js"], input=json.dumps(ctx).encode(), check=True, cwd=Path(__file__).parent)
print(len(index), "半荘")
