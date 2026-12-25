"""サイバー攻撃の「発信元の国 → 標的の国」の組を、Cloudflare Radar から取って、小さな JSON にまとめる。

キーは GitHub の Secrets（RADAR_TOKEN）から環境変数で受け取る。登録されていないときは何もしない。
データの条件：Cloudflare Radar、CC BY-NC 4.0（非営利に限る、出典を書く）
使い方: RADAR_TOKEN=... python3 fetch_attacks.py <出力フォルダ>
"""
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

BASE = "https://api.cloudflare.com/client/v4/radar/attacks/"


def pairs(kind, token):
    url = BASE + kind + "/top/attacks?dateRange=1d&limit=60&format=json"
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + token, "User-Agent": "realtimeearth-data (GitHub Actions)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=60) as r:
                rows = json.load(r)["result"]["top_0"]
            return [[x["originCountryAlpha2"], x["targetCountryAlpha2"], round(float(x["value"]), 3)] for x in rows]
        except urllib.error.HTTPError as e:
            # キーの中身が記録に残らないよう、番号だけを出す
            print(kind, "HTTP", e.code)
            if e.code in (400, 401, 403):
                return None
        except Exception as e:
            print(kind, "error:", type(e).__name__)
        time.sleep(5 * (attempt + 1))
    return None


def main(out):
    token = os.environ.get("RADAR_TOKEN", "").strip()
    if not token:
        print("RADAR_TOKEN がまだ登録されていないので、何もしない")
        return
    web, network = pairs("layer7", token), pairs("layer3", token)
    if not web and not network:
        print("取れなかったので、前回の分を残す")
        return
    out.mkdir(parents=True, exist_ok=True)
    data = {"source": "Cloudflare Radar https://radar.cloudflare.com/", "license": "CC BY-NC 4.0", "period": "1d",
            "updated": int(time.time()), "web": web or [], "network": network or []}
    (out / "latest.json").write_text(json.dumps(data, separators=(",", ":")))
    print("saved: web", len(web or []), "network", len(network or []))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
