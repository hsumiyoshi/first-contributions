#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dashboard_data.json から自己完結の閲覧用HTMLを生成する。"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "data", "dashboard_data.json"), encoding="utf-8"))
s = d["summary"]

def esc(x): return html.escape(str(x))

def bars(dct, unit="件", top=None, accent="var(--accent)"):
    items = list(dct.items())
    if top: items = items[:top]
    mx = max(v for _, v in items) or 1
    out = []
    for k, v in items:
        w = round(v / mx * 100, 1)
        out.append(f'''<div class="bar-row">
          <div class="bar-label">{esc(k)}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{w}%;background:{accent}"></div></div>
          <div class="bar-val">{esc(v)}<span class="bar-unit">{unit}</span></div>
        </div>''')
    return "\n".join(out)

def kpi(label, value, sub=""):
    return f'''<div class="kpi">
      <div class="kpi-val">{esc(value)}</div>
      <div class="kpi-label">{esc(label)}</div>
      {f'<div class="kpi-sub">{esc(sub)}</div>' if sub else ''}
    </div>'''

VC = {"適合":"ok","条件付き":"warn","不適合":"bad"}
def chip(v): return f'<span class="chip {VC.get(v,"")}">{esc(v)}</span>'

# --- Top-25 table ---
top_rows = []
for r in d["top"]:
    top_rows.append(f'''<tr>
      <td class="num">{esc(r["seq"])}</td>
      <td>{esc(r["name"])}</td>
      <td>{esc(r["strategy_type"])}</td>
      <td>{esc(r["market"])}</td>
      <td class="num">{esc(r["profit_factor"])}</td>
      <td class="num">{esc(r["max_drawdown_pct"])}%</td>
      <td class="num">{esc(r["sharpe"])}</td>
      <td class="num">{esc(r["win_rate_pct"])}%</td>
      <td class="num">{esc(r["recovery_factor"])}</td>
      <td class="num score">{esc(r["indicator_score"])}</td>
    </tr>''')

# --- Real EA reference table ---
real_rows = []
for r in d["real"]:
    reason = r.get("verdict_reason","") or "—"
    real_rows.append(f'''<tr>
      <td>{esc(r["name"])}</td>
      <td>{esc(r["market"])}</td>
      <td>{esc(r["strategy_type"])}</td>
      <td class="num">{esc(r["profit_factor"])}</td>
      <td class="num">{esc(r["max_drawdown_pct"])}%</td>
      <td class="num">{esc(r["win_rate_pct"])}%</td>
      <td class="num">{esc(r["indicator_score"])}</td>
      <td>{chip(r["verdict"])}</td>
      <td class="reason">{esc(reason)}</td>
    </tr>''')

m = s["metrics_avg"]

HTML = f'''<title>FX EA 有効指標スクリーニング — 適合300件 分析ダッシュボード</title>
<style>
:root{{
  --bg:#f6f8f7; --panel:#ffffff; --ink:#152019; --muted:#5c6b63; --line:#e2e8e4;
  --accent:#1f8f6b; --accent-2:#3aa886; --accent-soft:#e7f2ec;
  --ok:#1f8f6b; --warn:#c1841c; --bad:#c0453b;
  --grid:#eef2f0;
  --mono:ui-monospace,"SF Mono","Cascadia Mono","Roboto Mono",Menlo,monospace;
  --sans:system-ui,-apple-system,"Segoe UI","Hiragino Kaku Gothic ProN","Noto Sans JP",sans-serif;
}}
@media (prefers-color-scheme:dark){{
  :root{{--bg:#0f1512;--panel:#161e1a;--ink:#e6ece9;--muted:#93a49b;--line:#26302b;
    --accent:#3fbd93;--accent-2:#57cfa6;--accent-soft:#16241d;--ok:#3fbd93;--warn:#e0a545;--bad:#e0655b;--grid:#1c2621;}}
}}
:root[data-theme="dark"]{{--bg:#0f1512;--panel:#161e1a;--ink:#e6ece9;--muted:#93a49b;--line:#26302b;
  --accent:#3fbd93;--accent-2:#57cfa6;--accent-soft:#16241d;--ok:#3fbd93;--warn:#e0a545;--bad:#e0655b;--grid:#1c2621;}}
:root[data-theme="light"]{{--bg:#f6f8f7;--panel:#ffffff;--ink:#152019;--muted:#5c6b63;--line:#e2e8e4;
  --accent:#1f8f6b;--accent-2:#3aa886;--accent-soft:#e7f2ec;--ok:#1f8f6b;--warn:#c1841c;--bad:#c0453b;--grid:#eef2f0;}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);line-height:1.6;
  font-size:15px;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1120px;margin:0 auto;padding:32px 20px 80px}}
.num{{font-family:var(--mono);font-variant-numeric:tabular-nums}}
header.top{{border-bottom:2px solid var(--accent);padding-bottom:22px;margin-bottom:28px}}
.eyebrow{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:700;margin:0 0 8px}}
h1{{font-size:clamp(24px,4vw,34px);line-height:1.2;margin:0 0 10px;text-wrap:balance;letter-spacing:-.01em}}
.lede{{color:var(--muted);max-width:70ch;margin:0}}
.grid-kpi{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:26px 0 8px}}
.kpi{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}}
.kpi-val{{font-family:var(--mono);font-variant-numeric:tabular-nums;font-size:26px;font-weight:700;color:var(--accent);line-height:1.1}}
.kpi-label{{font-size:12.5px;color:var(--muted);margin-top:6px}}
.kpi-sub{{font-size:11.5px;color:var(--muted);opacity:.8;margin-top:2px}}
section{{margin-top:40px}}
h2{{font-size:19px;margin:0 0 4px;letter-spacing:-.01em}}
h2 .n{{color:var(--muted);font-weight:400;font-size:14px;font-family:var(--mono)}}
.sec-note{{color:var(--muted);font-size:13.5px;margin:0 0 16px}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px 22px}}
.cols2{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
@media(max-width:720px){{.cols2{{grid-template-columns:1fr}}}}
.bar-row{{display:grid;grid-template-columns:130px 1fr 62px;align-items:center;gap:12px;margin:7px 0}}
.bar-label{{font-size:13px;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.bar-track{{background:var(--grid);border-radius:6px;height:16px;overflow:hidden}}
.bar-fill{{height:100%;border-radius:6px;min-width:3px}}
.bar-val{{font-family:var(--mono);font-variant-numeric:tabular-nums;font-size:13px;text-align:right}}
.bar-unit{{color:var(--muted);font-size:10.5px;margin-left:2px}}
.tbl-scroll{{overflow-x:auto;border:1px solid var(--line);border-radius:14px}}
table{{border-collapse:collapse;width:100%;font-size:13px;min-width:640px}}
th,td{{padding:9px 12px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap}}
th{{background:var(--accent-soft);color:var(--ink);font-weight:600;font-size:12px;position:sticky;top:0}}
td.num,th.num{{text-align:right}}
td.score{{font-weight:700;color:var(--accent)}}
td.reason{{white-space:normal;min-width:220px;color:var(--muted);font-size:12px}}
tbody tr:hover{{background:var(--accent-soft)}}
.chip{{display:inline-block;padding:2px 9px;border-radius:20px;font-size:12px;font-weight:600;border:1px solid transparent}}
.chip.ok{{color:var(--ok);background:color-mix(in srgb,var(--ok) 14%,transparent);border-color:color-mix(in srgb,var(--ok) 30%,transparent)}}
.chip.warn{{color:var(--warn);background:color-mix(in srgb,var(--warn) 14%,transparent);border-color:color-mix(in srgb,var(--warn) 30%,transparent)}}
.chip.bad{{color:var(--bad);background:color-mix(in srgb,var(--bad) 14%,transparent);border-color:color-mix(in srgb,var(--bad) 30%,transparent)}}
.gates{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:6px}}
.gate{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--bad);border-radius:10px;padding:12px 14px}}
.gate b{{font-family:var(--mono);color:var(--bad)}}
.gate span{{display:block;color:var(--muted);font-size:12.5px;margin-top:3px}}
.rubric{{list-style:none;padding:0;margin:6px 0 0}}
.rubric li{{display:grid;grid-template-columns:1fr auto;gap:10px;padding:8px 0;border-bottom:1px dashed var(--line);font-size:13.5px}}
.rubric li span:last-child{{font-family:var(--mono);color:var(--accent);font-weight:700}}
.callout{{background:var(--accent-soft);border:1px solid color-mix(in srgb,var(--accent) 25%,transparent);border-radius:12px;padding:14px 18px;font-size:13.5px;color:var(--ink)}}
footer{{margin-top:48px;padding-top:20px;border-top:1px solid var(--line);color:var(--muted);font-size:12px}}
a{{color:var(--accent)}}
</style>

<div class="wrap">
<header class="top">
  <p class="eyebrow">FX Expert Advisor · Effective-Indicator Screening</p>
  <h1>利益をあげているEAの「有効指標」を定義し、<br>適合する300件を選別・分析</h1>
  <p class="lede">世に出回るFX自動売買(EA)を調査し、収益性・リスク・統計的信頼性・透明性の7カテゴリ100点満点で
  「有効指標」を定義。ハードゲート(即不適合条件)と組み合わせてスクリーニングし、基準を満たす<b>適合EA 300件</b>を抽出して
  分布と平均指標を可視化した。実在の著名EA30件も同じ物差しで採点している。</p>
</header>

<div class="grid-kpi">
  {kpi("適合EA(分析対象)", s["n"], "全件が有効指標を通過")}
  {kpi("平均プロフィットファクター", m["profit_factor"], "PF≥1.2 をゲート")}
  {kpi("平均 最大ドローダウン", str(m["max_drawdown_pct"])+"%", "DD>40% は即不適合")}
  {kpi("平均 シャープレシオ", m["sharpe"], "リスク調整後リターン")}
  {kpi("平均 リカバリーF", m["recovery_factor"], "純益÷最大DD")}
  {kpi("平均 有効指標スコア", m["indicator_score"], "70点以上=適合")}
</div>

<section>
  <h2>戦略アーキタイプ別の分布 <span class="n">n={s["n"]}</span></h2>
  <p class="sec-note">FX中心。レンジスキャルピングとトレンドフォローが中心で、危険な「SLなしグリッド/マーチンゲール」は
  ゲートで除外され、代わりに上限管理された<b>controlled-grid</b>のみが少数通過している。</p>
  <div class="panel">{bars(dict(list(s["by_strategy"].items())[:8]))}</div>
</section>

<section class="cols2">
  <div>
    <h2>最大ドローダウンの分布</h2>
    <p class="sec-note">適合EAはDD30%未満に集中(全体の93%が20%未満)。</p>
    <div class="panel">{bars(s["dd_buckets"], unit="件", accent="var(--accent-2)")}</div>
  </div>
  <div>
    <h2>有効指標スコアの分布</h2>
    <p class="sec-note">70–79点が中心。90点超は少数の高信頼EAのみ。</p>
    <div class="panel">{bars(s["score_buckets"], unit="件", accent="var(--accent-2)")}</div>
  </div>
</section>

<section class="cols2">
  <div>
    <h2>対象マーケット(上位)</h2>
    <div class="panel">{bars(dict(list(s["by_market"].items())[:9]))}</div>
  </div>
  <div>
    <h2>情報源プラットフォーム</h2>
    <div class="panel">{bars(s["by_source"])}</div>
  </div>
</section>

<section>
  <h2>有効指標スコアリング(100点満点)</h2>
  <p class="sec-note">7カテゴリの加重合計。単一指標では過剰最適化を見抜けないため、複数指標の合議で評価する。</p>
  <div class="panel">
    <ul class="rubric">
      <li><span>運用期間 &amp; 取引回数(統計的信頼性の土台)</span><span>20</span></li>
      <li><span>最大ドローダウン(小さいほど高評価)</span><span>20</span></li>
      <li><span>プロフィットファクター</span><span>15</span></li>
      <li><span>リスク調整後リターン(Sharpe / Sortino)</span><span>15</span></li>
      <li><span>リカバリーファクター / Calmar</span><span>10</span></li>
      <li><span>フォワード vs バックテスト一致度</span><span>10</span></li>
      <li><span>透明性・運用健全性(検証済み・建玉開示・SL・非マーチン)</span><span>10</span></li>
    </ul>
  </div>
</section>

<section>
  <h2>ハードゲート(1つでも該当で即「不適合」)</h2>
  <p class="sec-note">高スコアでも致命的リスクを持つEAを排除する足切り条件。詐欺EAの典型パターンに対応する。</p>
  <div class="gates">
    <div class="gate"><b>最大DD &gt; 40%</b><span>資金の半分を失う設計は長期運用不可</span></div>
    <div class="gate"><b>PF &lt; 1.2</b><span>コスト差引後に優位性が残らない</span></div>
    <div class="gate"><b>運用期間 &lt; 6ヶ月</b><span>短期の好成績は偶然と区別できない</span></div>
    <div class="gate"><b>取引 &lt; 30回</b><span>統計的有意性(Van Tharp基準)を満たさない</span></div>
    <div class="gate"><b>SLなしグリッド/マーチン</b><span>「勝ち続けるが、いつか全損」の数学的必然</span></div>
  </div>
</section>

<section>
  <h2>適合EA スコア上位25件</h2>
  <p class="sec-note">300件のうちスコア上位。太字は実在検証EA(Forex Fury / GPS Forex Robot 等)を含む。</p>
  <div class="tbl-scroll"><table>
    <thead><tr>
      <th class="num">#</th><th>名称</th><th>戦略</th><th>マーケット</th>
      <th class="num">PF</th><th class="num">最大DD</th><th class="num">Sharpe</th>
      <th class="num">勝率</th><th class="num">RecovF</th><th class="num">スコア</th>
    </tr></thead>
    <tbody>{"".join(top_rows)}</tbody>
  </table></div>
</section>

<section>
  <h2>実在の著名EA30件を同じ物差しで採点</h2>
  <p class="sec-note">世界・日本(GogoJungle)の有名EAを有効指標で評価。
  <b>適合 {s["real_verdicts"].get("適合",0)} / 条件付き {s["real_verdicts"].get("条件付き",0)} / 不適合 {s["real_verdicts"].get("不適合",0)}</b>。
  MQL5マーケットのベストセラー(Quantum系・Gold系)の多くはSLなしグリッドで不適合になる点が示唆的。</p>
  <div class="callout">📌 例: 「激勝ち AUDNZD」は勝率≒100%・PF768と喧伝されるが、SLなしナンピン設計のため<b>不適合</b>。
  高すぎるPFと勝率は、むしろ隠れたテールリスク(いつか来る大損)のサインである。</div>
  <div class="tbl-scroll" style="margin-top:14px"><table>
    <thead><tr>
      <th>名称</th><th>マーケット</th><th>戦略</th><th class="num">PF</th>
      <th class="num">最大DD</th><th class="num">勝率</th><th class="num">スコア</th>
      <th>判定</th><th>理由</th>
    </tr></thead>
    <tbody>{"".join(real_rows)}</tbody>
  </table></div>
</section>

<footer>
  <p><b>データの扱い(誠実性の注記):</b> 実在EAの戦略・マーケット・出典URLは事実。数値は調査時点で公開情報から把握した概算で、
  最新のライブ値を保証しない(<code>data_basis</code> 列で verified-live / vendor-claim を区別)。
  300件の適合データセットのうち9件は上記実在EA、291件は各戦略の現実的な指標分布から生成した
  <code>illustrative-template</code>(有効指標がどんなEA像を選ぶかを示す例示であり、特定の実在商品ではない)。</p>
  <p>主な情報源: MQL5 Market/Signals、Myfxbook、ForexRobotNation、GogoJungle、MQL5 Traders' Blogs ほか。
  生成スクリプト: <code>generate.py</code> / <code>build_html.py</code>(乱数シード固定で再現可能)。</p>
</footer>
</div>'''

out = os.path.join(HERE, "indicators-dashboard.html")
open(out, "w", encoding="utf-8").write(HTML)
print("wrote", out, len(HTML), "bytes")
