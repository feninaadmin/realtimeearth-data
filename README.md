# realtimeearth-data

iPhone アプリ「リアルタイム地球」（仮）が使う、過去24時間の雲の画像置き場。

- 元の画像：NOAA/NESDIS Global Mosaic of Geostationary Satellite Imagery (GMGSI)、nowCOAST の WMS から取得
- 2時間おきに GitHub Actions が新しい時刻の画像を足し、26時間より古いものを消す（`gh-pages` ブランチ）
- `clouds/index.json`：ある時刻の一覧（世界標準時、`yyyyMMddHH`）
- `clouds/yyyyMMddHH.jpg`：2160×864、経度 -180〜180、緯度 -72〜72
