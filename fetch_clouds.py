"""過去24時間の雲の画像を取り置く（NOAA nowCOAST、GMGSI の赤外線、1時間ごと）。

配信元には直近6時間ほどしか残らないので、2時間おきに動かし、まだ持っていない時刻の画像を足す。
使い方: python3 fetch_clouds.py <出力フォルダ>（前回の画像が入っていれば使い回す）
"""
import datetime as dt
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://nowcoast.noaa.gov/geoserver/satellite/"
LAYER = "global_longwave_imagery_mosaic"
KEEP_HOURS = 26
UTC = dt.timezone.utc


def get(url):
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "realtimeearth-data (GitHub Actions)"})
            with urllib.request.urlopen(request, timeout=90) as r:
                return r.read()
        except Exception as e:
            print("  retry:", e)
            time.sleep(10 * (attempt + 1))
    return None


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    text = (get(BASE + LAYER + "/ows?service=WMS&version=1.3.0&request=GetCapabilities") or b"").decode("utf-8", "replace")
    found = re.search(r'<Dimension name="time"[^>]*>([^<]*)</Dimension>', text)
    times = [t.strip() for t in found.group(1).split(",") if t.strip()] if found else []
    print("available:", times)
    for t in times:
        when = dt.datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(UTC)
        file = out / when.strftime("%Y%m%d%H.jpg")
        if when.minute or file.exists():
            continue
        # アプリの CloudStore.swift と同じ範囲・大きさ
        query = urllib.parse.urlencode({
            "SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": LAYER, "STYLES": "", "SRS": "EPSG:4326",
            "TIME": t, "BBOX": "-180,-72.0,180,72.0", "WIDTH": 2160, "HEIGHT": 864, "FORMAT": "image/jpeg", "BGCOLOR": "0x000000"})
        data = get(BASE + "wms?" + query)
        # エラーの文章や、真っ黒（データなし）の画像は入れない
        if data and data[:2] == b"\xff\xd8" and len(data) > 40_000:
            file.write_bytes(data)
            print("saved", file.name, len(data))
        else:
            print("skipped", file.name, len(data or b""))
    limit = (dt.datetime.now(UTC) - dt.timedelta(hours=KEEP_HOURS)).strftime("%Y%m%d%H")
    names = []
    for file in sorted(out.glob("*.jpg")):
        if file.stem < limit:
            file.unlink()
        else:
            names.append(file.stem)
    (out / "index.json").write_text(json.dumps(names))
    print("kept:", len(names))
    # 1枚もないときは失敗にして、前回の公開分を残す
    return 0 if names else 1


if __name__ == "__main__":
    sys.exit(main(pathlib.Path(sys.argv[1])))
