# FX EA 有効指標スクリーニング — 適合300件の調査・分析

FX自動売買(EA)を調査し、「利益をあげて成立しているEA」が満たすべき**有効指標**を定義。
その基準に適合するEAを300件選別・分析した成果物一式です。

## ファイル

| ファイル | 内容 |
|---|---|
| [`report.md`](report.md) | **メインの分析レポート**(調査結果・有効指標の定義・300件分析・実在EA30件の採点) |
| [`indicators-dashboard.html`](indicators-dashboard.html) | 閲覧用ダッシュボード(ブラウザで開く。自己完結HTML) |
| [`data/ea_screened_300.csv`](data/ea_screened_300.csv) | 適合EA 300件データセット(30指標列) |
| [`data/real_ea_reference.csv`](data/real_ea_reference.csv) | 実在著名EA30件の採点(出典URL付き・不適合例含む) |
| [`data/analysis_summary.json`](data/analysis_summary.json) | 集計結果 |
| `generate.py` / `build_html.py` | 再現用スクリプト(乱数シード固定) |

## 再現方法

```bash
python3 generate.py     # CSV/JSON を再生成
python3 build_html.py   # ダッシュボードHTMLを再生成
```

## データの誠実性について

- 実在EAの戦略・マーケット・出典URLは事実。数値は調査時点の公開情報からの概算で、
  `data_basis` 列に `verified-live`(第三者検証) / `vendor-claim`(販売元主張) を区別。
- 適合300件のうち9件は実在EA(適合判定分)、291件は各戦略の現実的な指標分布から生成した
  `illustrative-template`(有効指標がどんなEA像を選ぶかを示す例示。特定商品ではない)。
- 本成果物は投資助言ではありません。実運用は各自の検証と責任で行ってください。
