import urllib.request
import json
from pathlib import Path

def fetch():
    out = Path("data/raw")
    out.mkdir(parents=True, exist_ok=True)
    cnt = 0
    url = "https://en.wikipedia.org/w/api.php?action=query&generator=random&grnnamespace=0&prop=extracts&explaintext=1&format=json&grnlimit=20"
    headers = {"User-Agent": "KOSSearchBot/1.0 (contact: admin@kos-search.local)"}
    
    while cnt < 300:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req) as r:
                dat = json.loads(r.read().decode())
            pgs = dat.get("query", {}).get("pages", {})
            for p in pgs.values():
                t, txt = p.get("title", ""), p.get("extract", "")
                if len(txt) > 200:
                    ct = t.replace(" ", "_").replace("/", "")
                    with open(out / f"{ct}.txt", "w") as f:
                        f.write(txt)
                    cnt += 1
                    print(f"Saved {cnt}/300: {t}")
                    if cnt >= 300: break
        except Exception as e:
            print(f"Err: {e}")

if __name__ == "__main__":
    fetch()
