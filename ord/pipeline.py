"""Pre-registered tests: did remote work break office REITs, or was it rates? Writes reports/metrics.json and figures."""
import json, numpy as np, pandas as pd, statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ord.panel import daily, weekly, basket, factors, div_yield, OFFICE, OTHER

ERAS = {"A": ("2010-01-01", "2020-02-29"), "B": ("2020-03-01", "2021-12-31"), "C": ("2022-01-01", "2026-11-30")}
R_WIN = ("2023-11-01", "2026-11-30")
X = ["SPY", "BOND"]


def ts(idx):
    return idx.to_timestamp(how="start") + pd.Timedelta(days=4)  # Friday of the week


def fit(y, f, lags=4):
    d = f[X].copy(); d["y"] = y; d = d.dropna()
    m = sm.OLS(d.y, sm.add_constant(d[X])).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {"alpha_ann": float(m.params["const"] * 52), "t_alpha": float(m.tvalues["const"]),
            "SPY": float(m.params["SPY"]), "BOND": float(m.params["BOND"]),
            "t_SPY": float(m.tvalues["SPY"]), "t_BOND": float(m.tvalues["BOND"]), "n": int(len(d)), "r2": float(m.rsquared)}


def diff_alpha(y, f, mask_post, lags=4):
    """One regression with a post-period dummy and interactions; returns the post-minus-pre alpha difference."""
    d = f[X].copy(); d["y"] = y; d["post"] = mask_post.astype(float); d = d.dropna()
    Z = pd.DataFrame({"const": 1.0, "post": d.post}, index=d.index)
    for x in X:
        Z[x] = d[x]; Z[x + "_post"] = d[x] * d.post
    m = sm.OLS(d.y, Z).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {"diff_alpha_ann": float(m.params["post"] * 52), "t": float(m.tvalues["post"]), "n": int(len(d))}


def growth(r):
    g = (1 + r.fillna(0)).cumprod()
    return {"total": float(g.iloc[-1] - 1), "ann": float(g.iloc[-1] ** (52 / len(g)) - 1), "maxdd": float((g / g.cummax() - 1).min())}


def main():
    d, dv, t = daily(); w, bond = weekly(d, dv, t)
    f = factors(w, bond)
    O = basket(w, OFFICE, 20).rename(columns={"mean": "OFF", "size": "n_off"})
    Q = basket(w, OTHER, 50).rename(columns={"mean": "OTH", "size": "n_oth"})
    df = f.join(O, how="inner").join(Q, how="inner")
    T = ts(df.index)
    df = df[(T >= "2010-01-01") & (T <= "2026-11-30")]
    T = ts(df.index)
    df["SPR"] = df.OFF - df.OTH
    df["era"] = None
    for k, (a, b) in ERAS.items():
        df.loc[(T >= a) & (T <= b), "era"] = k
    df.to_csv("reports/weekly.csv")
    res = {"weeks": int(len(df)), "first_week": str(df.index[0]), "last_week": str(df.index[-1]),
           "names": {k: {"office": float(df[df.era == k].n_off.mean()), "other": float(df[df.era == k].n_oth.mean())} for k in ERAS}}
    for c in ["OFF", "OTH", "SPR"]:
        res[c] = {k: fit(df[df.era == k][c], df[df.era == k]) for k in ERAS}
        res[c]["full"] = fit(df[c], df)
        rw = df[(T >= R_WIN[0]) & (T <= R_WIN[1])]
        res[c]["R"] = fit(rw[c], rw)
        res[c]["post2020"] = fit(df[df.era.isin(["B", "C"])][c], df[df.era.isin(["B", "C"])])
    res["H1_test"] = diff_alpha(df.OFF, df, df.era.isin(["B", "C"]))
    res["H1_test_spread"] = diff_alpha(df.SPR, df, df.era.isin(["B", "C"]))
    for c in ["OFF", "OTH", "SPY"]:
        res.setdefault("growth", {})[c] = {k: growth(df[df.era == k][c]) for k in ERAS}
        res["growth"][c]["since_2020"] = growth(df[df.era.isin(["B", "C"])][c])
        res["growth"][c]["R"] = growth(df[(T >= R_WIN[0]) & (T <= R_WIN[1])][c])
    dy = pd.DataFrame({"office": div_yield(w, OFFICE, 20), "other": div_yield(w, OTHER, 50)})
    dy = dy[dy.index.isin(df.index)]
    res["div_yield"] = {"office_2019_end": float(dy.office[ts(dy.index) <= "2019-12-31"].iloc[-1]),
                        "other_2019_end": float(dy.other[ts(dy.index) <= "2019-12-31"].iloc[-1]),
                        "office_now": float(dy.office.dropna().iloc[-1]), "other_now": float(dy.other.dropna().iloc[-1])}
    # robustness: non-overlapping 4-week returns
    d4 = df[["OFF", "OTH", "SPR"] + X].dropna().copy(); d4["blk"] = np.arange(len(d4)) // 4
    agg = d4.groupby("blk").apply(lambda z: (1 + z).prod() - 1); agg.index = d4.index[::4][:len(agg)]
    e4 = df.era.reindex(agg.index)
    res["robust_4w"] = {k: {c: fit(agg[e4 == k][c], agg[e4 == k], lags=2) for c in ["SPR"]} for k in ["B", "C"]}
    for k in ["B", "C"]:
        for c in ["SPR"]:
            res["robust_4w"][k][c]["alpha_ann"] = res["robust_4w"][k][c]["alpha_ann"] / 4  # 13 four-week blocks a year
    S = res["SPR"]
    res["hypotheses"] = {"H1": res["H1_test"]["t"] < -2,
                         "H2": S["B"]["t_alpha"] < -2 and S["C"]["t_alpha"] < -2 and S["B"]["alpha_ann"] < 0 and S["C"]["alpha_ann"] < 0,
                         "H3": S["C"]["t_BOND"] > 2,
                         "H4": S["R"]["alpha_ann"] > 0 and S["R"]["t_alpha"] > 2}
    json.dump(res, open("reports/metrics.json", "w"), indent=1)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    g = (1 + df[["OFF", "OTH", "SPY"]].fillna(0)).cumprod(); g.index = T
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    for c, col, nm in [("SPY", "#0b2545", "S&P 500 (SPY)"), ("OTH", "#7a8b99", "Other equity REITs"), ("OFF", "#c9a227", "Office REITs")]:
        ax.plot(g.index, g[c], color=col, lw=2, label=nm)
    ax.set_yscale("log"); ax.axvline(pd.Timestamp("2020-03-01"), color="grey", ls="--", lw=0.8); ax.axvline(pd.Timestamp("2022-01-01"), color="grey", ls=":", lw=0.8)
    ax.set_ylabel("Growth of $1 since January 2010 (log scale)"); ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(2)); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    ax.set_title("Office REITs vs other REITs and the S&P 500, total return", loc="left", fontsize=10.5)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig("reports/figures/growth.png", dpi=180); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    lab = ["2010–Feb 2020", "Mar 2020–2021", "2022–Nov 2026", "Since Nov 2023"]; keys = ["A", "B", "C", "R"]
    v = [S[k]["alpha_ann"] * 100 for k in keys]; tt = [S[k]["t_alpha"] for k in keys]
    ax.bar(lab, v, color=["#7a8b99", "#c9a227", "#c9a227", "#0b2545"], width=0.55); ax.axhline(0, color="black", lw=0.6)
    for i, (vv, ti) in enumerate(zip(v, tt)): ax.text(i, vv / 2, f"{vv:+.1f}%\n(t {ti:.1f})", ha="center", va="center", fontsize=9.5, color="white", fontweight="bold")
    ax.set_ylabel("Office minus other REITs, alpha (% a year)")
    ax.set_title("Office vs other REITs after market and Treasury exposure, by period", loc="left", fontsize=10.5)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig("reports/figures/spread_alpha.png", dpi=180); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    lab2 = ["2010–Feb 2020", "Mar 2020–2021", "2022–Nov 2026", "Since Nov 2023"]; xx = np.arange(4); wd = 0.36
    for j, (c, col, nm) in enumerate([("OFF", "#c9a227", "Office REITs"), ("OTH", "#7a8b99", "Other equity REITs")]):
        vb = [res[c][k]["BOND"] for k in keys]
        ax.bar(xx + (j - 0.5) * wd, vb, wd, color=col, label=nm)
        for i, b in enumerate(vb): ax.text(xx[i] + (j - 0.5) * wd, b + (0.03 if b >= 0 else -0.1), f"{b:.2f}", ha="center", fontsize=8.5)
    ax.set_xticks(xx); ax.set_xticklabels(lab2); ax.axhline(0, color="black", lw=0.6)
    ax.set_ylim(-0.6, None); ax.set_ylabel("Beta to the 10-year Treasury return"); ax.legend(frameon=False)
    ax.set_title("Rate sensitivity: office REITs vs other REITs, by period", loc="left", fontsize=10.5)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig("reports/figures/bond_beta.png", dpi=180); plt.close(fig)
    print(json.dumps(res["hypotheses"]))


if __name__ == "__main__":
    main()
