# realtimeearth-data

iPhone アプリ「リアルタイム地球」（仮）が使う、過去24時間の雲の画像置き場。

- 元の画像：NOAA/NESDIS Global Mosaic of Geostationary Satellite Imagery (GMGSI)、nowCOAST の WMS から取得
- 2時間おきに GitHub Actions が新しい時刻の画像を足し、26時間より古いものを消す（`gh-pages` ブランチ）
- `clouds/index.json`：ある時刻の一覧（世界標準時、`yyyyMMddHH`）
- `clouds/yyyyMMddHH.jpg`：2160×864、経度 -180〜180、緯度 -72〜72

## サイバー攻撃

- `attacks/latest.json`：過去24時間の攻撃の、発信元の国と標的の国の組と割合（`web` = Webサイトへの攻撃、`network` = 回線への攻撃）
- 元データ：[Cloudflare Radar](https://radar.cloudflare.com/)、[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)（非営利に限る）。項目をしぼって加工
- 取得には、Cloudflare の API トークン（Account → Radar → Read だけ）を、このリポジトリの Secrets に `RADAR_TOKEN` の名前で登録する。登録がなければ、この部分は何もしない
