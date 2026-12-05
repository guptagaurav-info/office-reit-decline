import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from ord.panel import weekly, basket, div_yield
from ord.pipeline import fit, X


def _inputs(px, ind="REIT-Office", sym="X", dv=1e6):
    dt = pd.bdate_range("2020-01-06", periods=len(px))
    d = pd.DataFrame({"symbol": sym, "industry": ind, "dt": dt, "close": px, "dv": dv})
    t = pd.DataFrame({"dt": dt, "y10": 0.04})
    return d, t


def test_total_return_includes_dividend_and_bond_carry():
    d, t = _inputs([50.0] * 100)
    dv = pd.DataFrame({"symbol": ["X"], "dt": [d.dt.iloc[7]], "div": [0.5]})
    w, bond = weekly(d, dv, t)
    r = w.set_index("wk").ret
    assert abs(r.iloc[1] - 0.01) < 1e-12
    assert abs(bond.dropna().iloc[0] - 0.04 / 52) < 1e-12


def test_liquidity_rank_uses_past_weeks_only_and_basket_size():
    a, t = _inputs([10 * 1.001 ** i for i in range(150)], sym="A")
    b, _ = _inputs([10.0] * 150, sym="B", dv=1.0)
    w, _ = weekly(pd.concat([a, b]), pd.DataFrame(columns=["symbol", "dt", "div"]), t)
    assert w.groupby("symbol").liq.apply(lambda s: s.iloc[:13].isna().all()).all()
    out = basket(w, ["REIT-Office"], 1).dropna()
    assert (out["size"] == 1).all() and (out["mean"] > 0).all()


def test_fit_recovers_known_alpha():
    rng = np.random.default_rng(0)
    f = pd.DataFrame({"SPY": rng.normal(0, 0.02, 600), "BOND": rng.normal(0, 0.01, 600)})
    y = 0.001 + 0.8 * f.SPY + 0.5 * f.BOND
    r = fit(y, f)
    assert abs(r["alpha_ann"] - 0.052) < 1e-9 and abs(r["SPY"] - 0.8) < 1e-9
