"""Mリーグ牌譜の取得・更新。新しい試合だけ追加する。 python update.py"""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path

BASE = "https://m-league.konoui.dev/data/v2"
OUT = Path(__file__).parent / "data" / "mleague"   # 他団体は data/<名前>/ に分ける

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
                    if not f.exists():
                        f.write_text(json.dumps(get(f"games/{gid}.json"), ensure_ascii=False), "utf-8")
                        print("追加", gid); time.sleep(0.3)   # サーバーに負荷をかけない
                    g = json.loads(f.read_text("utf-8"))
                    rounds = []
                    for r in g["rounds"]:
                        log = json.loads(urllib.parse.unquote(r["payload"]))["log"][0]
                        text = json.dumps(log[-1], ensure_ascii=False)
                        rounds.append([r["round"], re.findall(r'"([^"\d]+?)\((?:\d+飜|役満)', text), "役満" in text])
                    index.append(dict(id=gid, season=season, stage=stage["stage"], date=g["date"],
                                      players=g["players"], rounds=rounds))
(OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False), "utf-8")
print(len(index), "半荘")
