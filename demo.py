"""Offsite Restore Model - DEMO / 站外還原模型 DEMO 版

用法 Usage:
    python3 demo.py 資料夾
    python3 demo.py my_folder

資料夾裡要有 / The folder needs:
    campaigns.csv  campaign, market, category, landing
    daily.csv      date, campaign, clicks, spend, amazon_clicks
    prices.csv     market, avg_price          (選填 optional)

算法（只有一步）/ What it does (one step only):
    每個活動：到 Amazon 的點出數 x 同資料夾 rates_demo.csv 的行情 / 100
    再加總到市場。
    For each campaign: amazon_clicks x benchmark from rates_demo.csv / 100,
    then add up by market.

Copyright (c) 2026 Kevin Cheng (Cheng Kai Wen). CC BY-NC 4.0.
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH_FILE = os.path.join(HERE, "rates_demo.csv")

CATEGORIES = ["search", "social", "video_display"]
LANDINGS = ["direct", "via_site"]

NEED = {
    "campaigns.csv": ["campaign", "market", "category", "landing"],
    "daily.csv": ["date", "campaign", "clicks", "spend", "amazon_clicks"],
    "prices.csv": ["market", "avg_price"],
}


class InputProblem(Exception):
    """資料有問題時用這個，訊息直接給人看。"""


def _read(folder, name, required=True):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        if required:
            raise InputProblem(
                f"找不到 {name}。請確認資料夾裡有這個檔，檔名要一模一樣（全小寫）。\n"
                f"Missing file: {name}"
            )
        return None
    try:
        df = pd.read_csv(path, encoding="utf-8-sig")
    except Exception as e:  # 檔案壞掉、不是 csv
        raise InputProblem(f"{name} 打不開，請確認它是 csv 檔。\nCannot read {name}: {e}")
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in NEED[name] if c not in df.columns]
    if missing:
        raise InputProblem(
            f"{name} 少了這些欄位：{', '.join(missing)}\n"
            f"這個檔需要的欄位是：{', '.join(NEED[name])}\n"
            f"{name} is missing column(s): {', '.join(missing)}"
        )
    if len(df) == 0:
        raise InputProblem(f"{name} 是空的，裡面沒有任何資料列。\n{name} has no rows.")
    return df


def _numbers(df, cols, name, allow_blank=()):
    for c in cols:
        raw = df[c]
        val = pd.to_numeric(raw.astype(str).str.replace(",", "", regex=False).str.strip()
                            .replace({"": None, "nan": None}), errors="coerce")
        bad = val.isna() & raw.notna() & (raw.astype(str).str.strip() != "")
        if bad.any():
            i = bad[bad].index[0]
            raise InputProblem(
                f"{name} 的 {c} 欄第 {i + 2} 列不是數字：「{raw[i]}」。請只填數字。\n"
                f"{name}, column {c}, row {i + 2} is not a number."
            )
        if c not in allow_blank and val.isna().any():
            i = val[val.isna()].index[0]
            raise InputProblem(
                f"{name} 的 {c} 欄第 {i + 2} 列是空的。沒有的話請填 0。\n"
                f"{name}, column {c}, row {i + 2} is blank."
            )
        if (val < 0).any():
            i = val[val < 0].index[0]
            raise InputProblem(
                f"{name} 的 {c} 欄第 {i + 2} 列是負數，這裡不能是負數。\n"
                f"{name}, column {c}, row {i + 2} is negative."
            )
        df[c] = val
    return df


def _clean_text(s):
    return s.astype(str).str.strip()


def read_inputs(folder):
    if not os.path.isdir(folder):
        raise InputProblem(f"找不到資料夾：{folder}\nFolder not found: {folder}")

    camps = _read(folder, "campaigns.csv")
    daily = _read(folder, "daily.csv")
    prices = _read(folder, "prices.csv", required=False)

    # campaigns.csv
    camps["campaign"] = _clean_text(camps["campaign"])
    camps["market"] = _clean_text(camps["market"]).str.upper()
    camps["category"] = _clean_text(camps["category"]).str.lower()
    camps["landing"] = _clean_text(camps["landing"]).str.lower()
    dup = camps["campaign"][camps["campaign"].duplicated()]
    if len(dup):
        raise InputProblem(
            f"campaigns.csv 裡有活動出現兩次以上：{', '.join(dup.unique()[:5])}\n"
            f"每個活動只能有一列。\nDuplicate campaign(s) in campaigns.csv."
        )
    bad = camps[~camps["category"].isin(CATEGORIES)]
    if len(bad):
        r = bad.iloc[0]
        raise InputProblem(
            f"campaigns.csv 的活動「{r['campaign']}」類別填成「{r['category']}」，這不是可以用的類別。\n"
            f"類別只能填這三種：search（搜尋廣告）、social（社群廣告）、video_display（影片廣告或展示型廣告）。\n"
            f"category must be one of: {', '.join(CATEGORIES)}"
        )
    bad = camps[~camps["landing"].isin(LANDINGS)]
    if len(bad):
        r = bad.iloc[0]
        raise InputProblem(
            f"campaigns.csv 的活動「{r['campaign']}」落地方式填成「{r['landing']}」，這不是可以用的值。\n"
            f"只能填：direct（廣告直接連到 Amazon）或 via_site（先到自己官網，再按按鈕去 Amazon）。\n"
            f"landing must be one of: {', '.join(LANDINGS)}"
        )

    # daily.csv
    daily["campaign"] = _clean_text(daily["campaign"])
    daily = _numbers(daily, ["clicks", "spend", "amazon_clicks"], "daily.csv", allow_blank=("amazon_clicks",))
    d = pd.to_datetime(daily["date"], errors="coerce")
    if d.isna().any():
        i = d[d.isna()].index[0]
        raise InputProblem(
            f"daily.csv 的 date 欄第 {i + 2} 列看不懂是哪一天：「{daily['date'][i]}」。請寫成 2026-01-31 這種格式。\n"
            f"daily.csv, row {i + 2}: date not readable (use YYYY-MM-DD)."
        )
    daily["date"] = d
    unknown = sorted(set(daily["campaign"]) - set(camps["campaign"]))
    if unknown:
        raise InputProblem(
            f"daily.csv 裡有活動不在 campaigns.csv 裡：{', '.join(unknown[:5])}\n"
            f"請在 campaigns.csv 補上這些活動的市場、類別、落地方式。\n"
            f"Campaign(s) in daily.csv not found in campaigns.csv."
        )
    daily = daily.merge(camps, on="campaign", how="left")
    blank = daily["amazon_clicks"].isna()
    if (blank & (daily["landing"] == "via_site")).any():
        r = daily[blank & (daily["landing"] == "via_site")].iloc[0]
        raise InputProblem(
            f"活動「{r['campaign']}」是先到官網再去 Amazon（via_site），但 daily.csv 的 amazon_clicks 是空的。\n"
            f"請填官網上「前往 Amazon」按鈕被點了幾次。\n"
            f"amazon_clicks is blank for a via_site campaign."
        )
    notes = []
    if blank.any():
        daily.loc[blank, "amazon_clicks"] = daily.loc[blank, "clicks"]
        notes.append(f"注意：有 {int(blank.sum())} 列直接連到 Amazon 的活動沒填 amazon_clicks，已改用 clicks。")

    # prices.csv（選填）
    if prices is not None:
        prices["market"] = _clean_text(prices["market"]).str.upper()
        prices = _numbers(prices, ["avg_price"], "prices.csv")
        if prices["market"].duplicated().any():
            raise InputProblem("prices.csv 裡同一個市場出現兩次以上，每個市場只能有一列。\nDuplicate market in prices.csv.")
        no_price = sorted(set(camps["market"]) - set(prices["market"]))
        if no_price:
            notes.append(f"注意：prices.csv 沒有這些市場的售價，銷售額、ROAS、ACOS 會空白：{', '.join(no_price)}")

    return camps, daily, prices, notes


def read_benchmarks(path=BENCH_FILE):
    if not os.path.exists(path):
        raise InputProblem(
            "找不到 rates_demo.csv。它要跟 demo.py 放在同一個資料夾。\n"
            "rates_demo.csv must sit next to demo.py."
        )
    b = pd.read_csv(path)
    return {(r.category, r.landing): float(r.units_per_100_amazon_clicks) for r in b.itertuples()}


def compute_market_totals(daily, bench, prices=None):
    """每個活動：到 Amazon 的點出 x 行情 / 100，再加總到市場。"""
    per_camp = daily.groupby(["campaign", "market", "category", "landing"], as_index=False)[
        ["clicks", "spend", "amazon_clicks"]].sum()
    per_camp["units"] = [
        a * bench[(c, l)] / 100.0
        for a, c, l in zip(per_camp["amazon_clicks"], per_camp["category"], per_camp["landing"])
    ]
    out = per_camp.groupby("market", as_index=False)[["clicks", "amazon_clicks", "spend", "units"]].sum()
    out["cpc"] = out["spend"] / out["clicks"].where(out["clicks"] > 0)
    out = out.rename(columns={"units": "est_units"})
    cols = ["market", "clicks", "amazon_clicks", "spend", "cpc", "est_units"]
    if prices is not None:
        out = out.merge(prices[["market", "avg_price"]], on="market", how="left")
        out["est_sales"] = out["est_units"] * out["avg_price"]
        out["roas"] = out["est_sales"] / out["spend"].where(out["spend"] > 0)
        out["acos_pct"] = out["spend"] / out["est_sales"].where(out["est_sales"] > 0) * 100
        cols += ["est_sales", "roas", "acos_pct"]
    return out[cols].sort_values("market").reset_index(drop=True)


def _show(df, period):
    print()
    print("站外還原模型 DEMO 版｜市場合計（只有起跳值，沒有做任何修正）")
    print("Offsite Restore Model DEMO | market totals (starting estimate only, no adjustments)")
    print(f"期間 Period: {period}")
    print()
    show = df.copy()
    fmt = {"clicks": "{:,.0f}", "amazon_clicks": "{:,.0f}", "spend": "{:,.2f}", "cpc": "{:,.2f}",
           "est_units": "{:,.1f}", "est_sales": "{:,.2f}", "roas": "{:,.2f}", "acos_pct": "{:,.1f}%"}
    for c, f in fmt.items():
        if c in show:
            show[c] = [("" if pd.isna(v) else f.format(v)) for v in show[c]]
    print(show.to_string(index=False))
    print()
    print("est_units＝估計件數：點擊後 14 天內在 Amazon 買的件數（含同品牌其他商品）。花費和售價要用同一種幣別。")
    print("est_units = estimated units bought on Amazon within 14 days of a click (incl. same-brand products).")


def main(argv):
    if len(argv) < 2:
        print("用法：python3 demo.py 資料夾\nUsage: python3 demo.py <folder>")
        return 2
    folder = argv[1]
    try:
        bench = read_benchmarks()
        camps, daily, prices, notes = read_inputs(folder)
    except InputProblem as e:
        print("\n資料有問題，沒辦法算 / Input problem:\n")
        print(str(e))
        return 1
    result = compute_market_totals(daily, bench, prices)
    period = f"{daily['date'].min().date()} ~ {daily['date'].max().date()}"
    _show(result, period)
    for n in notes:
        print(n)
    out_path = os.path.join(folder, "result.csv")
    result.round(4).to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n已寫入 Saved: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
