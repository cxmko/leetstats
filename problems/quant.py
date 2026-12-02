SECTION = "quant"

PROBLEMS = [
dict(
    id="qt-001",
    title="Simple and log returns",
    difficulty="Easy",
    tags=["returns"],
    signature="def solve(close: pd.Series) -> pd.DataFrame:",
    statement="""
From the daily closing prices `close` (indexed by date), return a DataFrame with the same index and columns `simple` (`P_t / P_{t-1} - 1`) and `log` (`ln(P_t / P_{t-1})`). The first day is NaN in both.
""",
    setup="""
def make(seed, n):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2024-01-01", periods=n, name="date")
    return {"close": pd.Series(np.round(50 * np.cumprod(1 + rng.normal(0, 0.02, n)), 2), index=idx, name="close")}

EXAMPLE = lambda: make(0, 5)
""",
    tests="""
TESTS = [
    lambda: make(1, 40),
    lambda: make(2, 2500),
    Test(lambda: make(3, 1), "single day"),
]
""",
    hint1="`close.pct_change()` for simple returns, `np.log(close).diff()` for log returns.",
    hint2="pd.DataFrame({'simple': close.pct_change(), 'log': np.log(close).diff()})",
    solution="""
def solve(close):
    return pd.DataFrame({"simple": close.pct_change(), "log": np.log(close).diff()})
""",
    explanation="""
Log returns add over time (`sum(log r) = log(P_T / P_0)`), which makes them convenient for aggregation and modelling; simple returns aggregate across **assets** (portfolio return = weighted sum). They're close for small moves and diverge for large ones. Convert with `log = np.log1p(simple)`.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.pct_change.html",
          "https://numpy.org/doc/stable/reference/generated/numpy.log1p.html"],
    wrong_solutions=[
        dict(code="def solve(close):\n    return pd.DataFrame({'simple': close.pct_change(), 'log': np.log(close.pct_change())})", why="log of the simple return"),
        dict(code="def solve(close):\n    return pd.DataFrame({'simple': close.diff(), 'log': np.log(close).diff()})", why="price change, not return"),
    ],
),
dict(
    id="qt-002",
    title="Compound daily returns into monthly returns",
    difficulty="Medium",
    tags=["returns"],
    signature="def solve(returns: pd.Series) -> pd.Series:",
    statement="""
`returns` holds daily **simple** returns of one asset (e.g. `0.01` = +1%), indexed by trading date (a `DatetimeIndex`). Some days may be missing.

Return the monthly simple returns obtained by compounding the daily returns within each calendar month, indexed by **month-end** dates (one entry per calendar month from the first to the last month in the data).
""",
    setup="""
def make(seed, n_days, start="2023-01-02", drop=0.0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n_days, name="date")
    r = pd.Series(rng.normal(0.0005, 0.02, n_days), index=idx, name="ret")
    if drop:
        r = r[rng.random(n_days) >= drop]
    return {"returns": r}

EXAMPLE = lambda: make(0, 45)
""",
    tests="""
TESTS = [
    lambda: make(1, 130),
    lambda: make(2, 520, start="2020-03-16", drop=0.05),
    Test(lambda: make(3, 3, start="2024-02-28"), "spans a month boundary"),
]
""",
    hint1="`(1 + returns).resample('ME').prod() - 1`.",
    hint2="(1 + returns).resample('ME').prod() - 1",
    solution="""
def solve(returns):
    return (1 + returns).resample("ME").prod() - 1
""",
    explanation="""
Simple returns compound multiplicatively: (1 + r1)(1 + r2)... - 1. Summing them is only an approximation, and it gets worse with volatility. (Log returns are the ones you can sum.) `'ME'` is the month-end alias in pandas >= 2.2; older code used `'M'`, which is deprecated.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.resample.html",
          "https://pandas.pydata.org/docs/user_guide/timeseries.html#offset-aliases"],
    wrong_solutions=[
        dict(code="def solve(returns):\n    return returns.resample('ME').sum()", why="summing simple returns"),
        dict(code="def solve(returns):\n    return returns.resample('ME').mean() * 21", why="mean times 21"),
        dict(code="def solve(returns):\n    return (1 + returns).resample('MS').prod() - 1", why="month-start labels"),
    ],
),
dict(
    id="qt-003",
    title="Annualized rolling volatility",
    difficulty="Medium",
    tags=["risk"],
    signature="def solve(prices_wide: pd.DataFrame, window: int) -> pd.DataFrame:",
    statement="""
`prices_wide` holds daily closes, one column per ticker, indexed by date. For every ticker, compute daily simple returns, then their rolling standard deviation over `window` days (a full window of returns is required), **annualized** assuming 252 trading days. Return a DataFrame of the same shape.
""",
    setup="""
EXAMPLE = lambda: {"prices_wide": D.prices_wide(seed=0, n_days=30, n_tickers=3), "window": 20}
""",
    tests="""
TESTS = [
    lambda: {"prices_wide": D.prices_wide(seed=1, n_days=100, n_tickers=5), "window": 21},
    lambda: {"prices_wide": D.prices_wide(seed=2, n_days=750, n_tickers=20), "window": 63},
    Test(lambda: {"prices_wide": D.prices_wide(seed=3, n_days=10, n_tickers=2), "window": 20}, "shorter than the window"),
]
""",
    hint1="`prices_wide.pct_change().rolling(window).std() * np.sqrt(252)`: volatility scales with the square root of time.",
    hint2="prices_wide.pct_change().rolling(window).std() * np.sqrt(252)",
    solution="""
def solve(prices_wide, window):
    return prices_wide.pct_change().rolling(window).std() * np.sqrt(252)
""",
    explanation="""
For roughly independent daily returns, variance grows linearly with time, so volatility grows with the **square root**: annualized vol = daily std x sqrt(252), while annualized mean = daily mean x 252. Rolling operations on a wide frame run per column, so tickers don't mix. The std of *prices* is meaningless as risk.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rolling.html"],
    wrong_solutions=[
        dict(code="def solve(prices_wide, window):\n    return prices_wide.pct_change().rolling(window).std() * 252", why="annualized with 252, not sqrt(252)"),
        dict(code="def solve(prices_wide, window):\n    return prices_wide.rolling(window).std() * np.sqrt(252)", why="std of prices"),
    ],
),
dict(
    id="qt-004",
    title="Annualized Sharpe ratio",
    difficulty="Easy",
    allow_in_statement=["mean", "std", "sqrt"],
    tags=["performance"],
    signature="def solve(daily: pd.Series, rf_annual: float) -> float:",
    statement="""
`daily` holds a strategy's daily simple returns and `rf_annual` the annual risk-free rate (e.g. `0.03`). With 252 trading days, compute daily excess returns `daily - rf_annual / 252` and return the annualized Sharpe ratio `mean(excess) / std(excess) * sqrt(252)`, using the sample standard deviation (`ddof=1`).
""",
    setup="""
def make(seed, n, mu=0.0006, sigma=0.01):
    rng = np.random.default_rng(seed)
    return {"daily": pd.Series(rng.normal(mu, sigma, n), index=pd.bdate_range("2022-01-03", periods=n)), "rf_annual": 0.03}

EXAMPLE = lambda: make(0, 60)
""",
    tests="""
TESTS = [
    lambda: make(1, 252),
    lambda: make(2, 2520, mu=0.0002),
    Test(lambda: {**make(3, 100), "rf_annual": 0.0}, "zero risk-free rate"),
]
""",
    hint1="Subtract `rf_annual / 252`, then `excess.mean() / excess.std() * np.sqrt(252)` (pandas `std` is ddof=1).",
    hint2="excess = daily - rf_annual / 252\nexcess.mean() / excess.std() * np.sqrt(252)",
    solution="""
def solve(daily, rf_annual):
    excess = daily - rf_annual / 252
    return float(excess.mean() / excess.std() * np.sqrt(252))
""",
    explanation="""
Mean scales with time and volatility with its square root, so the Sharpe ratio scales with **sqrt(periods per year)**: sqrt(252) for daily, sqrt(12) for monthly data. Mixing up 252 and sqrt(252), or forgetting the risk-free rate, are the classic errors. A single Sharpe estimate is noisy (standard error about sqrt(1/years)).
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.std.html"],
    wrong_solutions=[
        dict(code="def solve(daily, rf_annual):\n    return float(daily.mean() / daily.std() * np.sqrt(252))", why="risk-free rate ignored"),
        dict(code="def solve(daily, rf_annual):\n    excess = daily - rf_annual / 252\n    return float(excess.mean() / excess.std() * 252)", why="times 252"),
    ],
),
dict(
    id="qt-005",
    title="Maximum drawdown with its peak and trough dates",
    difficulty="Medium",
    tags=["risk", "performance"],
    signature="def solve(returns: pd.Series) -> tuple:",
    statement="""
From daily simple `returns` (indexed by date), build the wealth curve W (W on day t is the product of `1 + r` over days 1..t) and the drawdown: W divided by the highest W reached so far (from the first day up to t), minus 1.

Return `(max_drawdown, peak_date, trough_date)`: the most negative drawdown (a float <= 0), the date of the peak it falls from, and the date it bottoms out.
""",
    setup="""
def make(seed, n, mu=0.0003):
    rng = np.random.default_rng(seed)
    return {"returns": pd.Series(rng.normal(mu, 0.015, n), index=pd.bdate_range("2021-01-04", periods=n, name="date"))}

EXAMPLE = lambda: make(0, 120)
""",
    tests="""
TESTS = [
    lambda: make(1, 500),
    lambda: make(2, 2500, mu=0.0006),
    Test(lambda: {"returns": pd.Series([0.1, -0.05, -0.05, 0.2], index=pd.bdate_range("2024-01-01", periods=4))}, "hand-checkable"),
]
""",
    hint1="`wealth = (1 + r).cumprod()`, `dd = wealth / wealth.cummax() - 1`; the trough is `dd.idxmin()` and the peak is `wealth[:trough].idxmax()`.",
    hint2="wealth = (1 + returns).cumprod()\ndd = wealth / wealth.cummax() - 1\ntrough = dd.idxmin()\ndd.min(), wealth[:trough].idxmax(), trough",
    solution="""
def solve(returns):
    wealth = (1 + returns).cumprod()
    dd = wealth / wealth.cummax() - 1
    trough = dd.idxmin()
    return float(dd.min()), wealth[:trough].idxmax(), trough
""",
    explanation="""
Drawdown is measured from the **running** maximum (the best level seen so far), never from the overall maximum, which lies in the future. Compound with `cumprod`, not `cumsum`, for simple returns. Max drawdown and its duration (trough to recovery) are the risk numbers investors ask about first.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.cummax.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.Series.idxmin.html"],
    wrong_solutions=[
        dict(code="""
def solve(returns):
    wealth = 1 + returns.cumsum()
    dd = wealth / wealth.cummax() - 1
    trough = dd.idxmin()
    return float(dd.min()), wealth[:trough].idxmax(), trough
""", why="summed returns"),
        dict(code="""
def solve(returns):
    wealth = (1 + returns).cumprod()
    dd = wealth / wealth.max() - 1
    trough = dd.idxmin()
    return float(dd.min()), wealth.idxmax(), trough
""", why="global maximum (lookahead)"),
    ],
),
dict(
    id="qt-006",
    title="Alpha and beta to the market",
    difficulty="Medium",
    tags=["risk", "performance"],
    signature="def solve(stock: pd.Series, market: pd.Series) -> tuple:",
    statement="""
`stock` and `market` are daily simple returns on the same dates. Estimate the regression `stock = alpha + beta * market + noise` by ordinary least squares and return `(alpha, beta)` (alpha in daily units).
""",
    setup="""
def make(seed, n, beta=1.2):
    s, m = D.market_returns(seed=seed, n_days=n, beta=beta)
    return {"stock": s, "market": m}

EXAMPLE = lambda: make(0, 60)
""",
    tests="""
TESTS = [
    lambda: make(1, 250, beta=0.6),
    lambda: make(2, 2500, beta=1.5),
    Test(lambda: make(3, 10, beta=1.0), "ten days"),
]
""",
    compare=dict(rtol=1e-7, atol=1e-10),
    hint1="Beta is `cov(stock, market) / var(market)` (same ddof on both!), alpha is `mean(stock) - beta * mean(market)`; or `np.polyfit(market, stock, 1)` returns `[beta, alpha]`.",
    hint2="beta, alpha = np.polyfit(market, stock, 1)",
    solution="""
def solve(stock, market):
    beta, alpha = np.polyfit(market, stock, 1)
    return float(alpha), float(beta)
""",
    explanation="""
The OLS slope equals `cov(s, m) / var(m)`. A classic bug is `np.cov` (ddof=1) divided by `np.var` (ddof=0), which inflates beta by n/(n-1). Beta is not correlation: `beta = corr * sd(stock) / sd(market)`. For inference (t-stats, HAC errors) use statsmodels.
""",
    docs=["https://numpy.org/doc/stable/reference/generated/numpy.polyfit.html",
          "https://numpy.org/doc/stable/reference/generated/numpy.cov.html"],
    wrong_solutions=[
        dict(code="def solve(stock, market):\n    beta = np.cov(stock, market)[0, 1] / np.var(market)\n    return float(stock.mean() - beta * market.mean()), float(beta)", why="ddof mismatch"),
        dict(code="def solve(stock, market):\n    beta = stock.corr(market)\n    return float(stock.mean() - beta * market.mean()), float(beta)", why="correlation is not beta"),
    ],
),
dict(
    id="qt-007",
    title="Cross-sectional z-score per date",
    difficulty="Medium",
    tags=["cross-sectional"],
    signature="def solve(panel: pd.DataFrame) -> pd.Series:",
    statement="""
`panel` is a monthly cross-section (`date, ticker, momentum, value, size, fwd_ret`). For each **date**, standardize `momentum` across tickers: `(x - mean) / std` with the date's mean and sample std (`ddof=1`), ignoring NaNs (which stay NaN). Return a Series aligned to `panel`.
""",
    setup="""
EXAMPLE = lambda: {"panel": D.factor_panel(seed=0, n_dates=2, n_tickers=6)}
""",
    tests="""
TESTS = [
    lambda: {"panel": D.factor_panel(seed=1, n_dates=12, n_tickers=40)},
    lambda: {"panel": D.factor_panel(seed=2, n_dates=60, n_tickers=200)},
    Test(lambda: {"panel": D.factor_panel(seed=3, n_dates=1, n_tickers=5)}, "one date"),
]
""",
    hint1="`groupby('date')['momentum'].transform(lambda s: (s - s.mean()) / s.std())`.",
    hint2="g = panel.groupby('date')['momentum']\n(panel['momentum'] - g.transform('mean')) / g.transform('std')",
    solution="""
def solve(panel):
    g = panel.groupby("date")["momentum"]
    return (panel["momentum"] - g.transform("mean")) / g.transform("std")
""",
    explanation="""
Cross-sectional normalization compares stocks **with each other on the same date**, removing market-wide shifts in the signal's level and scale over time. A z-score over the whole panel mixes dates and leaks future information into early dates. Built-in `transform('mean')` / `('std')` are faster than a Python lambda.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.api.typing.SeriesGroupBy.transform.html"],
    wrong_solutions=[
        dict(code="def solve(panel):\n    m = panel['momentum']\n    return (m - m.mean()) / m.std()", why="pooled over all dates"),
        dict(code="def solve(panel):\n    g = panel.groupby('ticker')['momentum']\n    return (panel['momentum'] - g.transform('mean')) / g.transform('std')", why="per ticker (time series)"),
    ],
),
dict(
    id="qt-008",
    title="Winsorize a signal per date",
    difficulty="Hard",
    tags=["cross-sectional"],
    signature="def solve(panel: pd.DataFrame) -> pd.Series:",
    statement="""
`momentum` has fat-tailed outliers. For each **date**, clip `momentum` to that date's 5th and 95th percentiles (pandas' default linear interpolation, NaNs ignored and kept). Return a Series aligned to `panel`.
""",
    setup="""
EXAMPLE = lambda: {"panel": D.factor_panel(seed=0, n_dates=2, n_tickers=10)}
""",
    tests="""
TESTS = [
    lambda: {"panel": D.factor_panel(seed=1, n_dates=12, n_tickers=50)},
    lambda: {"panel": D.factor_panel(seed=2, n_dates=60, n_tickers=200)},
    Test(lambda: {"panel": D.factor_panel(seed=3, n_dates=1, n_tickers=4)}, "one date"),
]
""",
    hint1="Per-row bounds with `groupby('date')['momentum'].transform('quantile', 0.05)` (and 0.95), then `Series.clip(lower=lo, upper=hi)`.",
    hint2="g = panel.groupby('date')['momentum']\npanel['momentum'].clip(g.transform('quantile', 0.05), g.transform('quantile', 0.95))",
    solution="""
def solve(panel):
    g = panel.groupby("date")["momentum"]
    return panel["momentum"].clip(g.transform("quantile", 0.05), g.transform("quantile", 0.95))
""",
    explanation="""
Winsorizing caps extremes instead of dropping rows, which keeps the cross-section complete. Do it **per date**: a global cutoff would clip calm months too little and volatile months too much, and it uses future data. `clip` accepts Series bounds aligned on the index.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.clip.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.api.typing.SeriesGroupBy.quantile.html"],
    wrong_solutions=[
        dict(code="def solve(panel):\n    m = panel['momentum']\n    return m.clip(m.quantile(0.05), m.quantile(0.95))", why="global cutoffs"),
        dict(code="def solve(panel):\n    g = panel.groupby('date')['momentum']\n    return panel['momentum'].clip(g.transform('quantile', 0.01), g.transform('quantile', 0.99))", why="1st/99th percentiles"),
    ],
),
dict(
    id="qt-009",
    title="Forward-return labels and a lagged feature, no lookahead",
    difficulty="Hard",
    tags=["labels & lookahead"],
    signature="def solve(prices: pd.DataFrame, h: int) -> pd.DataFrame:",
    statement="""
`prices` is a long daily panel (`date, ticker, close, volume`) sorted by (`date`, `ticker`). Return a DataFrame aligned to `prices` with two columns, computed **within each ticker**:

* `fwd_ret`: the label, `close` `h` trading days **ahead** divided by today's close, minus 1 (NaN for each ticker's last `h` dates);
* `mom_20`: a feature, today's close divided by the close **20** trading days earlier, minus 1 (NaN for the first 20 dates). It may only use past data.
""",
    setup="""
EXAMPLE = lambda: {"prices": D.prices(seed=0, n_days=25, n_tickers=2), "h": 5}
""",
    tests="""
TESTS = [
    lambda: {"prices": D.prices(seed=1, n_days=60, n_tickers=4), "h": 1},
    lambda: {"prices": D.prices(seed=2, n_days=500, n_tickers=20), "h": 20},
    Test(lambda: {"prices": D.prices(seed=3, n_days=15, n_tickers=3), "h": 5}, "short history"),
]
""",
    hint1="Group by ticker and shift: `g.shift(-h)` looks ahead (labels only), `g.shift(20)` looks back (features).",
    hint2="g = prices.groupby('ticker')['close']\npd.DataFrame({'fwd_ret': g.shift(-h) / prices['close'] - 1, 'mom_20': prices['close'] / g.shift(20) - 1})",
    solution="""
def solve(prices, h):
    g = prices.groupby("ticker")["close"]
    return pd.DataFrame({"fwd_ret": g.shift(-h) / prices["close"] - 1,
                         "mom_20": prices["close"] / g.shift(20) - 1})
""",
    explanation="""
Negative shifts are fine for the **label**, which is what you want to predict, and fatal in a **feature**. Shifting without `groupby` in a long panel pulls in another ticker's price. When labels span `h` days, consecutive labels overlap: leave a gap of `h` periods between train and test (purging/embargo).
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.shift.html"],
    wrong_solutions=[
        dict(code="""
def solve(prices, h):
    c = prices["close"]
    return pd.DataFrame({"fwd_ret": c.shift(-h) / c - 1, "mom_20": c / c.shift(20) - 1})
""", why="shifts across tickers"),
        dict(code="""
def solve(prices, h):
    g = prices.groupby("ticker")["close"]
    return pd.DataFrame({"fwd_ret": g.shift(-h) / prices["close"] - 1, "mom_20": g.shift(-20) / prices["close"] - 1})
""", why="feature uses the future"),
    ],
),
dict(
    id="qt-010",
    title="Rank IC per date",
    difficulty="Medium",
    tags=["signal evaluation"],
    signature="def solve(panel: pd.DataFrame) -> pd.Series:",
    statement="""
For each date, compute the **Spearman rank correlation** between `momentum` and `fwd_ret` across tickers (pairs with a NaN are ignored). Return the Series of these information coefficients (ICs) indexed by date.
""",
    setup="""
EXAMPLE = lambda: {"panel": D.factor_panel(seed=0, n_dates=4, n_tickers=20)}
""",
    tests="""
TESTS = [
    lambda: {"panel": D.factor_panel(seed=1, n_dates=12, n_tickers=60)},
    lambda: {"panel": D.factor_panel(seed=2, n_dates=60, n_tickers=200, ic=0.15)},
    Test(lambda: {"panel": D.factor_panel(seed=3, n_dates=2, n_tickers=8)}, "few tickers"),
]
""",
    compare=dict(rtol=1e-7, atol=1e-10),
    hint1="`panel.groupby('date')[['momentum', 'fwd_ret']].apply(lambda g: g['momentum'].corr(g['fwd_ret'], method='spearman'))`.",
    hint2="panel.groupby('date')[['momentum', 'fwd_ret']].apply(\n    lambda g: g['momentum'].corr(g['fwd_ret'], method='spearman'))",
    solution="""
def solve(panel):
    return panel.groupby("date")[["momentum", "fwd_ret"]].apply(
        lambda g: g["momentum"].corr(g["fwd_ret"], method="spearman"))
""",
    explanation="""
The rank IC measures whether the signal **orders** next period's returns correctly, robust to outliers and to the signal's scale. Summarize with the mean IC, its t-stat (`mean / std * sqrt(n_dates)`) and the hit rate. Select the columns before `apply` so pandas doesn't pass the grouping column into your function.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.corr.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.apply.html"],
    wrong_solutions=[
        dict(code="def solve(panel):\n    return panel.groupby('date')[['momentum', 'fwd_ret']].apply(lambda g: g['momentum'].corr(g['fwd_ret']))", why="Pearson"),
        dict(code="def solve(panel):\n    ic = panel['momentum'].corr(panel['fwd_ret'], method='spearman')\n    return pd.Series(ic, index=panel['date'].unique())", why="pooled correlation"),
    ],
),
dict(
    id="qt-011",
    title="Decile long-short spread",
    difficulty="Hard",
    tags=["signal evaluation", "portfolio construction"],
    signature="def solve(panel: pd.DataFrame) -> pd.Series:",
    statement="""
Each date, sort tickers into **deciles** of `momentum` (1 = lowest, 10 = highest; use sample quantiles of that date, ignoring NaN momentum), compute the equal-weighted mean `fwd_ret` of each decile, and return the per-date **long-short spread** `decile 10 - decile 1` as a Series indexed by date.
""",
    setup="""
EXAMPLE = lambda: {"panel": D.factor_panel(seed=0, n_dates=3, n_tickers=40)}
""",
    tests="""
TESTS = [
    lambda: {"panel": D.factor_panel(seed=1, n_dates=12, n_tickers=60)},
    lambda: {"panel": D.factor_panel(seed=2, n_dates=60, n_tickers=300, ic=0.2)},
    Test(lambda: {"panel": D.factor_panel(seed=3, n_dates=1, n_tickers=30)}, "one date"),
]
""",
    hint1="Per-date deciles with `groupby('date')['momentum'].transform(lambda s: pd.qcut(s, 10, labels=False)) + 1`; then mean `fwd_ret` by (date, decile), `unstack()`, and subtract column 1 from column 10.",
    hint2="dec = panel.groupby('date')['momentum'].transform(lambda s: pd.qcut(s, 10, labels=False)) + 1\nm = panel.groupby(['date', dec])['fwd_ret'].mean().unstack()\nm[10] - m[1]",
    solution="""
def solve(panel):
    dec = panel.groupby("date")["momentum"].transform(lambda s: pd.qcut(s, 10, labels=False)) + 1
    m = panel.groupby([panel["date"], dec.rename("decile")])["fwd_ret"].mean().unstack()
    return m[10] - m[1]
""",
    explanation="""
Quantile portfolios are formed **within each date**: deciles over the whole panel would put entire volatile months into the extreme buckets. The top-minus-bottom spread is a rough, market-neutral portfolio return; its mean, t-stat and monotonicity across deciles tell you whether the signal works. Costs and turnover come next.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.qcut.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.api.typing.SeriesGroupBy.transform.html"],
    wrong_solutions=[
        dict(code="""
def solve(panel):
    dec = pd.qcut(panel["momentum"], 10, labels=False) + 1
    m = panel.groupby([panel["date"], dec.rename("decile")])["fwd_ret"].mean().unstack()
    return m[10] - m[1]
""", why="pooled deciles"),
        dict(code="""
def solve(panel):
    dec = panel.groupby("date")["momentum"].transform(lambda s: pd.qcut(s, 10, labels=False)) + 1
    m = panel.groupby([panel["date"], dec.rename("decile")])["fwd_ret"].mean().unstack()
    return m[1] - m[10]
""", why="short-long"),
    ],
),
dict(
    id="qt-012",
    title="Walk-forward splits with an embargo",
    difficulty="Medium",
    tags=["validation"],
    signature="def solve(dates: pd.DatetimeIndex, window: int, gap: int) -> list:",
    statement="""
`dates` are sorted monthly rebalancing dates. Build **rolling** walk-forward splits: for each test date `dates[i]`, train on the `window` dates that end `gap` dates **before** it, i.e. `dates[i - gap - window : i - gap]` (the `gap` dates in between are an embargo, because labels look ahead). Use every test date for which a full window exists, in order.

Return a list of `(train_dates, test_date)` pairs, where `train_dates` is a `DatetimeIndex`.
""",
    setup="""
def make(n, window, gap, start="2015-01-31"):
    return {"dates": pd.date_range(start, periods=n, freq="ME"), "window": window, "gap": gap}

EXAMPLE = lambda: make(8, 3, 1)
""",
    tests="""
TESTS = [
    lambda: make(24, 12, 1),
    lambda: make(120, 36, 3),
    Test(lambda: make(5, 4, 1), "too short: no split"),
    Test(lambda: make(10, 2, 0), "no embargo"),
]
""",
    hint1="Loop `for i in range(window + gap, len(dates))` and slice `dates[i - gap - window : i - gap]`.",
    hint2="[(dates[i - gap - window:i - gap], dates[i]) for i in range(window + gap, len(dates))]",
    solution="""
def solve(dates, window, gap):
    return [(dates[i - gap - window:i - gap], dates[i]) for i in range(window + gap, len(dates))]
""",
    explanation="""
Walk-forward validation retrains as time moves on and only ever tests on the future, mimicking live trading. A **rolling** window adapts to regime changes; an expanding one uses more data. The embargo stops overlapping labels (a 1-month forward return straddles the boundary) from leaking test information into training.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.date_range.html",
          "https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html"],
    wrong_solutions=[
        dict(code="def solve(dates, window, gap):\n    return [(dates[:i - gap], dates[i]) for i in range(window + gap, len(dates))]", why="expanding window"),
        dict(code="def solve(dates, window, gap):\n    return [(dates[i - window:i], dates[i]) for i in range(window, len(dates))]", why="no embargo"),
    ],
),
dict(
    id="qt-013",
    title="Flag impossible OHLC bars",
    difficulty="Easy",
    tags=["data quality"],
    signature="def solve(bars: pd.DataFrame) -> pd.Series:",
    statement="""
A vendor's daily bars have columns `date, ticker, open, high, low, close, volume`. A bar is **valid** when:

- `low` ≤ `open` ≤ `high` and `low` ≤ `close` ≤ `high` (a flat bar with all four prices equal is fine);
- all four prices are strictly positive;
- the volume is non-negative;
- none of these values is missing.

Return a boolean Series aligned with `bars.index`: True for **invalid** bars.
""",
    setup="""
def make(seed, n_days=30, n_tickers=4, n_bad=6):
    rng = np.random.default_rng(seed + 300)
    px = D.prices(seed=seed, n_days=n_days, n_tickers=n_tickers)
    prev = px.groupby("ticker")["close"].shift().fillna(px["close"])
    op = (prev * (1 + rng.normal(0, 0.004, len(px)))).round(2)
    hi = (np.maximum(op, px["close"]) * (1 + rng.uniform(0, 0.01, len(px)))).round(2)
    lo = (np.minimum(op, px["close"]) * (1 - rng.uniform(0, 0.01, len(px)))).round(2)
    bars = pd.DataFrame({"date": px["date"], "ticker": px["ticker"], "open": op, "high": hi,
                         "low": lo, "close": px["close"], "volume": px["volume"]})
    bad = rng.choice(len(bars), size=n_bad, replace=False)
    for i, j in enumerate(bad):
        kind = i % 6
        if kind == 0:
            bars.loc[j, "high"] = round(bars.loc[j, "close"] * 0.99, 2)      # high below close
        elif kind == 1:
            bars.loc[j, "low"] = round(bars.loc[j, "open"] * 1.01, 2)        # low above open
        elif kind == 2:
            bars.loc[j, "volume"] = -bars.loc[j, "volume"]                   # negative volume
        elif kind == 3:
            bars.loc[j, "open"] = 0.0                                        # zero price
        elif kind == 4:
            bars.loc[j, ["low", "high"]] = [bars.loc[j, "high"], bars.loc[j, "low"]]   # swapped
        else:
            bars.loc[j, "close"] = np.nan                                    # missing close
    flat = [k for k in range(len(bars)) if k not in set(bad.tolist())][0]
    c = bars.loc[flat, "close"]
    bars.loc[flat, ["open", "high", "low"]] = [c, c, c]                      # valid flat bar
    return {"bars": bars}

EXAMPLE = lambda: make(0, n_days=10)
""",
    tests="""
TESTS = [
    lambda: make(1, n_days=60, n_tickers=6, n_bad=12),
    Test(lambda: make(2, n_days=30, n_tickers=3, n_bad=0), "all bars valid, including a flat one"),
    Test(lambda: make(3, n_days=20, n_tickers=4, n_bad=6), "one bar has a missing close"),
]
""",
    hint1="Bound with `bars[['open', 'close']].min(axis=1)` and `.max(axis=1)`, write the **valid** mask with `&`, then flip it with `~`.",
    hint2="""
lo, hi = bars[['open', 'close']].min(axis=1), bars[['open', 'close']].max(axis=1)
ok = (bars['low'] <= lo) & (bars['high'] >= hi) & (bars[['open', 'high', 'low', 'close']] > 0).all(axis=1) & (bars['volume'] >= 0)
~ok
""",
    solution="""
def solve(bars):
    lo = bars[["open", "close"]].min(axis=1)
    hi = bars[["open", "close"]].max(axis=1)
    ok = ((bars["low"] <= lo) & (bars["high"] >= hi)
          & (bars[["open", "high", "low", "close"]] > 0).all(axis=1) & (bars["volume"] >= 0))
    return ~ok
""",
    explanation="""
Every comparison with NaN is False, so a mask of *invalid* conditions joined with `|` silently lets rows with missing values through; writing the *valid* condition and negating it flags them. `low ≤ min(open, close)` and `high ≥ max(open, close)` already imply `low ≤ high`. Combine masks with `&`, `|`, `~` and parentheses, never `and`/`or`.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.min.html",
          "https://pandas.pydata.org/docs/user_guide/indexing.html#boolean-indexing"],
    wrong_solutions=[
        dict(code="""
def solve(bars):
    lo = bars[["open", "close"]].min(axis=1)
    hi = bars[["open", "close"]].max(axis=1)
    return ((bars["low"] > lo) | (bars["high"] < hi)
            | (bars[["open", "high", "low", "close"]] <= 0).any(axis=1) | (bars["volume"] < 0))
""", why="ORs the invalid conditions: rows with a missing close slip through"),
        dict(code="""
def solve(bars):
    lo = bars[["open", "close"]].min(axis=1)
    hi = bars[["open", "close"]].max(axis=1)
    ok = ((bars["low"] < lo) & (bars["high"] > hi)
          & (bars[["open", "high", "low", "close"]] > 0).all(axis=1) & (bars["volume"] >= 0))
    return ~ok
""", why="strict inequalities reject valid flat bars"),
        dict(code="""
def solve(bars):
    lo = bars[["open", "close"]].min(axis=1)
    hi = bars[["open", "close"]].max(axis=1)
    ok = (bars["low"] <= lo) & (bars["high"] >= hi) & (bars[["open", "high", "low", "close"]] > 0).all(axis=1)
    return ~ok
""", why="forgets the volume check"),
    ],
),
dict(
    id="qt-014",
    title="Stale prices: runs of an unchanged close",
    difficulty="Hard",
    tags=["data quality"],
    signature="def solve(prices: pd.DataFrame, min_len: int) -> pd.Series:",
    statement="""
`prices` is a vendor's long panel `date, ticker, close, volume`, sorted by date, then ticker. When a feed stalls, the vendor keeps repeating the last close (with zero volume).

Within each ticker, in date order, a **run** is a maximal block of consecutive days with exactly the same close. Return a boolean Series aligned with `prices.index`: True for every row that belongs to a run of at least `min_len` days, the run's first day included.
""",
    setup="""
def make(seed, n_days=40, n_tickers=5, runs=((1, 5, 4), (3, 20, 2), (0, 30, 6)), min_len=3):
    px = D.prices(seed=seed, n_days=n_days, n_tickers=n_tickers)
    tick = sorted(px["ticker"].unique())
    for ti, start, length in runs:            # the feed stalls: close repeated, volume 0
        rows = px.index[px["ticker"] == tick[ti]][start:start + length]
        px.loc[rows, "close"] = px.loc[rows[0], "close"]
        px.loc[rows[1:], "volume"] = 0
    return {"prices": px, "min_len": min_len}

EXAMPLE = lambda: make(0)
""",
    tests="""
TESTS = [
    lambda: make(1, n_days=60, n_tickers=8, runs=((2, 10, 5), (5, 40, 3), (7, 0, 2), (0, 55, 5))),
    Test(lambda: make(2, runs=((1, 0, 4), (3, 36, 4)), min_len=4), "runs on the first and last days"),
    Test(lambda: make(3, runs=(), min_len=2), "no stall: only chance repeats"),
    Test(lambda: make(4, n_days=30, n_tickers=3, runs=((0, 10, 3), (0, 13, 3)), min_len=3), "two runs back to back"),
]
""",
    hint1="Mark where a run starts with `close.ne(prices.groupby('ticker')['close'].shift())`, number the runs with a per-ticker `cumsum()`, then broadcast run sizes with `groupby([...]).transform('size')`.",
    hint2="""
new = prices['close'].ne(prices.groupby('ticker')['close'].shift())
run = new.groupby(prices['ticker']).cumsum()
prices.groupby([prices['ticker'], run])['close'].transform('size') >= min_len
""",
    solution="""
def solve(prices, min_len):
    new = prices["close"].ne(prices.groupby("ticker")["close"].shift())
    run = new.groupby(prices["ticker"]).cumsum()
    return prices.groupby([prices["ticker"], run])["close"].transform("size") >= min_len
""",
    explanation="""
This is the gaps-and-islands pattern: a boolean "a new run starts here", its cumulative sum as a run id, then each run's size broadcast back with `transform`. In a panel sorted by date the previous row belongs to another ticker, so both the `shift` and the `cumsum` must be per ticker (or sort by ticker first and realign). Counting days where `diff() == 0` misses each run's first day.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.SeriesGroupBy.cumsum.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.SeriesGroupBy.transform.html"],
    wrong_solutions=[
        dict(code="""
def solve(prices, min_len):
    new = prices["close"].ne(prices["close"].shift())
    run = new.cumsum()
    return prices.groupby(run)["close"].transform("size") >= min_len
""", why="shift without groupby: the previous row is another ticker"),
        dict(code="""
def solve(prices, min_len):
    new = prices["close"].ne(prices.groupby("ticker")["close"].shift())
    run = new.cumsum()
    return prices.groupby(run)["close"].transform("size") >= min_len
""", why="run ids from a cumsum over the interleaved panel"),
        dict(code="""
def solve(prices, min_len):
    return prices.groupby("ticker")["close"].diff().eq(0)
""", why="flags repeated days only, missing each run's first day and ignoring min_len"),
    ],
),
dict(
    id="qt-015",
    title="Bad prints: one-day spikes that revert",
    difficulty="Medium",
    tags=["data quality", "returns"],
    signature="def solve(prices: pd.DataFrame, thr: float) -> pd.Series:",
    statement="""
`prices` is a vendor's long panel `date, ticker, close, volume`, sorted by date, then ticker. Some closes are bad prints: one day far off, then back to normal the next day. Genuine moves look different: a repricing jumps once and stays, a crash keeps going the same way.

Within each ticker, let r_t = ln(close_t / close_{t−1}). Flag day t when |r_t| > `thr`, |r_{t+1}| > `thr`, and r_t and r_{t+1} have opposite signs. A ticker's first and last days are never flagged. Return a boolean Series aligned with `prices.index`.
""",
    setup="""
def make(seed, n_days=40, n_tickers=5, spikes=((0, 10, 1.25), (2, 25, 0.7), (4, 5, 10.0)),
         jumps=((1, 15, 1.3),), trends=((3, 20, 1.3, 1.25),), thr=0.15):
    px = D.prices(seed=seed, n_days=n_days, n_tickers=n_tickers)
    tick = sorted(px["ticker"].unique())
    rows = {t: px.index[px["ticker"] == t] for t in tick}
    for ti, day, f in spikes:            # bad print: one day off, back the next day
        j = rows[tick[ti]][day]
        px.loc[j, "close"] = round(px.loc[j, "close"] * f, 2)
    for ti, day, f in jumps:             # genuine repricing: the new level persists
        r = rows[tick[ti]][day:]
        px.loc[r, "close"] = (px.loc[r, "close"] * f).round(2)
    for ti, day, f1, f2 in trends:       # two big moves in the same direction
        r1, r2 = rows[tick[ti]][day:], rows[tick[ti]][day + 1:]
        px.loc[r1, "close"] = (px.loc[r1, "close"] * f1).round(2)
        px.loc[r2, "close"] = (px.loc[r2, "close"] * f2).round(2)
    return {"prices": px, "thr": thr}

EXAMPLE = lambda: make(0)
""",
    tests="""
TESTS = [
    lambda: make(1, n_days=60, n_tickers=8, spikes=((1, 30, 1.4), (6, 12, 0.5), (7, 59, 1.6)),
                 jumps=((2, 20, 0.6),), trends=((4, 40, 1.3, 1.25),), thr=0.2),
    Test(lambda: make(2, spikes=((0, 0, 2.0), (3, 17, 1.3)), jumps=(), trends=()), "bad print on a ticker's first day"),
    Test(lambda: make(3, spikes=(), jumps=((1, 10, 1.5),), trends=((2, 30, 0.7, 0.75),)), "no bad prints: a repricing and a crash"),
]
""",
    hint1="Per-ticker log returns with `np.log(prices['close']).groupby(prices['ticker']).diff()`; the next day's return is that Series `.shift(-1)` within each ticker.",
    hint2="""
r = np.log(prices['close']).groupby(prices['ticker']).diff()
nxt = r.groupby(prices['ticker']).shift(-1)
(r.abs() > thr) & (nxt.abs() > thr) & (np.sign(r) != np.sign(nxt))
""",
    solution="""
def solve(prices, thr):
    r = np.log(prices["close"]).groupby(prices["ticker"]).diff()
    nxt = r.groupby(prices["ticker"]).shift(-1)
    return (r.abs() > thr) & (nxt.abs() > thr) & (np.sign(r) != np.sign(nxt))
""",
    explanation="""
A bad print shows up as two large returns of opposite sign; a repricing is one large return that persists, and a crash is several in the same direction, so the next day's return separates them. Looking ahead with `shift(-1)` is fine when cleaning history (unlike building model features). Log returns make the out-and-back symmetric: +x then −x. Group by ticker: in a long panel the previous row is usually another ticker.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.SeriesGroupBy.diff.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.SeriesGroupBy.shift.html"],
    wrong_solutions=[
        dict(code="""
def solve(prices, thr):
    r = np.log(prices["close"]).diff()
    nxt = r.shift(-1)
    return (r.abs() > thr) & (nxt.abs() > thr) & (np.sign(r) != np.sign(nxt))
""", why="no groupby: returns between different tickers"),
        dict(code="""
def solve(prices, thr):
    r = np.log(prices["close"]).groupby(prices["ticker"]).diff()
    return r.abs() > thr
""", why="flags every big move, including the reversal day and genuine jumps"),
        dict(code="""
def solve(prices, thr):
    r = np.log(prices["close"]).groupby(prices["ticker"]).diff()
    nxt = r.groupby(prices["ticker"]).shift(-1)
    return (r.abs() > thr) & (nxt.abs() > thr)
""", why="ignores the opposite-sign condition: flags a two-day crash"),
    ],
),
dict(
    id="qt-016",
    title="Back-adjust prices for stock splits",
    difficulty="Hard",
    tags=["data quality"],
    signature="def solve(prices: pd.DataFrame, splits: pd.DataFrame) -> pd.DataFrame:",
    statement="""
A vendor delivers **unadjusted** daily data (`date, ticker, close, volume`): on a split's ex-date the quoted price drops by the split ratio and the volume rises by it. `splits` has columns `ticker, ex_date, ratio` (2.0 is a 2-for-1 split, 1.5 a 3-for-2, 0.1 a 1-for-10 reverse split); it may list tickers that are not in `prices`.

Make the history continuous. For each row, let F be the product of the ratios of that ticker's splits whose ex-date is **strictly after** the row's date (F = 1 if there are none). Return a copy of `prices` with `close` divided by F and `volume` multiplied by F (as floats), same index and columns.
""",
    setup="""
def make(seed, n_days=30, n_tickers=4, splits=(("BRVO", 12, 2.0), ("DLTA", 20, 3.0)), extra=()):
    px = D.prices(seed=seed, n_days=n_days, n_tickers=n_tickers)
    dates = pd.Index(sorted(px["date"].unique()))
    rows = [(t, dates[d] if isinstance(d, int) else pd.Timestamp(d), r) for t, d, r in splits]
    sp = pd.DataFrame(rows + list(extra), columns=["ticker", "ex_date", "ratio"])
    sp["ex_date"] = pd.to_datetime(sp["ex_date"]).astype(px["date"].dtype)
    f = pd.Series(1.0, index=px.index)
    for t, d, r in sp.itertuples(index=False):
        f[(px["ticker"] == t) & (px["date"] < d)] *= r
    raw = px.assign(close=(px["close"] * f).round(2), volume=(px["volume"] / f).round().astype("int64"))
    return {"prices": raw, "splits": sp}

def no_splits(seed):
    sp = pd.DataFrame({"ticker": pd.Series(dtype="str"), "ex_date": pd.Series(dtype="datetime64[us]"),
                       "ratio": pd.Series(dtype="float64")})
    return {"prices": D.prices(seed=seed, n_days=15, n_tickers=3), "splits": sp}

EXAMPLE = lambda: make(0)
""",
    tests="""
TESTS = [
    lambda: make(1, n_days=60, n_tickers=6, splits=(("ALFA", 20, 2.0), ("ALFA", 45, 1.5), ("ECHO", 30, 0.1)),
                 extra=[("ZZZZ", "2023-02-01", 4.0)]),
    Test(lambda: no_splits(3), "no splits at all"),
    Test(lambda: make(4, n_days=25, n_tickers=3, splits=(("ALFA", "2022-12-15", 2.0), ("CHRL", 7, 4.0))),
         "a split before the first date"),
]
""",
    hint1="Start from `pd.Series(1.0, index=prices.index)`, loop over `splits.itertuples(index=False)`, and multiply the factor on that ticker's rows dated **before** the ex-date.",
    hint2="""
f = pd.Series(1.0, index=prices.index)
for t, d, r in splits[['ticker', 'ex_date', 'ratio']].itertuples(index=False):
    f[(prices['ticker'] == t) & (prices['date'] < d)] *= r
prices.assign(close=prices['close'] / f, volume=prices['volume'] * f)
""",
    solution="""
def solve(prices, splits):
    f = pd.Series(1.0, index=prices.index)
    for t, d, r in splits[["ticker", "ex_date", "ratio"]].itertuples(index=False):
        f[(prices["ticker"] == t) & (prices["date"] < d)] *= r
    return prices.assign(close=prices["close"] / f, volume=prices["volume"] * f)
""",
    explanation="""
Adjustment factors compound backwards in time: a day before two splits is divided by both ratios. Use strictly before: the ex-date already trades at the new price. Looping over a small corporate-actions table is fine; with many splits, a reversed cumulative product per ticker plus `merge_asof(direction='forward')` vectorizes it. In unadjusted data a split looks like a −50% or −67% return with volume jumping by the same factor.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.itertuples.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html"],
    wrong_solutions=[
        dict(code="""
def solve(prices, splits):
    f = pd.Series(1.0, index=prices.index)
    for t, d, r in splits[["ticker", "ex_date", "ratio"]].itertuples(index=False):
        f[(prices["ticker"] == t) & (prices["date"] <= d)] *= r
    return prices.assign(close=prices["close"] / f, volume=prices["volume"] * f)
""", why="also adjusts the ex-date itself"),
        dict(code="""
def solve(prices, splits):
    f = pd.Series(1.0, index=prices.index)
    for t, d, r in splits[["ticker", "ex_date", "ratio"]].itertuples(index=False):
        f[(prices["ticker"] == t) & (prices["date"] < d)] = r
    return prices.assign(close=prices["close"] / f, volume=prices["volume"] * f)
""", why="overwrites the factor instead of compounding two splits"),
        dict(code="""
def solve(prices, splits):
    f = pd.Series(1.0, index=prices.index)
    for t, d, r in splits[["ticker", "ex_date", "ratio"]].itertuples(index=False):
        f[prices["date"] < d] *= r
    return prices.assign(close=prices["close"] / f, volume=prices["volume"] * f)
""", why="applies every split to every ticker"),
        dict(code="""
def solve(prices, splits):
    f = pd.Series(1.0, index=prices.index)
    for t, d, r in splits[["ticker", "ex_date", "ratio"]].itertuples(index=False):
        f[(prices["ticker"] == t) & (prices["date"] < d)] *= r
    return prices.assign(close=prices["close"] * f, volume=prices["volume"] / f)
""", why="adjusts in the wrong direction"),
    ],
),
dict(
    id="qt-017",
    title="Reconcile two vendors' closes",
    difficulty="Medium",
    tags=["data quality"],
    signature="def solve(a: pd.DataFrame, b: pd.DataFrame, tol: float) -> pd.DataFrame:",
    statement="""
Two vendors deliver daily closes, `a` and `b`, each with columns `date, ticker, close` (each (date, ticker) at most once per vendor, rows in any order). Reconcile them: return one row per problem with columns `date, ticker, close_a, close_b, issue`, sorted by date then ticker, with a fresh 0..k−1 index. `issue` is:

- `'missing_in_b'`: the (date, ticker) is only in `a`;
- `'missing_in_a'`: it is only in `b`;
- `'mismatch'`: it is in both and |close_b − close_a| / close_a > `tol`, or either close is missing (NaN).

Pairs that agree within `tol` are not reported. If nothing is wrong, return an empty DataFrame with these columns.
""",
    setup="""
def make(seed, n_days=20, n_tickers=5, n_miss_a=2, n_miss_b=3, n_bad=3, nan_a=1, nan_b=1, tol=0.001):
    rng = np.random.default_rng(seed + 500)
    full = D.prices(seed=seed, n_days=n_days, n_tickers=n_tickers)[["date", "ticker", "close"]]
    b = full.copy()
    b["close"] = (b["close"] + rng.choice([-0.01, 0.0, 0.01], len(b))).round(2)   # cent-level noise
    k = rng.permutation(len(full)).tolist()
    take = lambda m: [k.pop() for _ in range(m)]
    miss_a, miss_b, bad, na, nb = take(n_miss_a), take(n_miss_b), take(n_bad), take(nan_a), take(nan_b)
    b.loc[bad, "close"] = (b.loc[bad, "close"] * rng.choice([0.95, 1.05, 1.5], len(bad))).round(2)
    a = full.copy()
    a.loc[na, "close"] = np.nan
    b.loc[nb, "close"] = np.nan
    a = a.drop(index=miss_a).reset_index(drop=True)
    b = b.drop(index=miss_b).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return {"a": a, "b": b, "tol": tol}

EXAMPLE = lambda: make(0)
""",
    tests="""
TESTS = [
    lambda: make(1, n_days=40, n_tickers=8, n_miss_a=4, n_miss_b=5, n_bad=6),
    Test(lambda: make(2, n_miss_a=0, n_miss_b=0, n_bad=0, nan_a=0, nan_b=0), "vendors agree within tolerance"),
    Test(lambda: make(3, n_bad=0, nan_a=2, nan_b=2), "missing closes on both sides"),
    lambda: make(4, n_days=30, n_tickers=6, n_bad=5, tol=0.01),
]
""",
    hint1="`a.merge(b, on=['date', 'ticker'], how='outer', suffixes=('_a', '_b'), indicator=True)`, then label each row with `np.select(conditions, labels, default='')`.",
    hint2="""
m = a.merge(b, on=['date', 'ticker'], how='outer', suffixes=('_a', '_b'), indicator=True)
rel = (m['close_b'] - m['close_a']).abs() / m['close_a']
issue = np.select([m['_merge'] == 'left_only', m['_merge'] == 'right_only', ~(rel <= tol)], ['missing_in_b', 'missing_in_a', 'mismatch'], default='')
""",
    solution="""
def solve(a, b, tol):
    m = a.merge(b, on=["date", "ticker"], how="outer", suffixes=("_a", "_b"), indicator=True)
    rel = (m["close_b"] - m["close_a"]).abs() / m["close_a"]
    issue = np.select([m["_merge"] == "left_only", m["_merge"] == "right_only", ~(rel <= tol)],
                      ["missing_in_b", "missing_in_a", "mismatch"], default="")
    out = m.assign(issue=issue).loc[issue != "", ["date", "ticker", "close_a", "close_b", "issue"]]
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
""",
    explanation="""
An outer merge with `indicator=True` is the standard reconciliation: `_merge` says which side each key came from. `np.select` uses the first condition that holds, so the missing-row labels win over the mismatch test. Write the mismatch as `~(rel <= tol)`: NaN compares False, so `rel > tol` would quietly accept a missing close. Use a relative tolerance: a one-cent gap matters on a $5 stock, not on a $500 one.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html",
          "https://numpy.org/doc/stable/reference/generated/numpy.select.html"],
    wrong_solutions=[
        dict(code="""
def solve(a, b, tol):
    m = a.merge(b, on=["date", "ticker"], suffixes=("_a", "_b"))
    rel = (m["close_b"] - m["close_a"]).abs() / m["close_a"]
    out = m.assign(issue="mismatch").loc[~(rel <= tol), ["date", "ticker", "close_a", "close_b", "issue"]]
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
""", why="inner merge: rows missing from one vendor disappear"),
        dict(code="""
def solve(a, b, tol):
    m = a.merge(b, on=["date", "ticker"], how="outer", suffixes=("_a", "_b"), indicator=True)
    diff = (m["close_b"] - m["close_a"]).abs()
    issue = np.select([m["_merge"] == "left_only", m["_merge"] == "right_only", ~(diff <= tol)],
                      ["missing_in_b", "missing_in_a", "mismatch"], default="")
    out = m.assign(issue=issue).loc[issue != "", ["date", "ticker", "close_a", "close_b", "issue"]]
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
""", why="absolute instead of relative difference"),
        dict(code="""
def solve(a, b, tol):
    m = a.merge(b, on=["date", "ticker"], how="outer", suffixes=("_a", "_b"), indicator=True)
    rel = (m["close_b"] - m["close_a"]).abs() / m["close_a"]
    issue = np.select([m["_merge"] == "left_only", m["_merge"] == "right_only", rel > tol],
                      ["missing_in_b", "missing_in_a", "mismatch"], default="")
    out = m.assign(issue=issue).loc[issue != "", ["date", "ticker", "close_a", "close_b", "issue"]]
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
""", why="rel > tol misses pairs where one close is NaN"),
        dict(code="""
def solve(a, b, tol):
    m = a.merge(b, on=["date", "ticker"], how="outer", suffixes=("_a", "_b"), indicator=True)
    rel = (m["close_b"] - m["close_a"]).abs() / m["close_a"]
    issue = np.select([m["_merge"] == "left_only", m["_merge"] == "right_only", ~(rel <= tol)],
                      ["missing_in_a", "missing_in_b", "mismatch"], default="")
    out = m.assign(issue=issue).loc[issue != "", ["date", "ticker", "close_a", "close_b", "issue"]]
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
""", why="left_only means missing in b, not in a"),
    ],
),
dict(
    id="qt-018",
    title="Local exchange time to UTC, and late ticks",
    difficulty="Medium",
    tags=["data quality"],
    signature="def solve(ticks: pd.DataFrame) -> pd.DataFrame:",
    statement="""
A vendor stamps each tick with New York wall-clock time and no time zone (`ts_local`, naive datetimes), and writes its file in arrival order: `ts_local, ticker, price`.

Return a DataFrame with the same index and columns `ts_utc, ticker, price, late`:

- `ts_utc`: the timestamp as a time-zone-aware UTC datetime. New York is UTC−5 in winter and UTC−4 in summer, and the switch dates change every year;
- `late`: True when an **earlier row of the same ticker** has a strictly later timestamp (the tick arrived out of order). Equal timestamps are not late.
""",
    setup="""
def make(seed, start="2026-03-05", days=5, n=60, tickers=("ALFA", "BRVO", "CHRL"), n_late=4, dup=False):
    rng = np.random.default_rng(seed + 900)
    dates = pd.bdate_range(start, periods=days)
    parts = []
    for t in tickers:
        day = np.sort(rng.integers(0, days, size=n))
        sec = rng.integers(0, int(6.5 * 3600), size=n)
        ts = np.sort((dates[day] + pd.Timedelta("9h30min") + pd.to_timedelta(sec, unit="s")).values)
        price = np.round(100 * np.exp(np.cumsum(rng.normal(0, 0.002, n))), 2)
        parts.append(pd.DataFrame({"ts_local": ts, "ticker": t, "price": price}))
    df = pd.concat(parts).sort_values("ts_local", kind="stable").reset_index(drop=True)
    order = list(range(len(df)))
    for j in sorted(rng.choice(np.arange(5, len(df) - 6), size=n_late, replace=False).tolist()):
        pos = order.index(j)                       # delayed delivery: the row arrives a few rows late
        order.insert(pos + int(rng.integers(2, 5)), order.pop(pos))
    if dup:                                        # an exact repeat of a timestamp is not late
        order.insert(order.index(10) + 1, 10)
    return {"ticks": df.iloc[order].reset_index(drop=True)}

def batch():
    ts = pd.to_datetime(["2026-03-06 15:00:00", "2026-03-09 09:32:00", "2026-03-09 09:35:00", "2026-03-09 09:33:00",
                         "2026-03-09 09:34:00", "2026-03-09 09:36:00", "2026-03-09 09:36:00"])
    return {"ticks": pd.DataFrame({"ts_local": ts, "ticker": ["ALFA", "BRVO", "ALFA", "ALFA", "ALFA", "BRVO", "BRVO"],
                                   "price": [100.0, 50.0, 100.2, 100.1, 100.15, 50.1, 50.1]})}

EXAMPLE = lambda: make(0)
""",
    tests="""
TESTS = [
    lambda: make(1, start="2026-10-28", n=80, tickers=("ALFA", "BRVO", "CHRL", "DLTA"), n_late=6),
    Test(lambda: make(2, start="2026-07-06", days=3, n_late=5, dup=True), "summer only, with a repeated timestamp"),
    Test(lambda: make(3, start="2026-01-12", days=2, n=40, tickers=("ALFA", "BRVO"), n_late=3), "winter only"),
    Test(batch, "a delayed batch of two ticks, across the DST switch"),
]
""",
    hint1="`.dt.tz_localize('America/New_York')` then `.dt.tz_convert('UTC')`; compare each timestamp with the running maximum per ticker, `groupby(...).cummax()`.",
    hint2="""
ts = ticks['ts_local'].dt.tz_localize('America/New_York').dt.tz_convert('UTC')
late = ts < ts.groupby(ticks['ticker']).cummax()
pd.DataFrame({'ts_utc': ts, 'ticker': ticks['ticker'], 'price': ticks['price'], 'late': late})
""",
    solution="""
def solve(ticks):
    ts = ticks["ts_local"].dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    late = ts < ts.groupby(ticks["ticker"]).cummax()
    return pd.DataFrame({"ts_utc": ts, "ticker": ticks["ticker"], "price": ticks["price"], "late": late})
""",
    explanation="""
Never hard-code an offset: daylight saving time moves it, on dates that differ between New York and London. `tz_localize` says which zone naive times are in; `tz_convert` changes the zone of aware times. Comparing with the previous tick only (`diff() < 0`) misses the second tick of a delayed batch; the running maximum per ticker catches it. Wall times in the repeated November hour are ambiguous and need `ambiguous=`.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.tz_localize.html",
          "https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.SeriesGroupBy.cummax.html"],
    wrong_solutions=[
        dict(code="""
def solve(ticks):
    ts = (ticks["ts_local"] + pd.Timedelta("5h")).dt.tz_localize("UTC")
    late = ts < ts.groupby(ticks["ticker"]).cummax()
    return pd.DataFrame({"ts_utc": ts, "ticker": ticks["ticker"], "price": ticks["price"], "late": late})
""", why="fixed UTC-5 offset: wrong in summer"),
        dict(code="""
def solve(ticks):
    ts = ticks["ts_local"].dt.tz_localize("UTC")
    late = ts < ts.groupby(ticks["ticker"]).cummax()
    return pd.DataFrame({"ts_utc": ts, "ticker": ticks["ticker"], "price": ticks["price"], "late": late})
""", why="treats New York wall-clock times as UTC"),
        dict(code="""
def solve(ticks):
    ts = ticks["ts_local"].dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    late = ts.groupby(ticks["ticker"]).diff() < pd.Timedelta(0)
    return pd.DataFrame({"ts_utc": ts, "ticker": ticks["ticker"], "price": ticks["price"], "late": late})
""", why="compares with the previous tick only, missing later ticks of a delayed batch"),
        dict(code="""
def solve(ticks):
    ts = ticks["ts_local"].dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    late = ts < ts.cummax()
    return pd.DataFrame({"ts_utc": ts, "ticker": ticks["ticker"], "price": ticks["price"], "late": late})
""", why="running maximum across all tickers"),
    ],
),
]
