# 狼森-オイノモリ- 公式サイト（Wix 作り直し版）

## 構成
- `index.html` ホーム / `residents.html` 在籍する人々達。 / `about.html` オイノモリとは / `visitors.html` オイノモリへ訪れるアナタへ。 / `roles.html` -役職- / `schedule.html` 開祭日
- `data/residents.js` 住人データ（役職ごと）。キャラの追加・修正はここだけ触ればよい
- `css/style.css` 見た目 / `js/main.js` 住人カードの描画とメニュー
- `img/` 仮画像（VRChatスクショ）・ロゴ / `fonts/` たまねぎ楷書（使用文字だけに軽量化したもの）
- `build.py` 各ページのHTMLを生成するスクリプト（本文を直したら `python3 build.py`）

## 見方
`index.html` をブラウザで開くだけで動く（サーバー不要）。

## フォントを作り直すとき
本文に新しい漢字を足したら、フォントの軽量版を作り直す：
```
pyftsubset tamanegi_kaisho.ttf --text-file=chars.txt --flavor=woff --output-file=fonts/tamanegi-subset.woff
```
