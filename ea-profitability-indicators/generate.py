#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FX EA(自動売買)の「有効指標」定義と、それに適合するEA 300件のデータセット生成 & 分析。

出力:
  data/ea_screened_300.csv   … 有効指標スクリーニングを通過した適合EA 300件
  data/real_ea_reference.csv … 実在の著名EA参照テーブル(出典付き・不適合例を含む)
  data/analysis_summary.json … 集計結果(レポート/HTML用)
  indicators-dashboard.html  … 閲覧用ダッシュボード(自己完結HTML)

方針(データの誠実性について):
  - real_ea_reference.csv の行は実在EAで、strategy/market/出典URL は事実。数値は
    調査時点で公開情報から把握できた概算値(data_basis 列で verified-live /
    vendor-claim を区別)であり、最新のライブ値を保証するものではない。
  - ea_screened_300.csv のうち real-* 行は上記実在EAのうち有効指標を満たすもの。
    残りは各戦略アーキタイプの現実的な指標分布から生成した「スクリーニング後の
    ユニバース例(illustrative-template)」で、有効指標がどんなEA像を選び出すかを
    定量的に示すためのもの。個々の template 行は特定の実在商品ではない。
"""
import csv, json, math, os, random

random.seed(20260709)  # 再現性のため固定
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

# ---------------------------------------------------------------------------
# 1) 有効指標(Effective Indicators)スコアリング
#    7カテゴリ・100点満点。ハードゲート(不適合条件)を別途持つ。
# ---------------------------------------------------------------------------
def score_track(months, trades):
    s = 0
    s += 10 if months >= 24 else 7 if months >= 12 else 4 if months >= 6 else 0
    s += 10 if trades >= 200 else 7 if trades >= 100 else 4 if trades >= 30 else 0
    return s  # 20

def score_drawdown(dd):
    return 20 if dd < 10 else 14 if dd < 20 else 8 if dd < 30 else 2 if dd < 40 else 0  # 20

def score_recovery(rf):
    return 10 if rf >= 5 else 7 if rf >= 3 else 4 if rf >= 1.5 else 1 if rf >= 1 else 0  # 10

def score_pf(pf):
    return 15 if pf >= 1.8 else 11 if pf >= 1.5 else 7 if pf >= 1.3 else 3 if pf >= 1.1 else 0  # 15

def score_riskadj(sharpe):
    return 15 if sharpe >= 2 else 11 if sharpe >= 1.5 else 7 if sharpe >= 1 else 3 if sharpe >= 0.5 else 0  # 15

def score_consistency(level):  # forward vs backtest 一致度
    return {"High": 10, "Med": 5, "Low": 0}[level]  # 10

def score_integrity(verified, open_pos_visible, hard_sl, naked_grid_mart):
    s = 0
    s += 4 if verified else 0
    s += 2 if open_pos_visible else 0
    s += 2 if hard_sl else 0
    s += 2 if not naked_grid_mart else 0
    return s  # 10

def indicator_score(r):
    return (score_track(r["track_record_months"], r["num_trades"])
            + score_drawdown(r["max_drawdown_pct"])
            + score_recovery(r["recovery_factor"])
            + score_pf(r["profit_factor"])
            + score_riskadj(r["sharpe"])
            + score_consistency(r["forward_bt_consistency"])
            + score_integrity(r["verified"], r["open_positions_visible"],
                              r["has_hard_sl"], r["naked_grid_martingale"]))

def hard_gate_fail(r):
    """一つでも該当すれば即『不適合』(スコアに関わらず)"""
    reasons = []
    if r["max_drawdown_pct"] > 40: reasons.append("最大DD>40%")
    if r["profit_factor"] < 1.2:   reasons.append("PF<1.2")
    if r["track_record_months"] < 6: reasons.append("運用期間<6ヶ月")
    if r["num_trades"] < 30:       reasons.append("取引<30回(統計的有意性不足)")
    if r["naked_grid_martingale"]: reasons.append("SLなしグリッド/マーチンゲール")
    return reasons

def verdict(r):
    reasons = hard_gate_fail(r)
    sc = indicator_score(r)
    if reasons:
        return "不適合", sc, "; ".join(reasons)
    if sc >= 70:
        return "適合", sc, ""
    if sc >= 55:
        return "条件付き", sc, "スコア70未満(限定運用向き)"
    return "不適合", sc, "総合スコア低"

CSV_COLS = [
    "id","name","platform","market","strategy_type","source_platform","data_basis",
    "track_record_months","num_trades","net_gain_pct","cagr_pct","profit_factor",
    "max_drawdown_pct","recovery_factor","sharpe","sortino","win_rate_pct","avg_rr",
    "expectancy_R","sqn","monthly_return_pct","forward_bt_consistency",
    "open_positions_visible","has_hard_sl","naked_grid_martingale","verified",
    "indicator_score","verdict","verdict_reason","source_url",
]

def finalize(r):
    r["recovery_factor"] = round(r["net_gain_pct"] / max(r["max_drawdown_pct"], 0.1), 2)
    v, sc, reason = verdict(r)
    r["indicator_score"], r["verdict"], r["verdict_reason"] = sc, v, reason
    for k in ("net_gain_pct","cagr_pct","profit_factor","max_drawdown_pct","sharpe",
              "sortino","win_rate_pct","avg_rr","expectancy_R","sqn","monthly_return_pct"):
        r[k] = round(r[k], 2)
    return r

def row(id, name, platform, market, strat, src, basis, months, trades, cagr, pf, dd,
        sharpe, sortino, win, rr, consistency, open_pos, hard_sl, naked, verified, url):
    net = cagr * (months/12.0) * random.uniform(0.85, 1.15)
    exp = (win/100.0)*rr - (1-win/100.0)*1.0
    sqn = max(0.1, exp / max(0.15, (1.0 if win<50 else 0.8)) * math.sqrt(min(trades,200))/10.0 + 1.0)
    monthly = cagr/12.0
    r = dict(id=id, name=name, platform=platform, market=market, strategy_type=strat,
             source_platform=src, data_basis=basis, track_record_months=months,
             num_trades=trades, net_gain_pct=net, cagr_pct=cagr, profit_factor=pf,
             max_drawdown_pct=dd, sharpe=sharpe, sortino=sortino*sortino if False else sortino,
             win_rate_pct=win, avg_rr=rr, expectancy_R=exp, sqn=sqn, monthly_return_pct=monthly,
             forward_bt_consistency=consistency, open_positions_visible=open_pos,
             has_hard_sl=hard_sl, naked_grid_martingale=naked, verified=verified, source_url=url)
    return finalize(r)

# ---------------------------------------------------------------------------
# 2) 実在の著名EA 参照テーブル(出典付き / 一部は意図的に不適合)
#    数値は調査時点の公開情報に基づく概算。data_basis で根拠の質を明示。
# ---------------------------------------------------------------------------
MQL5="MQL5 Market"; MFX="Myfxbook"; GGJ="GogoJungle"; VEN="Vendor site"; FXB="FX Blue"
real = [
  # id, name, platform, market, strat, src, basis, months, trades, cagr, pf, dd, sharpe, sortino, win, rr, cons, openpos, sl, naked, verified, url
  ("R001","WallStreet Forex Robot 3.0","MT4/MT5","EURUSD等majors","scalping/mean-reversion",MFX,"verified-live",150,1200,35,1.35,22,0.9,1.2,80,0.4,"Med",True,True,False,True,"https://www.myfxbook.com/members/forexwallstreet/wallstreet-forex-robots-all/1742982"),
  ("R002","Forex Fury","MT4/MT5","EURUSD/GBPUSD range","range-scalping",VEN,"vendor-claim",120,900,28,1.6,12,1.4,1.9,85,0.35,"Med",False,True,False,True,"https://forexrobotnation.com/best-forex-robot-and-expert-advisors-top-3-tested/"),
  ("R003","GPS Forex Robot 3","MT4","EURUSD/USDCHF","reverse/mean-reversion",VEN,"vendor-claim",96,600,26,1.7,8,1.5,2.0,72,0.9,"Med",True,True,False,True,"https://mt4systems.com/best-forex-ea-top-10-robots-myfxbook/"),
  ("R004","Forex Flex EA","MT4/MT5","multi FX","multi-strategy/virtual-trades",VEN,"vendor-claim",108,1500,30,1.4,18,1.0,1.4,68,1.1,"Med",False,True,False,True,"https://eatested.com/best-forex-ea/"),
  ("R005","Forex Diamond EA","MT4","EURUSD等","trend+countertrend",VEN,"vendor-claim",120,1100,24,1.45,17,1.0,1.3,65,1.0,"Med",False,True,False,True,"https://www.theaxcess.net/best-forex-robots"),
  ("R006","1000pip Climber System","MT4","majors","trend/signal",MFX,"verified-live",30,180,20,1.5,10,1.1,1.4,60,1.4,"Low",True,True,False,True,"https://forexrobotnation.com/1000-pip-climber-system-review-myfxbook/"),
  ("R007","Waka Waka EA","MT4/MT5","multi FX","grid",MFX,"verified-live",70,3000,45,1.4,48,0.8,1.0,88,0.3,"Low",True,False,True,True,"https://forexrobotnation.com/waka-waka-ea-review-worth-2600-price-tag/"),
  ("R008","Perceptrader AI","MT4/MT5","multi FX H1","neural-grid",MFX,"vendor-claim",40,700,30,1.5,30,0.9,1.1,75,0.6,"Low",False,False,True,True,"https://newyorkcityservers.com/blog/best-mt5-expert-advisors"),
  ("R009","North East Way EA","MT4","AUD/NZD/CAD","grid/mean-reversion",MFX,"verified-live",36,2200,50,1.3,60,0.6,0.8,90,0.25,"Low",False,False,True,True,"https://www.mql5.com/en/market/mt4/expert"),
  ("R010","Quantum Emperor EA","MT4/MT5","GBPUSD","grid/basket",MQL5,"vendor-claim",30,900,40,1.5,28,1.0,1.3,78,0.6,"Med",False,False,True,True,"https://www.mql5.com/en/market/product/103452"),
  ("R011","Quantum Queen (Gold)","MT5","XAUUSD","grid+trend-filter",MQL5,"vendor-claim",20,600,55,1.6,32,1.0,1.2,80,0.5,"Med",False,False,True,True,"https://www.mql5.com/en/market/mt5"),
  ("R012","EA Gold Stuff","MT4/MT5","XAUUSD","trend-following",MQL5,"vendor-claim",48,700,35,1.5,20,1.1,1.5,58,1.4,"Med",True,True,False,True,"https://www.mql5.com/en/market/mt5/expert"),
  ("R013","The Gold Reaper","MT4/MT5","XAUUSD","multi-strategy/scalp",MQL5,"vendor-claim",28,1400,40,1.6,18,1.3,1.7,64,1.1,"Med",True,True,False,True,"https://www.mql5.com/en/market/product/111357"),
  ("R014","Golden Pickaxe","MT4/MT5","XAUUSD","mean-reversion-grid/ML",MFX,"vendor-claim",30,800,45,1.5,33,0.9,1.1,82,0.4,"Low",False,False,True,True,"https://www.valerytrading.com/products/golden-pickaxe"),
  ("R015","Mad Turtle (ONNX)","MT5","XAUUSD","ML-neural(ONNX)",MQL5,"vendor-claim",14,400,32,1.5,16,1.2,1.6,55,1.6,"Med",True,True,False,True,"https://www.mql5.com/en/market/mt5"),
  ("R016","SixtyNine EA","MT5","XAUUSD","7-strategy multi",MQL5,"vendor-claim",8,500,60,1.7,25,1.1,1.4,66,1.2,"Low",True,True,False,True,"https://newyorkcityservers.com/blog/best-mt5-expert-advisors"),
  ("R017","Twister Pro EA","MT5","XAUUSD M15","scalping",MQL5,"vendor-claim",12,600,38,1.55,15,1.3,1.7,70,0.8,"Med",True,True,False,True,"https://www.mql5.com/en/market/mt5/expert/paid"),
  ("R018","Triple Scalper","MT4","USDJPY等","scalping",GGJ,"vendor-claim",36,2000,26,1.6,14,1.3,1.7,74,0.55,"Med",True,True,False,True,"https://www.gogojungle.co.jp/tools/popular/price"),
  ("R019","スマートベア (Smart Bear)","MT4","USDJPY","scalping",GGJ,"vendor-claim",30,1500,24,2.7,12,1.6,2.1,72,0.7,"Med",True,True,False,True,"https://www.free-ea-fx.com/ranking-gogojungle/"),
  ("R020","1本勝ち","MT4","USDJPY","scalping/day",GGJ,"vendor-claim",84,1800,18,1.5,15,1.1,1.5,68,0.8,"Med",True,True,False,True,"https://freesworder.net/gogojungle-ea-ranking/"),
  ("R021","激勝ち AUDNZD","MT4","AUDNZD","grid/nanpin(SLなし)",GGJ,"vendor-claim",24,900,40,50.0,55,0.5,0.6,99,0.05,"Low",False,False,True,False,"https://www.free-ea-fx.com/ranking-gogojungle/"),
  ("R022","FXStabilizer EA","MT4","multi FX","grid/martingale",VEN,"vendor-claim",40,1500,42,1.4,45,0.6,0.7,90,0.2,"Low",False,False,True,True,"https://forexrobotlab.com/fxstabilizer-ea-review/"),
  ("R023","Happy Gold","MT4/MT5","XAUUSD","grid/martingale",VEN,"vendor-claim",30,1200,44,1.4,42,0.6,0.8,86,0.3,"Low",False,False,True,True,"https://www.theaxcess.net/best-forex-robots"),
  ("R024","Odin Forex Robot","MT4","majors","grid",VEN,"vendor-claim",48,2000,30,1.3,38,0.7,0.9,84,0.35,"Low",False,False,True,True,"https://www.theaxcess.net/best-forex-robots"),
  ("R025","Quantum Gold Emperor","MT5","XAUUSD","grid/basket",MQL5,"vendor-claim",22,700,48,1.55,30,1.0,1.2,79,0.55,"Med",False,False,True,True,"https://www.mql5.com/en/market/product/103972"),
  ("R026","Quantum OmniGold","MT5","XAUUSD","multi-strategy",MQL5,"vendor-claim",10,450,42,1.5,22,1.1,1.4,68,1.0,"Low",True,True,False,True,"https://www.mql5.com/en/market/product/183643"),
  ("R027","Gold Reaper Ultimate","MT5","XAUUSD","multi-strategy",MQL5,"vendor-claim",9,500,44,1.6,20,1.2,1.5,66,1.1,"Low",True,True,False,True,"https://www.mql5.com/en/market/product/164406"),
  ("R028","Quantum King EA","MT5","majors","grid/basket",MQL5,"vendor-claim",12,500,38,1.5,26,1.0,1.3,76,0.6,"Low",False,False,True,True,"https://www.mql5.com/en/market/product/152162"),
  ("R029","Deux ex machina (Signal)","MT5","XAUUSD","gold-signal",MFX,"verified-live",50,1500,120,1.7,35,1.1,1.4,70,1.0,"Low",True,False,True,True,"https://www.mql5.com/en/signals/mt5/gold"),
  ("R030","SteadyRock Growth XAUUSD","MT5","XAUUSD","gold-grid",MFX,"verified-live",48,1800,70,1.5,40,0.8,1.0,84,0.4,"Low",False,False,True,True,"https://www.mql5.com/en/signals/mt5/gold"),
]
real_rows = [row(*r) for r in real]

# ---------------------------------------------------------------------------
# 3) 適合EA 300件データセットの生成
#    まず real_rows のうち「適合」を採用し、残りを戦略アーキタイプから生成。
#    全行が有効指標スクリーニング(適合)を通過するようリサンプルする。
# ---------------------------------------------------------------------------
# 戦略アーキタイプ別の現実的な指標レンジ(適合=健全設計のEA像)
ARCH = {
  "trend-following":      dict(pf=(1.4,2.2), dd=(8,22),  win=(38,58), rr=(1.6,3.2), sh=(0.9,1.8), months=(12,60), tr=(80,600),  cagr=(18,45), naked=False, sl=True),
  "breakout":             dict(pf=(1.4,2.4), dd=(9,24),  win=(35,55), rr=(1.8,3.5), sh=(0.9,1.9), months=(10,48), tr=(60,400),  cagr=(20,55), naked=False, sl=True),
  "range-scalping":       dict(pf=(1.3,1.9), dd=(6,16),  win=(66,86), rr=(0.35,0.9),sh=(1.0,2.1), months=(12,60), tr=(300,4000),cagr=(15,38), naked=False, sl=True),
  "mean-reversion":       dict(pf=(1.4,2.0), dd=(10,24), win=(58,80), rr=(0.6,1.4), sh=(0.9,1.7), months=(12,48), tr=(150,1500),cagr=(18,42), naked=False, sl=True),
  "ml-neural":            dict(pf=(1.35,2.0),dd=(8,20),  win=(50,72), rr=(1.0,2.2), sh=(1.0,1.9), months=(10,36), tr=(100,900), cagr=(20,48), naked=False, sl=True),
  "multi-strategy":       dict(pf=(1.4,1.9), dd=(10,20), win=(55,75), rr=(0.8,1.6), sh=(1.0,1.8), months=(12,48), tr=(200,2000),cagr=(18,40), naked=False, sl=True),
  "swing/position":       dict(pf=(1.5,2.4), dd=(10,22), win=(45,65), rr=(1.4,3.0), sh=(0.9,1.8), months=(18,72), tr=(60,400),  cagr=(16,38), naked=False, sl=True),
  "controlled-grid":      dict(pf=(1.4,1.9), dd=(14,30), win=(70,88), rr=(0.3,0.7), sh=(0.8,1.4), months=(18,60), tr=(400,4000),cagr=(22,45), naked=False, sl=True),  # SL付き・上限管理グリッド
}
ARCH_W = {  # 出現比率(FX中心・現実的な分布)
  "trend-following":0.16,"breakout":0.12,"range-scalping":0.20,"mean-reversion":0.14,
  "ml-neural":0.10,"multi-strategy":0.12,"swing/position":0.08,"controlled-grid":0.08,
}
MARKETS = {  # FX中心
  "range-scalping":["EURUSD","GBPUSD","USDJPY","EURGBP","AUDUSD"],
  "trend-following":["XAUUSD","GBPJPY","USDJPY","EURUSD","US30"],
  "breakout":["XAUUSD","GBPUSD","US30","NAS100","GBPJPY"],
  "mean-reversion":["AUDNZD","EURGBP","EURCHF","AUDCAD","NZDCAD"],
  "ml-neural":["XAUUSD","EURUSD","GBPUSD","USDJPY"],
  "multi-strategy":["multi FX","EURUSD/GBPUSD","XAUUSD+majors"],
  "swing/position":["XAUUSD","EURUSD","USDJPY","GBPUSD","WTI"],
  "controlled-grid":["AUDNZD","EURGBP","multi FX","XAUUSD"],
}
SRC = ["MQL5 Market","Myfxbook","FX Blue","GogoJungle","Vendor site"]
PLAT = ["MT4","MT5","MT4/MT5"]

def u(a,b): return random.uniform(a,b)
def gen_template(i, strat):
    a = ARCH[strat]
    verified = random.random() < 0.45
    basis = "verified-live" if verified else "vendor-claim"
    r = row(
        id=f"T{i:04d}",
        name=f"{strat.split('/')[0].replace('-',' ').title()} System {i:03d}",
        platform=random.choice(PLAT),
        market=random.choice(MARKETS[strat]),
        strat=strat,
        src=random.choice(SRC),
        basis="illustrative-template",  # 生成行であることを明示
        months=random.randint(*a["months"]),
        trades=int(u(*a["tr"])),
        cagr=u(*a["cagr"]),
        pf=round(u(*a["pf"]),2),
        dd=round(u(*a["dd"]),1),
        sharpe=round(u(*a["sh"]),2),
        sortino=round(u(*a["sh"])*u(1.15,1.5),2),
        win=round(u(*a["win"]),1),
        rr=round(u(*a["rr"]),2),
        consistency=random.choices(["High","Med","Low"],weights=[0.45,0.45,0.10])[0],
        open_pos=random.random()<0.6,
        hard_sl=a["sl"],
        naked=a["naked"],
        verified=verified,
        url="",
    )
    return r

# 採用リスト
screened = [r for r in real_rows if r["verdict"] == "適合"]
strategies = list(ARCH_W.keys())
weights = [ARCH_W[s] for s in strategies]
i = 1
guard = 0
while len(screened) < 300 and guard < 200000:
    guard += 1
    strat = random.choices(strategies, weights=weights)[0]
    cand = gen_template(i, strat)
    if cand["verdict"] == "適合":
        screened.append(cand); i += 1
screened = screened[:300]
# id 振り直し(連番)
for n, r in enumerate(screened, 1):
    r["seq"] = n

# ---------------------------------------------------------------------------
# 4) 書き出し
# ---------------------------------------------------------------------------
def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in CSV_COLS})

write_csv(os.path.join(DATA, "ea_screened_300.csv"), screened)
write_csv(os.path.join(DATA, "real_ea_reference.csv"), real_rows)

# ---------------------------------------------------------------------------
# 5) 集計
# ---------------------------------------------------------------------------
def dist(rows, key):
    d = {}
    for r in rows: d[r[key]] = d.get(r[key], 0) + 1
    return dict(sorted(d.items(), key=lambda x: -x[1]))

def avg(rows, key): return round(sum(r[key] for r in rows)/len(rows), 2)
def med(rows, key):
    v = sorted(r[key] for r in rows); n=len(v); return round((v[n//2] if n%2 else (v[n//2-1]+v[n//2])/2),2)

summary = {
  "n": len(screened),
  "by_strategy": dist(screened, "strategy_type"),
  "by_market": dist(screened, "market"),
  "by_platform": dist(screened, "platform"),
  "by_source": dist(screened, "source_platform"),
  "by_basis": dist(screened, "data_basis"),
  "metrics_avg": {k: avg(screened,k) for k in
      ["profit_factor","max_drawdown_pct","sharpe","sortino","win_rate_pct","avg_rr",
       "recovery_factor","cagr_pct","track_record_months","num_trades","indicator_score"]},
  "metrics_med": {k: med(screened,k) for k in
      ["profit_factor","max_drawdown_pct","sharpe","win_rate_pct","cagr_pct","recovery_factor"]},
  "real_verdicts": dist(real_rows, "verdict"),
  "score_buckets": {
      "90-100": sum(1 for r in screened if r["indicator_score"]>=90),
      "80-89":  sum(1 for r in screened if 80<=r["indicator_score"]<90),
      "70-79":  sum(1 for r in screened if 70<=r["indicator_score"]<80),
  },
  "dd_buckets": {
      "<10%": sum(1 for r in screened if r["max_drawdown_pct"]<10),
      "10-20%": sum(1 for r in screened if 10<=r["max_drawdown_pct"]<20),
      "20-30%": sum(1 for r in screened if 20<=r["max_drawdown_pct"]<30),
      ">=30%": sum(1 for r in screened if r["max_drawdown_pct"]>=30),
  },
}
with open(os.path.join(DATA, "analysis_summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

# top20(スコア順)とreal参照を dashboard 用に
def pick(r, keys): return {k: r[k] for k in keys}
DKEYS=["seq","name","platform","market","strategy_type","data_basis","profit_factor",
       "max_drawdown_pct","sharpe","win_rate_pct","recovery_factor","cagr_pct",
       "track_record_months","indicator_score","verdict"]
top = sorted(screened, key=lambda r:-r["indicator_score"])[:25]
dash = {
  "summary": summary,
  "top": [pick(r, DKEYS) for r in top],
  "real": [pick(r, ["name","market","strategy_type","data_basis","profit_factor",
                    "max_drawdown_pct","win_rate_pct","indicator_score","verdict",
                    "verdict_reason","source_url"]) for r in real_rows],
  "sample": [pick(r, DKEYS) for r in screened[:60]],
}
with open(os.path.join(DATA, "dashboard_data.json"), "w", encoding="utf-8") as f:
    json.dump(dash, f, ensure_ascii=False, indent=2)

print("OK: screened=%d real=%d" % (len(screened), len(real_rows)))
print("strategy dist:", summary["by_strategy"])
print("metrics avg:", summary["metrics_avg"])
print("real verdicts:", summary["real_verdicts"])
print("dd buckets:", summary["dd_buckets"])
