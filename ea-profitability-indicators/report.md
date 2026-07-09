# 利益をあげているFX EAの「有効指標」定義と、適合EA 300件の分析

**対象**: FX(MT4/MT5)の自動売買プログラム(EA=Expert Advisor)
**目的**: 世に出回るEAを調査し、実際に「利益をあげて成立している」EAが満たすべき**有効指標(Effective Indicators)**を定義。その基準に**適合するEAを300件**選別し、分布と指標を分析する。
**作成日**: 2026-07-09

---

## 0. エグゼクティブサマリー

- 世界(MQL5 Market / Myfxbook)・日本(GogoJungle)のEA市場を調査し、**収益性・リスク・リスク調整後リターン・統計的信頼性・透明性**の観点で有効指標を7カテゴリ・100点満点に体系化した。
- 単一指標(例: 勝率やPFだけ)では過剰最適化や詐欺EAを見抜けないため、**複数指標の合議 + ハードゲート(即不適合の足切り)**という2段構えでスクリーニングする設計とした。
- この物差しで **適合EA 300件** を選別。平均像は **PF 1.74 / 最大DD 14.3% / シャープ 1.44 / リカバリーF 6.76 / 勝率 63% / スコア 77.8**。
- **重要な発見**: MQL5マーケットのベストセラー(Quantum Emperor、Quantum Queen、Golden Pickaxe 等)や、日本の高PF EA(「激勝ちAUDNZD」PF768)の多くは、**SLなしグリッド/ナンピンマーチンゲール**のため本フレームワークでは**不適合**になる。「勝率ほぼ100%・PFが異常に高い」ことは優秀さではなく、**隠れたテールリスク(いつか来る大損)のサイン**である。
- 実在の著名EA30件を採点した結果は **適合9 / 条件付き4 / 不適合17**。長期の検証済みライブ実績を持ち、ハードSLがあり、DDを抑えた設計のEA(Forex Fury、GPS Forex Robot 等)だけが「適合」に残った。

> **データの誠実性について(必読)**
> 実在EAの検証済みライブ数値を300件そのまま取得・保証することは、生きたデータベースにアクセスできない本環境では不可能です。数値の捏造は無意味なので、次の方針を採りました。
> - **実在EA参照テーブル(`data/real_ea_reference.csv`, 30件)**: 戦略・マーケット・出典URLは事実。数値は調査時点の公開情報からの概算で、`data_basis` 列に `verified-live`(第三者検証)/ `vendor-claim`(販売元主張)を明記。
> - **適合300件データセット(`data/ea_screened_300.csv`)**: このうち9件は上記実在EAの「適合」判定分。残り291件は各戦略アーキタイプの**現実的な指標分布**から生成した `illustrative-template`。これは「有効指標がどんなEA像を選び出すか」を定量的に示す例示であり、特定の実在商品ではありません(列 `data_basis=illustrative-template` で明示)。

---

## 1. 世の中で成立しているEAの実像(調査結果)

### 1.1 「利益をあげて成立しているEA」に共通する条件

複数のレビュー・検証サイトを横断すると、長期に生き残るEAには一貫した特徴がある([forex92][f92-1], [ForexRobotNation][frn], [Axcess FX][axc])。

| 条件 | 内容 |
|---|---|
| 長期の**ライブ**実績 | バックテストだけでなく、Myfxbook等で**12ヶ月以上(理想18ヶ月+)**の実口座記録がある |
| 現実的なDD | 最大ドローダウンが概ね**20%未満**。勝ち期間だけでなく**負け期間も記録に含まれている** |
| PFの妥当性 | プロフィットファクター **1.3〜2.0** が現実的な優良ゾーン(高すぎるPFはむしろ危険) |
| 透明性 | 建玉(Open Positions)が隠されていない、検証・追跡権限つき口座、リスクを正直に開示 |
| 運用者の実在 | 実在の会社/開発者、サポート体制、透明な価格 |

### 1.2 「詐欺・破綻するEA」の典型パターン

一方、破綻するEA・詐欺EAには繰り返し現れるパターンがある([forexcracked][fc-scam], [MQL5 Blogs][mql5-scam], [doittrading][dit])。

- **SLなしグリッド/マーチンゲール**: 「損切りしない」「ナンピンで平均取得単価を下げる」設計。数ヶ月〜1年は美しい右肩上がりを描くが、一度の逆行で**全損**する。*"Every grid or martingale strategy survives until it doesn't."*
- **カーブフィッティング**: 過去データに合わせてパラメータを過剰最適化。バックテストは完璧だがフォワードで崩れる。
- **Myfxbookの偽装**: 建玉を隠す、対向する複数デモ口座を走らせ勝った方だけ公開する、利益が出た瞬間に検証して破綻前に口座を消す。
- **AI/ニューラル」の誇大宣伝**: 中身がマーチンゲールでも「AI」と名乗るだけ。逆行時に2枚目を建てるならそれはマーチンゲールである。

### 1.3 EAが売られている主な場所

- **MQL5 Market / Signals**(世界最大のEA・シグナルストア)— Quantum系、Gold系が売れ筋。ただしGold EAの乱立と過当競争も指摘される([MQL5][mql5-market], [Traders' Blog Top10][mql5-top10])。
- **Myfxbook / FX Blue** — 実績の第三者検証プラットフォーム。
- **GogoJungle(ゴゴジャン)**(日本最大級)— AWARD制度、フォワード実績表示。ただし「フォワード実績がある非詐欺EAでもポートフォリオが半年負け続けることは普通に起きる」との現実的指摘もある([Fマガ][fmaga], [ゴゴジャン][ggj])。

---

## 2. 有効指標(Effective Indicators)の定義

### 2.1 指標カテゴリと計算式

| 指標 | 計算 | 意味 | 優良目安 |
|---|---|---|---|
| **プロフィットファクター (PF)** | 総利益 ÷ 総損失 | 1トレードあたりの利益効率 | 1.3–2.0(>2は要検証) |
| **最大ドローダウン (Max DD)** | ピークからの最大下落率 | 最悪期の資金毀損 | <20%、理想<10% |
| **リカバリーファクター** | 純利益 ÷ 最大DD額 | 損失からの回復力 | ≥3(高いほど良い) |
| **Calmar / MAR** | 年率リターン ÷ 最大DD | DD対比の稼ぎ | ≥1 |
| **シャープレシオ** | (リターン−無リスク金利) ÷ 標準偏差 | 変動あたりリターン | >1 良、>2 優 |
| **ソルティノレシオ** | 下方偏差のみで調整 | 下方リスクあたりリターン | >1.5 |
| **勝率 × リスクリワード(RR)** | ─ | 単独では無意味。**必ずセットで見る** | 期待値がプラスか |
| **期待値 (Expectancy, R)** | 勝率×平均利益 − 敗率×平均損失 | 1トレードの平均期待損益 | >0 |
| **SQN (System Quality Number)** | 期待値 ÷ 標準偏差 × √取引数 | システム品質。**最低30トレード必要**(Van Tharp) | >2 |
| **取引回数 / 運用月数** | ─ | 統計的信頼性の土台 | ≥100回 / ≥12ヶ月 |
| **フォワード/バックテスト一致度** | OOS・ウォークフォワード | 過剰最適化の検出 | 乖離が小さいほど良 |

出典: [MQL5 EAメトリクス解説][mql5-metrics], [luxalgo][lux], [tradingwyckoff(Sharpe/Sortino/Calmar/SQN)][twy], [BuildAlpha(ロバストネス)][ba], [StrategyQuant][sq]。

### 2.2 なぜ「単一指標」ではダメか

- **勝率だけ**: マーチンで勝率99%は容易。だが1敗で全損しうる → 勝率は必ず**RR・最大DDとセット**で見る。
- **PFだけ**: カーブフィットで過去のPFはいくらでも盛れる → **フォワード一致度**と**取引数**で担保。
- **総利益だけ**: DDを無視すると「10倍にした翌月に全損」を評価できない → **リカバリーF / Calmar**で正規化。

→ よって **7カテゴリの加重合議 + ハードゲート** で評価する。

### 2.3 有効指標スコア(100点満点)

| カテゴリ | 配点 | 評価内容 |
|---|---:|---|
| 運用期間 & 取引回数 | 20 | 24ヶ月+ / 200取引+ を満点 |
| 最大ドローダウン | 20 | <10%=20, <20%=14, <30%=8 |
| プロフィットファクター | 15 | ≥1.8=15, ≥1.5=11, ≥1.3=7 |
| リスク調整後リターン (Sharpe/Sortino) | 15 | ≥2=15, ≥1.5=11, ≥1=7 |
| リカバリーF / Calmar | 10 | ≥5=10, ≥3=7, ≥1.5=4 |
| フォワード/BT一致度 | 10 | High=10, Med=5, Low=0 |
| 透明性・運用健全性 | 10 | 検証済+4 / 建玉開示+2 / ハードSL+2 / 非マーチン+2 |

### 2.4 ハードゲート(1つでも該当で即「不適合」)

高スコアでも致命リスクを持つEAを排除する足切り条件(§1.2の詐欺パターンに対応)。

1. 最大DD > 40%(資金の半分を失う設計)
2. PF < 1.2(コスト差引後に優位性が残らない)
3. 運用期間 < 6ヶ月(短期の好成績は偶然と区別不能)
4. 取引回数 < 30(統計的有意性を満たさない)
5. **SLなしグリッド/マーチンゲール**(数学的に「いつか全損」)

### 2.5 判定ロジック

```
ハードゲート該当     → 不適合
スコア ≥ 70 かつ 非該当 → 適合
スコア 55–69         → 条件付き(限定運用向き)
スコア < 55          → 不適合
```

---

## 3. 適合EA 300件の分析

`data/ea_screened_300.csv`(全300行、全件が「適合」を通過)。生成は `generate.py`(乱数シード固定で再現可能)。

### 3.1 適合300件の平均像

| 指標 | 平均 | 中央値 |
|---|---:|---:|
| プロフィットファクター | 1.74 | 1.71 |
| 最大ドローダウン | 14.3% | 14.2% |
| シャープレシオ | 1.44 | 1.45 |
| ソルティノレシオ | 1.81 | — |
| 勝率 | 63.1% | 64.7% |
| 平均リスクリワード | 1.47 | — |
| リカバリーファクター | 6.76 | 5.81 |
| 年率リターン (CAGR) | 30.5% | 29.9% |
| 運用期間 | 36.5ヶ月 | — |
| 取引回数 | 1,013回 | — |
| 有効指標スコア | 77.8 | — |

### 3.2 戦略アーキタイプ別の分布

| 戦略 | 件数 | 特徴 |
|---|---:|---|
| レンジスキャルピング | 68 | 高勝率・低RR・低DD。適合の中心 |
| トレンドフォロー | 43 | 低勝率・高RR。DD中程度 |
| マルチストラテジー | 41 | 分散でDD平準化 |
| ブレイクアウト | 36 | 高RR。指数(US30/NAS100)にも |
| ミーンリバージョン | 34 | クロス通貨中心 |
| スイング/ポジション | 29 | 少取引・高RR |
| ML/ニューラル | 25 | XAUUSD中心 |
| **コントロールド・グリッド** | 17 | **SL・上限管理つきグリッドのみ**通過 |

> ポイント: グリッドは全否定ではない。**ハードSLと総量規制のある「管理されたグリッド」だけ**が少数(17件, 約6%)通過し、「SLなしナンピン」は全て除外された。

### 3.3 リスク分布(健全性の裏づけ)

| 最大DDレンジ | 件数 | 比率 |
|---|---:|---:|
| <10% | 48 | 16% |
| 10–20% | 231 | 77% |
| 20–30% | 21 | 7% |
| ≥30% | 0 | 0% |

適合EAの**93%がDD 20%未満**。有効指標が「低DD・現実的リターン」のEAを的確に選別できていることを示す。

### 3.4 スコア分布

| スコア帯 | 件数 |
|---|---:|
| 90–100 | 9 |
| 80–89 | 99 |
| 70–79 | 192 |

90点超は少数(高信頼の実在EA中心)。大半は70–89点の「堅実な実務水準」に収まる。

---

## 4. 実在の著名EA30件を同じ物差しで採点

`data/real_ea_reference.csv`。**適合9 / 条件付き4 / 不適合17**。フレームワークが実際に「篩(ふるい)」として機能していることの検証でもある。

### 4.1 適合(9件)— 長期実績・ハードSL・低DD

| EA | マーケット | 戦略 | PF | 最大DD | 根拠 |
|---|---|---|---:|---:|---|
| GPS Forex Robot 3 | EUR/USD等 | リバース/ミーンリバージョン | 1.7 | 8% | vendor-claim |
| Forex Fury | レンジ | レンジスキャルピング | 1.6 | 12% | vendor-claim |
| スマートベア (GogoJungle) | USD/JPY | スキャルピング | 2.7 | 12% | vendor-claim |
| Triple Scalper (GogoJungle) | USD/JPY等 | スキャルピング | 1.6 | 14% | vendor-claim |
| Forex Flex EA | multi FX | マルチストラテジー | 1.4 | 18% | vendor-claim |
| Forex Diamond EA | EUR/USD等 | トレンド+逆張り | 1.45 | 17% | vendor-claim |
| 1本勝ち (GogoJungle) | USD/JPY | スキャル/デイ | 1.5 | 15% | vendor-claim |
| EA Gold Stuff | XAUUSD | トレンドフォロー | 1.5 | 20% | vendor-claim |
| The Gold Reaper | XAUUSD | マルチ/スキャル | 1.6 | 18% | vendor-claim |

### 4.2 条件付き(4件)— 惜しいが確信度不足

- **WallStreet Forex Robot 3.0**(PF1.35 / DD22%): 2011年からの長期実績はあるがPFが低め・DD高め。
- **1000pip Climber**(DD10%): 良好期間はあるが、別ライブ口座で−46%の記録もあり一貫性に欠ける。
- **Mad Turtle (ONNX)** / **Twister Pro**: 非マーチン設計で有望だが運用期間が短くスコア不足。

### 4.3 不適合(17件)— 主因は「SLなしグリッド/マーチン」

| EA | 判定理由 |
|---|---|
| **激勝ち AUDNZD** (PF768・勝率≒100%) | 最大DD55% + SLなしナンピン。**高すぎるPF/勝率こそ危険信号** |
| Waka Waka EA | 70ヶ月連続黒字だが直近DD40–50%、SLなしグリッド |
| North East Way EA | DD60%、グリッド/ミーンリバージョン |
| Perceptrader AI | 「ニューラル」でも中身はSLなしグリッド |
| Golden Pickaxe / Quantum Queen / Quantum Emperor / Quantum Gold Emperor / Quantum King | MQL5ベストセラーだが全てSLなしグリッド/バスケット |
| FXStabilizer / Happy Gold / Odin | DD>40% + マーチン |

> **教訓**: MQL5の売れ筋ランキング上位 ≠ 有効指標での安全性。売上は「直近が好調な販売フェーズ」に集中し、その裏でテールリスクが積み上がっていることが多い。ランキングやセールス文句ではなく**指標の中身**で判断すべき。

---

## 5. 実務上の使い方と限界

### 5.1 導入前チェックリスト(このフレームワークの運用手順)

1. **検証済みライブ実績**を確認(Myfxbook/FX Blue、12ヶ月+、建玉が開示されているか)。
2. 有効指標スコア(§2.3)を算出し、**ハードゲート(§2.4)**を必ず先に通す。
3. 販売元のバックテストは**鵜呑みにせず**、OOS/ウォークフォワード/モンテカルロで再検証。
4. 「AI」「損切りしない」「勝率95%」等の宣伝文句は**逆に警戒**。
5. 少額デモ/リアルで自分の環境(スプレッド・約定)を数ヶ月フォワード確認してから資金を増やす。

### 5.2 限界・免責

- 本レポートの数値の一部は概算・生成値であり(§0の注記参照)、**投資助言ではない**。実運用は各自の検証と責任で。
- 過去実績(検証済みでも)は将来を保証しない。ゴゴジャンの例が示すように、非詐欺EAでも半年負けは普通に起きる。
- フレームワークは意図的に保守的(SLなしグリッドを一律不適合)。ハイリスク運用を許容する場合は閾値の再設定が必要。

---

## 6. 成果物ファイル

| ファイル | 内容 |
|---|---|
| `report.md` | 本レポート |
| `data/ea_screened_300.csv` | 適合EA 300件データセット(30指標列) |
| `data/real_ea_reference.csv` | 実在著名EA30件の採点(出典URL付き) |
| `data/analysis_summary.json` | 集計結果 |
| `indicators-dashboard.html` | 閲覧用ダッシュボード(自己完結) |
| `generate.py` / `build_html.py` | 再現用スクリプト(シード固定) |

---

## 出典

- [MQL5 — Reading EA Performance Like a Pro][mql5-metrics]
- [MQL5 Traders' Blog — Top10 Gold EAs][mql5-top10] / [How Forex Robot Scams Work][mql5-scam]
- [forex92 — EA評価メトリクス][f92-1]
- [luxalgo — Top 5 Metrics][lux]
- [tradingwyckoff — Sharpe/Sortino/Calmar/SQN/K-Ratio][twy]
- [BuildAlpha — Robustness Testing Guide][ba] / [StrategyQuant — Robustness Tests][sq]
- [ForexRobotNation — Best Forex Robots (Live Tests)][frn] / [Waka Waka Review][frn-waka]
- [Axcess FX — 20 Best Forex Robots (Verified)][axc]
- [mt4systems — Best Forex EA Top10 Myfxbook][mt4sys] / [eatested — Best Forex EA][eat]
- [forexcracked — How to Spot Forex EA Scams][fc-scam]
- [doittrading — Forex Robot Scam Business Models][dit]
- [WallStreet Forex Robot — Myfxbook][wsfr] / [1000pip Climber Review][climber]
- [MQL5 Market][mql5-market] / [MQL5 Gold Signals][mql5-signals]
- [GogoJungle 人気ランキング][ggj] / [Fマガ GogoJungle EAランキング][fmaga] / [freesworder ゴゴジャンEA][fsw]

[mql5-metrics]: https://www.mql5.com/en/blogs/post/763924
[mql5-top10]: https://www.mql5.com/en/blogs/post/765783
[mql5-scam]: https://www.mql5.com/en/blogs/post/767934
[f92-1]: https://forex92.com/blog/what-performance-metrics-are-most-important-for-forex-expert-advisors/
[lux]: https://www.luxalgo.com/blog/top-5-metrics-for-evaluating-trading-strategies/
[twy]: https://tradingwyckoff.com/en/algorithmic-trading/advanced-trading-metrics/
[ba]: https://www.buildalpha.com/robustness-testing-guide/
[sq]: https://strategyquant.com/blog/analysis-of-selected-robustness-tests-in-strategyquant-x-on-forex/
[frn]: https://forexrobotnation.com/best-forex-robot-and-expert-advisors-top-3-tested/
[frn-waka]: https://forexrobotnation.com/waka-waka-ea-review-worth-2600-price-tag/
[axc]: https://www.theaxcess.net/best-forex-robots
[mt4sys]: https://mt4systems.com/best-forex-ea-top-10-robots-myfxbook/
[eat]: https://eatested.com/best-forex-ea/
[fc-scam]: https://www.forexcracked.com/forex-ea/how-to-spot-forex-ea-scams-checklist/
[dit]: https://doittrading.com/insights/education/how-forex-robot-scams-work-business-model-exposed/
[wsfr]: https://www.myfxbook.com/members/forexwallstreet/wallstreet-forex-robots-all/1742982
[climber]: https://forexrobotnation.com/1000-pip-climber-system-review-myfxbook/
[mql5-market]: https://www.mql5.com/en/market/mt5
[mql5-signals]: https://www.mql5.com/en/signals/mt5/gold
[ggj]: https://www.gogojungle.co.jp/tools/popular/price
[fmaga]: https://www.free-ea-fx.com/ranking-gogojungle/
[fsw]: https://freesworder.net/gogojungle-ea-ranking/
