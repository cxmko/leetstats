SECTION = "stats"

PROBLEMS = [
dict(
    id="st-001",
    title="Did variant B lift revenue per user?",
    difficulty="Medium",
    tags=["hypothesis testing"],
    signature="def solve(ab: pd.DataFrame) -> tuple:",
    statement="""
`ab` has one row per user: `user_id, group ('A' or 'B'), device, converted, revenue, time_on_site`.

Test whether mean `revenue` per user differs between the groups with a two-sided two-sample t-test that does **not** assume equal variances (Welch). Orient it so the statistic is positive when B's mean is higher.

Return `(t_statistic, p_value)` as a tuple of two floats.
""",
    setup="""
EXAMPLE = lambda: {"ab": D.ab_test(seed=0, n=400)}
""",
    tests="""
TESTS = [
    lambda: {"ab": D.ab_test(seed=1, n=1000)},
    lambda: {"ab": D.ab_test(seed=2, n=3000, lift=0.0)},
    Test(lambda: {"ab": D.ab_test(seed=3, n=60, lift=0.08)}, "small sample"),
]
""",
    compare=dict(rtol=1e-6),
    hint1="`scipy.stats.ttest_ind` with `equal_var=False`; pass B first.",
    hint2="from scipy import stats\nres = stats.ttest_ind(b, a, equal_var=False)\nres.statistic, res.pvalue",
    solution="""
from scipy import stats

def solve(ab):
    a = ab.loc[ab["group"] == "A", "revenue"]
    b = ab.loc[ab["group"] == "B", "revenue"]
    res = stats.ttest_ind(b, a, equal_var=False)
    return float(res.statistic), float(res.pvalue)
""",
    explanation="""
Welch's test (`equal_var=False`) is the safer default: revenue is zero-inflated and group variances rarely match, and it loses little power when they do. The sign follows the argument order (`ttest_ind(b, a)` tests mean(b) - mean(a)). With heavy-tailed revenue, a bootstrap or permutation test is a good cross-check.
""",
    docs=["https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html"],
    wrong_solutions=[
        dict(code="""
from scipy import stats

def solve(ab):
    a = ab.loc[ab["group"] == "A", "revenue"]
    b = ab.loc[ab["group"] == "B", "revenue"]
    res = stats.ttest_ind(b, a)
    return float(res.statistic), float(res.pvalue)
""", why="Student's t-test (equal variances)"),
        dict(code="""
from scipy import stats

def solve(ab):
    a = ab.loc[ab["group"] == "A", "revenue"]
    b = ab.loc[ab["group"] == "B", "revenue"]
    res = stats.ttest_ind(a, b, equal_var=False)
    return float(res.statistic), float(res.pvalue)
""", why="wrong orientation (A - B)"),
    ],
),
dict(
    id="st-002",
    title="Pearson vs Spearman correlation",
    difficulty="Easy",
    tags=["correlation"],
    signature="def solve(x: np.ndarray, y: np.ndarray) -> tuple:",
    statement="""
`y` is a monotonic but non-linear function of `x`, plus noise and a couple of outliers. Return `(pearson_r, spearman_rho)`: the linear (Pearson) correlation and the rank (Spearman) correlation between `x` and `y`, as floats.
""",
    setup="""
def make(seed, n, outliers=2):
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, 5, n)
    y = np.exp(x) + rng.normal(0, 5, n)
    y[rng.choice(n, min(outliers, n), replace=False)] = -200
    return {"x": x, "y": y}

EXAMPLE = lambda: make(0, 30)
""",
    tests="""
TESTS = [
    lambda: make(1, 100),
    lambda: make(2, 3000, outliers=20),
    Test(lambda: make(3, 10, outliers=0), "no outliers"),
]
""",
    hint1="`scipy.stats.pearsonr(x, y)` and `scipy.stats.spearmanr(x, y)` (both return result objects with `.statistic`); or `pd.Series(x).corr(pd.Series(y), method='spearman')`.",
    hint2="stats.pearsonr(x, y).statistic, stats.spearmanr(x, y).statistic",
    solution="""
from scipy import stats

def solve(x, y):
    return float(stats.pearsonr(x, y).statistic), float(stats.spearmanr(x, y).statistic)
""",
    explanation="""
Pearson measures **linear** association and is dragged around by outliers; Spearman is Pearson on ranks, so it captures any monotonic relationship and is robust to outliers. A big gap between them is a hint to transform the variables (log) or look at the scatter plot. Kendall's tau is the other rank-based option.
""",
    docs=["https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html",
          "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html"],
    wrong_solutions=[
        dict(code="from scipy import stats\n\ndef solve(x, y):\n    r = stats.pearsonr(x, y).statistic\n    return float(r), float(r)", why="Pearson twice"),
        dict(code="from scipy import stats\n\ndef solve(x, y):\n    return float(stats.pearsonr(x, y).statistic), float(stats.kendalltau(x, y).statistic)", why="Kendall, not Spearman"),
    ],
),
dict(
    id="st-003",
    title="Chi-square test of independence",
    difficulty="Medium",
    tags=["hypothesis testing"],
    signature="def solve(churn: pd.DataFrame, col: str) -> tuple:",
    statement="""
Is churning independent of the categorical column `col`? Build the contingency table of `col` (rows) by `churned` (columns) from the raw counts and run a chi-square test of independence with scipy's defaults (which apply Yates' continuity correction to 2 x 2 tables). Return `(chi2, p_value, dof)`.
""",
    setup="""
EXAMPLE = lambda: {"churn": D.churn(seed=0, n=300), "col": "contract"}
""",
    tests="""
TESTS = [
    lambda: {"churn": D.churn(seed=1, n=1000), "col": "internet"},
    lambda: {"churn": D.churn(seed=2, n=3000), "col": "payment_method"},
    Test(lambda: {"churn": D.churn(seed=3, n=400), "col": "senior"}, "2 x 2 table"),
]
""",
    hint1="`scipy.stats.chi2_contingency(pd.crosstab(df[col], df['churned']))` returns the statistic, p-value, dof and expected counts.",
    hint2="res = stats.chi2_contingency(pd.crosstab(churn[col], churn['churned']))\nres.statistic, res.pvalue, res.dof",
    solution="""
from scipy import stats

def solve(churn, col):
    res = stats.chi2_contingency(pd.crosstab(churn[col], churn["churned"]))
    return float(res.statistic), float(res.pvalue), int(res.dof)
""",
    explanation="""
The test compares observed counts to those expected under independence. It needs **counts**, not proportions (a normalized crosstab gives a meaningless statistic), and expected counts of roughly 5 or more per cell. `res.expected_freq` shows them. A significant result says *that* the variables are related, not how strongly: report Cramer's V or the churn rate per level too.
""",
    docs=["https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chi2_contingency.html"],
    wrong_solutions=[
        dict(code="from scipy import stats\n\ndef solve(churn, col):\n    res = stats.chi2_contingency(pd.crosstab(churn[col], churn['churned'], normalize=True))\n    return float(res.statistic), float(res.pvalue), int(res.dof)", why="proportions instead of counts"),
        dict(code="from scipy import stats\n\ndef solve(churn, col):\n    res = stats.chi2_contingency(pd.crosstab(churn[col], churn['churned']), correction=False)\n    return float(res.statistic), float(res.pvalue), int(res.dof)", why="no continuity correction on 2 x 2"),
    ],
),
dict(
    id="st-004",
    title="Bootstrap confidence interval for the median",
    difficulty="Medium",
    tags=["resampling"],
    allow_in_statement=["default_rng"],
    signature="def solve(x: np.ndarray, n_boot: int, seed: int) -> tuple:",
    statement="""
Compute a 95% **percentile bootstrap** confidence interval for the **median** of `x`: draw `n_boot` resamples of `x` with replacement (each the size of `x`) using `np.random.default_rng(seed)`, take the median of each, and return the 2.5th and 97.5th percentiles of those medians as `(lo, hi)`.

Any correct resampling scheme passes: the test checks the interval against the reference with a Monte Carlo tolerance.
""",
    setup="""
def make(seed, n, n_boot=2000):
    rng = np.random.default_rng(seed + 100)
    return {"x": np.round(rng.lognormal(4, 0.9, n), 2), "n_boot": n_boot, "seed": seed}

EXAMPLE = lambda: make(0, 40)
""",
    tests="""
TESTS = [
    lambda: make(1, 100),
    lambda: make(2, 1000, n_boot=3000),
    Test(lambda: make(3, 25), "small sample"),
]

def check(got, exp, inputs):
    if not isinstance(got, (tuple, list)) or len(got) != 2:
        fail("return a tuple (lo, hi)")
    lo, hi = (float(v) for v in got)
    elo, ehi = exp
    width = ehi - elo
    if not lo <= np.median(inputs["x"]) <= hi:
        fail(f"the interval ({lo:.3f}, {hi:.3f}) does not contain the sample median")
    if abs(lo - elo) > 0.25 * width or abs(hi - ehi) > 0.25 * width:
        fail(f"interval ({lo:.3f}, {hi:.3f}) is far from the expected ({elo:.3f}, {ehi:.3f}): "
             "median of resamples with replacement, 2.5th/97.5th percentiles?")
""",
    hint1="Draw an `(n_boot, n)` matrix with `rng.choice(x, size=..., replace=True)`, take `np.median(..., axis=1)`, then `np.percentile(meds, [2.5, 97.5])`.",
    hint2="rng = np.random.default_rng(seed)\nmeds = np.median(rng.choice(x, size=(n_boot, len(x)), replace=True), axis=1)\nnp.percentile(meds, [2.5, 97.5])",
    solution="""
def solve(x, n_boot, seed):
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(x, size=(n_boot, len(x)), replace=True), axis=1)
    lo, hi = np.percentile(meds, [2.5, 97.5])
    return float(lo), float(hi)
""",
    explanation="""
The bootstrap treats the sample as the population: resampling with replacement approximates the sampling distribution of any statistic, including ones without a formula (median, ratios, Sharpe ratios). The percentile interval is the simplest; BCa intervals (`scipy.stats.bootstrap`) correct for bias and skew.
""",
    docs=["https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.choice.html",
          "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html"],
    wrong_solutions=[
        dict(code="def solve(x, n_boot, seed):\n    rng = np.random.default_rng(seed)\n    m = rng.choice(x, size=(n_boot, len(x)), replace=True).mean(axis=1)\n    lo, hi = np.percentile(m, [2.5, 97.5])\n    return float(lo), float(hi)", why="interval for the mean"),
        dict(code="def solve(x, n_boot, seed):\n    rng = np.random.default_rng(seed)\n    meds = np.median(rng.choice(x, size=(n_boot, len(x)), replace=True), axis=1)\n    lo, hi = np.percentile(meds, [25, 75])\n    return float(lo), float(hi)", why="50% interval"),
    ],
),
dict(
    id="st-005",
    title="Permutation test for a difference in means",
    difficulty="Hard",
    tags=["resampling", "hypothesis testing"],
    allow_in_statement=["default_rng"],
    signature="def solve(a: np.ndarray, b: np.ndarray, n_perm: int, seed: int) -> float:",
    statement="""
Test whether two groups have different means without distributional assumptions. The observed statistic is `|mean(b) - mean(a)|`. Using `np.random.default_rng(seed)`, shuffle the pooled values `n_perm` times, splitting each shuffle into groups of the original sizes, and return the two-sided p-value

`p = (1 + number of permutations with |diff| >= observed) / (1 + n_perm)`.

The test checks the p-value against the reference with a Monte Carlo tolerance (±0.03).
""",
    setup="""
def make(seed, na, nb, shift, n_perm=2000):
    rng = np.random.default_rng(seed + 7)
    return {"a": rng.exponential(10, na), "b": rng.exponential(10, nb) + shift, "n_perm": n_perm, "seed": seed}

EXAMPLE = lambda: make(0, 30, 35, 3.0)
""",
    tests="""
TESTS = [
    lambda: make(1, 50, 40, 3.5),
    lambda: make(2, 200, 220, 1.2, n_perm=3000),
    Test(lambda: make(3, 15, 12, 0.0), "no true difference"),
]

def check(got, exp, inputs):
    try:
        p = float(got)
    except Exception:
        fail(f"return the p-value as a float, got {type(got).__name__}")
    if not 0 < p <= 1:
        fail(f"a p-value must be in (0, 1], got {p}")
    if abs(p - exp) > 0.03:
        fail(f"p = {p:.4f} is far from the expected {exp:.4f}: two-sided |diff|? shuffled the pooled sample?")
""",
    hint1="Concatenate, then in a loop (or vectorized) `rng.permutation(pooled)`, split at `len(a)`, and compare `abs(diff)` with the observed `abs(diff)`.",
    hint2="pooled = np.concatenate([a, b])\nobs = abs(b.mean() - a.mean())\nfor _ in range(n_perm):\n    p = rng.permutation(pooled)\n    hits += abs(p[len(a):].mean() - p[:len(a)].mean()) >= obs\n(1 + hits) / (1 + n_perm)",
    solution="""
def solve(a, b, n_perm, seed):
    rng = np.random.default_rng(seed)
    pooled, k = np.concatenate([a, b]), len(a)
    obs = abs(b.mean() - a.mean())
    perms = np.array([rng.permutation(pooled) for _ in range(n_perm)])
    diffs = np.abs(perms[:, k:].mean(axis=1) - perms[:, :k].mean(axis=1))
    return float((1 + (diffs >= obs).sum()) / (1 + n_perm))
""",
    explanation="""
Under the null hypothesis the group labels are exchangeable, so shuffling them generates the null distribution of the statistic directly. The `+1` in numerator and denominator counts the observed split itself and avoids a p-value of exactly 0. `scipy.stats.permutation_test` implements this, including exact enumeration for tiny samples.
""",
    docs=["https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html",
          "https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html"],
    wrong_solutions=[
        dict(code="""
def solve(a, b, n_perm, seed):
    rng = np.random.default_rng(seed)
    pooled, k = np.concatenate([a, b]), len(a)
    obs = b.mean() - a.mean()
    perms = np.array([rng.permutation(pooled) for _ in range(n_perm)])
    diffs = perms[:, k:].mean(axis=1) - perms[:, :k].mean(axis=1)
    return float((1 + (diffs >= obs).sum()) / (1 + n_perm))
""", why="one-sided"),
        dict(code="""
def solve(a, b, n_perm, seed):
    rng = np.random.default_rng(seed)
    obs = abs(b.mean() - a.mean())
    diffs = np.array([abs(rng.permutation(b).mean() - rng.permutation(a).mean()) for _ in range(n_perm)])
    return float((1 + (diffs >= obs).sum()) / (1 + n_perm))
""", why="shuffles within groups: no null distribution"),
    ],
),
dict(
    id="st-006",
    title="OLS with statsmodels: coefficients, t-stats, R²",
    difficulty="Medium",
    tags=["regression"],
    signature="def solve(hr: pd.DataFrame) -> tuple:",
    statement="""
Regress `salary` on `years_experience` and `performance` **with an intercept** using statsmodels OLS (drop rows with a missing salary first). Return `(params, tvalues, rsquared)`, where `params` and `tvalues` are Series indexed `['const', 'years_experience', 'performance']`.
""",
    setup="""
EXAMPLE = lambda: {"hr": D.hr(seed=0, n=40)}
""",
    tests="""
TESTS = [
    lambda: {"hr": D.hr(seed=1, n=200)},
    lambda: {"hr": D.hr(seed=2, n=3000)},
    Test(lambda: {"hr": D.hr(seed=3, n=12, missing_share=0.2)}, "few rows"),
]
""",
    compare=dict(rtol=1e-6, atol=1e-8),
    hint1="`sm.OLS(y, sm.add_constant(X)).fit()` (statsmodels does **not** add an intercept for you); the result has `.params`, `.tvalues`, `.rsquared`.",
    hint2="import statsmodels.api as sm\nres = sm.OLS(d['salary'], sm.add_constant(d[['years_experience', 'performance']])).fit()\nres.params, res.tvalues, res.rsquared",
    solution="""
import statsmodels.api as sm

def solve(hr):
    d = hr.dropna(subset=["salary"])
    res = sm.OLS(d["salary"], sm.add_constant(d[["years_experience", "performance"]])).fit()
    return res.params, res.tvalues, float(res.rsquared)
""",
    explanation="""
Unlike scikit-learn, `sm.OLS` fits exactly the columns you give it, so forget `add_constant` and the line is forced through the origin (and R² is computed uncentered). The formula API adds the intercept automatically: `smf.ols('salary ~ years_experience + performance', d).fit()`. `res.summary()` prints the full table.
""",
    docs=["https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.OLS.html",
          "https://www.statsmodels.org/stable/generated/statsmodels.tools.tools.add_constant.html"],
    wrong_solutions=[
        dict(code="""
import statsmodels.api as sm

def solve(hr):
    d = hr.dropna(subset=["salary"])
    res = sm.OLS(d["salary"], d[["years_experience", "performance"]]).fit()
    return res.params, res.tvalues, float(res.rsquared)
""", why="no intercept"),
        dict(code="""
import statsmodels.api as sm

def solve(hr):
    d = hr.dropna(subset=["salary"])
    res = sm.OLS(d["salary"], sm.add_constant(d[["years_experience", "performance"]])).fit()
    return res.params, res.bse, float(res.rsquared_adj)
""", why="standard errors and adjusted R²"),
    ],
),
dict(
    id="st-007",
    title="Newey-West standard errors",
    difficulty="Hard",
    tags=["regression", "time series"],
    signature="def solve(y: pd.Series, x: pd.Series, lags: int) -> pd.Series:",
    statement="""
`y` and `x` are daily series whose regression errors are **autocorrelated** (e.g. overlapping returns), so plain OLS standard errors are too small. Regress `y` on `x` with an intercept and return the **HAC (Newey-West)** standard errors with `maxlags=lags`, as a Series indexed `['const', x.name]`.
""",
    setup="""
def make(seed, n, phi=0.7, lags=5):
    rng = np.random.default_rng(seed)
    e = np.zeros(n)
    for t in range(1, n):
        e[t] = phi * e[t - 1] + rng.normal()
    xv = np.convolve(rng.normal(size=n + 9), np.ones(10) / 10, mode="valid")[:n]
    idx = pd.bdate_range("2020-01-01", periods=n)
    return {"y": pd.Series(0.1 + 0.5 * xv + e, index=idx, name="y"), "x": pd.Series(xv, index=idx, name="signal"), "lags": lags}

EXAMPLE = lambda: make(0, 120)
""",
    tests="""
TESTS = [
    lambda: make(1, 500, lags=10),
    lambda: make(2, 2000, phi=0.9, lags=20),
    Test(lambda: make(3, 60, phi=0.0, lags=2), "no autocorrelation"),
]
""",
    compare=dict(rtol=1e-6, atol=1e-10),
    hint1="`.fit(cov_type='HAC', cov_kwds={'maxlags': lags})`, then `.bse`.",
    hint2="sm.OLS(y, sm.add_constant(x)).fit(cov_type='HAC', cov_kwds={'maxlags': lags}).bse",
    solution="""
import statsmodels.api as sm

def solve(y, x, lags):
    return sm.OLS(y, sm.add_constant(x)).fit(cov_type="HAC", cov_kwds={"maxlags": lags}).bse
""",
    explanation="""
HAC (heteroskedasticity- and autocorrelation-consistent) errors keep the OLS point estimates but widen the uncertainty to account for serially correlated residuals: the standard fix for overlapping-horizon return regressions. Choose `maxlags` at least the overlap length (e.g. h - 1 for h-day returns).
""",
    docs=["https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.OLS.fit.html",
          "https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html"],
    wrong_solutions=[
        dict(code="import statsmodels.api as sm\n\ndef solve(y, x, lags):\n    return sm.OLS(y, sm.add_constant(x)).fit().bse", why="plain OLS errors"),
        dict(code="import statsmodels.api as sm\n\ndef solve(y, x, lags):\n    return sm.OLS(y, sm.add_constant(x)).fit(cov_type='HC1').bse", why="heteroskedasticity-robust only"),
    ],
),
dict(
    id="st-008",
    title="Autocorrelation of returns",
    difficulty="Medium",
    tags=["time series", "correlation"],
    signature="def solve(r: pd.Series, max_lag: int) -> pd.Series:",
    statement="""
Return the autocorrelation of the return series `r` at lags `1..max_lag`, defined as the **Pearson correlation between r(t) and r(t-k) over the overlapping observations**, as a Series indexed by the lag (1..max_lag).
""",
    setup="""
def make(seed, n, phi):
    rng = np.random.default_rng(seed)
    e = rng.normal(0, 0.01, n)
    r = np.zeros(n)
    for t in range(n):
        r[t] = (phi * r[t - 1] if t else 0) + e[t]
    return pd.Series(r, index=pd.bdate_range("2021-01-01", periods=n), name="ret")

EXAMPLE = lambda: {"r": make(0, 100, 0.3), "max_lag": 3}
""",
    tests="""
TESTS = [
    lambda: {"r": make(1, 500, -0.2), "max_lag": 5},
    lambda: {"r": make(2, 3000, 0.05), "max_lag": 10},
    Test(lambda: {"r": make(3, 30, 0.6), "max_lag": 2}, "short series"),
]
""",
    compare=dict(rtol=1e-8, atol=1e-12),
    hint1="`Series.autocorr(lag=k)` is exactly this definition; loop over the lags.",
    hint2="pd.Series({k: r.autocorr(lag=k) for k in range(1, max_lag + 1)})",
    solution="""
def solve(r, max_lag):
    return pd.Series({k: r.autocorr(lag=k) for k in range(1, max_lag + 1)})
""",
    explanation="""
`autocorr(k)` correlates the series with `shift(k)` over overlapping points. `statsmodels.tsa.stattools.acf` uses the full-sample mean and variance instead (the textbook estimator), so its values differ slightly, especially for short series. Know which one a question means. `plot_acf` adds confidence bands.
""",
    docs=["https://pandas.pydata.org/docs/reference/api/pandas.Series.autocorr.html",
          "https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.acf.html"],
    wrong_solutions=[
        dict(code="""
from statsmodels.tsa.stattools import acf

def solve(r, max_lag):
    return pd.Series(acf(r, nlags=max_lag)[1:], index=range(1, max_lag + 1))
""", why="statsmodels' full-sample estimator"),
        dict(code="def solve(r, max_lag):\n    return pd.Series({k: r.corr(r.shift(-k + 1)) for k in range(1, max_lag + 1)})", why="off-by-one lag"),
    ],
),
dict(
    id="st-009",
    title="Mean or median? Simulate both estimators",
    difficulty="Medium",
    tags=["simulation"],
    allow_in_statement=["default_rng", "random"],
    signature="def solve(mu: float, p: float, n: int, eps: float, n_sims: int, seed: int) -> pd.DataFrame:",
    statement="""
A sensor reports the true level μ **exactly** with probability `p`; otherwise its reading is μ plus standard normal noise. From `n` readings you want to estimate μ.

Using `np.random.default_rng(seed)`, simulate `n_sims` independent samples of `n` readings and compare two estimators of μ: the sample mean and the sample median. Return a DataFrame with index `['mean', 'median']` and columns:

- `mae`: the mean absolute error, |estimate − μ| averaged over the simulations;
- `p_miss`: the share of simulations where |estimate − μ| > `eps`.

Any correct simulation passes: the tests allow Monte Carlo noise (about 6% of the mean's `mae`, 30% of the median's, ±0.03 on `p_miss`).

Before coding, guess which estimator wins and why. Is the answer the same when `p = 0`?
""",
    setup="""
def make(seed, mu, p, n, eps, n_sims=10000):
    return {"mu": mu, "p": p, "n": n, "eps": eps, "n_sims": n_sims, "seed": seed}

EXAMPLE = lambda: make(0, 5.0, 0.2, 80, 0.1, n_sims=5000)
""",
    tests="""
TESTS = [
    lambda: make(1, -3.0, 0.1, 200, 0.05),
    lambda: make(2, 100.0, 0.5, 11, 0.2),
    Test(lambda: make(3, 0.0, 0.0, 50, 0.15), "no point mass (p = 0)"),
    lambda: make(4, 2.5, 0.3, 40, 0.1),
]

def check(got, exp, inputs):
    if not isinstance(got, pd.DataFrame):
        fail(f"return a DataFrame, got {type(got).__name__}")
    if list(got.index) != ["mean", "median"] or list(got.columns) != ["mae", "p_miss"]:
        fail(f"expected index ['mean', 'median'] and columns ['mae', 'p_miss'], "
             f"got index {list(got.index)} and columns {list(got.columns)}")
    for est, rel in (("mean", 0.06), ("median", 0.3)):
        g, e = float(got.loc[est, "mae"]), float(exp.loc[est, "mae"])
        if not abs(g - e) <= rel * e + 2e-4:
            fail(f"mae of the {est} is {g:.5f}, expected about {e:.5f}: "
                 "|estimate - mu| averaged over the simulations (not squared)?")
        g, e = float(got.loc[est, "p_miss"]), float(exp.loc[est, "p_miss"])
        if not abs(g - e) <= 0.03:
            fail(f"p_miss of the {est} is {g:.4f}, expected about {e:.4f}: "
                 "share of simulations with |estimate - mu| > eps?")
""",
    hint1="One row per simulation: `np.where(rng.random((n_sims, n)) < p, mu, mu + rng.standard_normal((n_sims, n)))`, then `x.mean(axis=1)` and `np.median(x, axis=1)`.",
    hint2="""
rng = np.random.default_rng(seed)
x = np.where(rng.random((n_sims, n)) < p, mu, mu + rng.standard_normal((n_sims, n)))
err = (pd.DataFrame({'mean': x.mean(axis=1), 'median': np.median(x, axis=1)}) - mu).abs()
pd.DataFrame({'mae': err.mean(), 'p_miss': (err > eps).mean()})
""",
    solution="""
def solve(mu, p, n, eps, n_sims, seed):
    rng = np.random.default_rng(seed)
    x = np.where(rng.random((n_sims, n)) < p, mu, mu + rng.standard_normal((n_sims, n)))
    est = pd.DataFrame({"mean": x.mean(axis=1), "median": np.median(x, axis=1)})
    err = (est - mu).abs()
    return pd.DataFrame({"mae": err.mean(), "p_miss": (err > eps).mean()})
""",
    explanation="""
Both estimators are unbiased (the distribution is symmetric), so symmetry doesn't decide. The point mass does: unless the noisy readings are very lopsided, the median lands **exactly** on μ (about 90% of the time at n = 80, p = 0.2), so its error is more than ten times smaller. With `p = 0` the data are normal and the mean wins (the median's variance is π/2 times larger). Sharper still: two equal readings are almost surely μ. When unsure, simulate over an `(n_sims, n)` matrix.
""",
    docs=["https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html",
          "https://numpy.org/doc/stable/reference/generated/numpy.median.html"],
    wrong_solutions=[
        dict(code="""
def solve(mu, p, n, eps, n_sims, seed):
    rng = np.random.default_rng(seed)
    x = np.where(rng.random((n_sims, n)) < p, mu, mu + rng.standard_normal((n_sims, n)))
    est = pd.DataFrame({"mean": x.mean(axis=1), "median": np.median(x, axis=1)})
    sq = (est - mu) ** 2
    return pd.DataFrame({"mae": np.sqrt(sq.mean()), "p_miss": (sq > eps ** 2).mean()})
""", why="root mean squared error instead of mean absolute error"),
        dict(code="""
def solve(mu, p, n, eps, n_sims, seed):
    rng = np.random.default_rng(seed)
    x = np.where(rng.random((n_sims, n)) < p, mu, mu + rng.standard_normal((n_sims, n)))
    est = pd.DataFrame({"mean": x.mean(axis=0), "median": np.median(x, axis=0)})
    err = (est - mu).abs()
    return pd.DataFrame({"mae": err.mean(), "p_miss": (err > eps).mean()})
""", why="reduces over the simulations (axis=0) instead of within each sample"),
        dict(code="""
def solve(mu, p, n, eps, n_sims, seed):
    rng = np.random.default_rng(seed)
    x = np.where(rng.random((n_sims, n)) < 1 - p, mu, mu + rng.standard_normal((n_sims, n)))
    est = pd.DataFrame({"mean": x.mean(axis=1), "median": np.median(x, axis=1)})
    err = (est - mu).abs()
    return pd.DataFrame({"mae": err.mean(), "p_miss": (err > eps).mean()})
""", why="point mass with probability 1 - p"),
    ],
),
dict(
    id="st-010",
    title="Bias, variance and MSE of two variance estimators",
    difficulty="Medium",
    tags=["simulation"],
    allow_in_statement=["default_rng"],
    signature="def solve(mu: float, sigma: float, n: int, n_sims: int, seed: int) -> pd.DataFrame:",
    statement="""
Readings are normal with mean `mu` and standard deviation `sigma`, so the true variance is σ² = `sigma**2`. Compare two estimators of σ² from a sample of size `n`: the sample variance with divisor n − 1 (`ddof=1`, unbiased) and with divisor n (`ddof=0`, the maximum-likelihood estimator).

Using `np.random.default_rng(seed)`, simulate `n_sims` samples and return a DataFrame with index `['ddof=1', 'ddof=0']` and columns:

- `bias`: average estimate minus σ²;
- `var`: variance of the estimates across simulations (either divisor is fine here);
- `mse`: average of (estimate − σ²)².

The tests compare with the exact values, allowing for Monte Carlo noise. Which estimator has the smaller MSE?
""",
    setup="""
def make(seed, mu, sigma, n, n_sims=20000):
    return {"mu": mu, "sigma": sigma, "n": n, "n_sims": n_sims, "seed": seed}

EXAMPLE = lambda: make(0, 10.0, 2.0, 10, n_sims=10000)
""",
    tests="""
TESTS = [
    lambda: make(1, 10.0, 2.0, 10),
    lambda: make(2, -1.0, 0.5, 50),
    Test(lambda: make(3, 0.0, 1.0, 3), "tiny samples (n = 3)"),
    Test(lambda: make(4, 5.0, 3.0, 2), "two observations"),
]

def check(got, exp, inputs):
    if not isinstance(got, pd.DataFrame):
        fail(f"return a DataFrame, got {type(got).__name__}")
    if list(got.index) != ["ddof=1", "ddof=0"] or list(got.columns) != ["bias", "var", "mse"]:
        fail(f"expected index ['ddof=1', 'ddof=0'] and columns ['bias', 'var', 'mse'], "
             f"got index {list(got.index)} and columns {list(got.columns)}")
    n, N = inputs["n"], inputs["n_sims"]
    s2, s4 = inputs["sigma"] ** 2, inputs["sigma"] ** 4
    exact = {"ddof=1": (0.0, 2 * s4 / (n - 1), 2 * s4 / (n - 1)),
             "ddof=0": (-s2 / n, 2 * (n - 1) * s4 / n ** 2, (2 * n - 1) * s4 / n ** 2)}
    rel = 5 * np.sqrt((2 + 12 / (n - 1)) / N) + 0.01
    for row, (b, v, m) in exact.items():
        g = got.loc[row]
        if not abs(float(g["bias"]) - b) <= 5 * np.sqrt(v / N):
            fail(f"bias for {row} is {float(g['bias']):.5f}, expected {b:.5f}: "
                 "average estimate minus sigma**2, with the right divisor?")
        for col, e in (("var", v), ("mse", m)):
            if not abs(float(g[col]) - e) <= rel * e:
                fail(f"{col} for {row} is {float(g[col]):.5f}, expected about {e:.5f}")
""",
    hint1="Draw an `(n_sims, n)` matrix with `rng.normal(mu, sigma, size=...)`, then `x.var(axis=1, ddof=1)` and `x.var(axis=1, ddof=0)`.",
    hint2="""
x = np.random.default_rng(seed).normal(mu, sigma, size=(n_sims, n))
est = pd.DataFrame({'ddof=1': x.var(axis=1, ddof=1), 'ddof=0': x.var(axis=1, ddof=0)})
s2 = sigma ** 2
pd.DataFrame({'bias': est.mean() - s2, 'var': est.var(ddof=0), 'mse': ((est - s2) ** 2).mean()})
""",
    solution="""
def solve(mu, sigma, n, n_sims, seed):
    x = np.random.default_rng(seed).normal(mu, sigma, size=(n_sims, n))
    est = pd.DataFrame({"ddof=1": x.var(axis=1, ddof=1), "ddof=0": x.var(axis=1, ddof=0)})
    s2 = sigma ** 2
    return pd.DataFrame({"bias": est.mean() - s2, "var": est.var(ddof=0),
                         "mse": ((est - s2) ** 2).mean()})
""",
    explanation="""
Dividing by n − 1 removes the bias (deviations from the sample mean are smaller than from μ), yet for normal data dividing by n has the **lower** MSE: bias −σ²/n buys less variance, (2n−1)σ⁴/n² vs 2σ⁴/(n−1). MSE = bias² + variance, so unbiased is not the same as best. Mind the defaults: NumPy's `var`/`std` use ddof=0, pandas' use ddof=1.
""",
    docs=["https://numpy.org/doc/stable/reference/generated/numpy.var.html",
          "https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.normal.html"],
    wrong_solutions=[
        dict(code="""
def solve(mu, sigma, n, n_sims, seed):
    x = np.random.default_rng(seed).normal(mu, sigma, size=(n_sims, n))
    est = pd.DataFrame({"ddof=1": x.var(axis=1), "ddof=0": x.var(axis=1)})
    s2 = sigma ** 2
    return pd.DataFrame({"bias": est.mean() - s2, "var": est.var(ddof=0),
                         "mse": ((est - s2) ** 2).mean()})
""", why="NumPy's var defaults to ddof=0 for both"),
        dict(code="""
def solve(mu, sigma, n, n_sims, seed):
    x = np.random.default_rng(seed).normal(mu, sigma, size=(n_sims, n))
    est = pd.DataFrame({"ddof=1": x.std(axis=1, ddof=1), "ddof=0": x.std(axis=1, ddof=0)})
    return pd.DataFrame({"bias": est.mean() - sigma, "var": est.var(ddof=0),
                         "mse": ((est - sigma) ** 2).mean()})
""", why="estimates sigma, not sigma**2"),
        dict(code="""
def solve(mu, sigma, n, n_sims, seed):
    x = np.random.default_rng(seed).normal(mu, sigma, size=(n_sims, n))
    est = pd.DataFrame({"ddof=1": x.var(axis=1, ddof=1), "ddof=0": x.var(axis=1, ddof=0)})
    bias, var = est.mean() - sigma ** 2, est.var(ddof=0)
    return pd.DataFrame({"bias": bias, "var": var, "mse": bias + var})
""", why="MSE = bias + variance (should be bias squared)"),
    ],
),
dict(
    id="st-011",
    title="Does the 95% interval really cover 95%?",
    difficulty="Medium",
    tags=["simulation"],
    allow_in_statement=["default_rng"],
    signature="def solve(scale: float, n: int, n_sims: int, seed: int) -> pd.Series:",
    statement="""
Trade sizes are exponential with mean `scale` (right-skewed). The textbook 95% interval for the mean of a sample of size `n` is x̄ ± 1.96·s/√n, with s the sample standard deviation (divisor n − 1).

Using `np.random.default_rng(seed)`, simulate `n_sims` samples and return a Series with index `['coverage', 'miss_low', 'miss_high']`: the share of intervals that contain the true mean, that lie entirely **below** it, and that lie entirely **above** it (the three shares sum to 1).

The tests allow ±0.02 of Monte Carlo noise. Does `scale` matter? Which side do the misses fall on?
""",
    setup="""
def make(seed, scale, n, n_sims=20000):
    return {"scale": scale, "n": n, "n_sims": n_sims, "seed": seed}

EXAMPLE = lambda: make(0, 250.0, 10, n_sims=10000)
""",
    tests="""
TESTS = [
    lambda: make(1, 250.0, 5),
    lambda: make(2, 1.0, 10),
    lambda: make(3, 40.0, 30),
    Test(lambda: make(4, 3.0, 400), "large sample: close to nominal"),
]

def check(got, exp, inputs):
    if not isinstance(got, pd.Series):
        fail(f"return a Series, got {type(got).__name__}")
    if list(got.index) != ["coverage", "miss_low", "miss_high"]:
        fail(f"expected index ['coverage', 'miss_low', 'miss_high'], got {list(got.index)}")
    for k in exp.index:
        if not abs(float(got[k]) - float(exp[k])) <= 0.02:
            fail(f"{k} is {float(got[k]):.4f}, expected about {float(exp[k]):.4f}")
""",
    hint1="Draw `rng.exponential(scale, size=(n_sims, n))`; each row gives one interval from its mean and `x.std(axis=1, ddof=1)`.",
    hint2="""
x = np.random.default_rng(seed).exponential(scale, size=(n_sims, n))
m, se = x.mean(axis=1), x.std(axis=1, ddof=1) / np.sqrt(n)
lo, hi = m - 1.96 * se, m + 1.96 * se
pd.Series({'coverage': ((lo <= scale) & (scale <= hi)).mean(), 'miss_low': (hi < scale).mean(), 'miss_high': (lo > scale).mean()})
""",
    solution="""
def solve(scale, n, n_sims, seed):
    x = np.random.default_rng(seed).exponential(scale, size=(n_sims, n))
    m, se = x.mean(axis=1), x.std(axis=1, ddof=1) / np.sqrt(n)
    lo, hi = m - 1.96 * se, m + 1.96 * se
    return pd.Series({"coverage": ((lo <= scale) & (scale <= hi)).mean(),
                      "miss_low": (hi < scale).mean(), "miss_high": (lo > scale).mean()})
""",
    explanation="""
With right-skewed data the sample mean and the sample standard deviation move together: samples that miss the long tail have a low mean **and** a small s, so their interval is too low and too narrow. Coverage is well below 95% for small n (about 81% at n = 5), nearly all misses are on the low side, and the scale is irrelevant (everything scales with it). The CLT only fixes this as n grows; log-transforms or a bootstrap help for small samples.
""",
    docs=["https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.exponential.html",
          "https://numpy.org/doc/stable/reference/generated/numpy.std.html"],
    wrong_solutions=[
        dict(code="""
def solve(scale, n, n_sims, seed):
    x = np.random.default_rng(seed).exponential(scale, size=(n_sims, n))
    m, se = x.mean(axis=1), x.std(axis=1, ddof=1) / np.sqrt(n)
    lo, hi = m - 1.645 * se, m + 1.645 * se
    return pd.Series({"coverage": ((lo <= scale) & (scale <= hi)).mean(),
                      "miss_low": (hi < scale).mean(), "miss_high": (lo > scale).mean()})
""", why="1.645 is the 90% two-sided quantile"),
        dict(code="""
def solve(scale, n, n_sims, seed):
    x = np.random.default_rng(seed).exponential(scale, size=(n_sims, n))
    m, se = x.mean(axis=1), x.std(axis=1, ddof=1) / np.sqrt(n)
    lo, hi = m - 1.96 * se, m + 1.96 * se
    return pd.Series({"coverage": ((lo <= scale) & (scale <= hi)).mean(),
                      "miss_low": (lo > scale).mean(), "miss_high": (hi < scale).mean()})
""", why="miss_low and miss_high swapped"),
        dict(code="""
def solve(scale, n, n_sims, seed):
    x = np.random.default_rng(seed).exponential(scale, size=(n_sims, n))
    m, se = x.mean(axis=1), x.std(axis=1, ddof=1) / n
    lo, hi = m - 1.96 * se, m + 1.96 * se
    return pd.Series({"coverage": ((lo <= scale) & (scale <= hi)).mean(),
                      "miss_low": (hi < scale).mean(), "miss_high": (lo > scale).mean()})
""", why="standard error divided by n instead of sqrt(n)"),
    ],
),
dict(
    id="st-012",
    title="Uniform draws until the sum passes a threshold",
    difficulty="Medium",
    tags=["simulation"],
    allow_in_statement=["default_rng"],
    signature="def solve(t: float, n_sims: int, seed: int) -> float:",
    statement="""
Keep drawing independent Uniform(0, 1) numbers until their running sum exceeds `t`, and let N be the number of draws used. Estimate E[N] by simulation with `n_sims` runs and `np.random.default_rng(seed)`, and return it as a float.

`t` can be larger than 1, so make sure every simulated run actually crosses `t`. Vectorize: a Python loop over the runs works but is slow.

The tests compare with the exact value, allowing for Monte Carlo noise. For t = 1, what famous constant do you get?
""",
    setup="""
def make(seed, t, n_sims=20000):
    return {"t": t, "n_sims": n_sims, "seed": seed}

EXAMPLE = lambda: make(0, 1.0, n_sims=10000)
""",
    tests="""
import math

TESTS = [
    lambda: make(1, 0.3),
    lambda: make(2, 2.5),
    Test(lambda: make(3, 5.0), "t = 5: needs many draws per run"),
    Test(lambda: make(4, 0.05), "tiny threshold"),
]

def exact(t):
    return sum((-1) ** k * (t - k) ** k * math.exp(t - k) / math.factorial(k) for k in range(int(t) + 1))

def check(got, exp, inputs):
    try:
        g = float(got)
    except Exception:
        fail(f"return the estimate as a float, got {type(got).__name__}")
    t, N = inputs["t"], inputs["n_sims"]
    e = exact(t)
    if not abs(g - e) <= 5 * np.sqrt((2 * t / 3 + 1) / N):
        fail(f"estimate {g:.4f} is far from E[N] = {e:.4f}: count the draw that crosses t, "
             "and make sure every run crosses it")
""",
    hint1="Draw a matrix with enough columns, take `cumsum(axis=1)`, and find the first crossing per row with `(cs > t).argmax(axis=1)` (a 0-based position).",
    hint2="""
k = int(4 * t) + 20   # enough draws to cross t in every run
cs = np.random.default_rng(seed).random((n_sims, k)).cumsum(axis=1)
float(((cs > t).argmax(axis=1) + 1).mean())
""",
    solution="""
def solve(t, n_sims, seed):
    k = int(4 * t) + 20
    cs = np.random.default_rng(seed).random((n_sims, k)).cumsum(axis=1)
    return float(((cs > t).argmax(axis=1) + 1).mean())
""",
    explanation="""
`argmax` on a boolean row returns the first True, i.e. the 0-based index of the crossing draw, so add 1. If a row never crosses, `argmax` silently returns 0: choose enough columns (the sum of k draws has mean k/2, sd √(k/12)), or check `cs[:, -1] > t`. For t ≤ 1, E[N] = eᵗ, so E[N] = e for t = 1. A quick simulation like this is the standard way to check a probability answer in an interview.
""",
    docs=["https://numpy.org/doc/stable/reference/generated/numpy.cumsum.html",
          "https://numpy.org/doc/stable/reference/generated/numpy.argmax.html"],
    wrong_solutions=[
        dict(code="""
def solve(t, n_sims, seed):
    cs = np.random.default_rng(seed).random((n_sims, int(4 * t) + 20)).cumsum(axis=1)
    return float((cs > t).argmax(axis=1).mean())
""", why="forgets +1: argmax is a 0-based position"),
        dict(code="""
def solve(t, n_sims, seed):
    cs = np.random.default_rng(seed).random((n_sims, 5)).cumsum(axis=1)
    return float(((cs > t).argmax(axis=1) + 1).mean())
""", why="too few columns: runs that never cross count as 1 draw"),
        dict(code="""
def solve(t, n_sims, seed):
    cs = np.random.default_rng(seed).random((n_sims, int(4 * t) + 20)).cumsum(axis=1)
    return float((cs <= t).sum(axis=1).mean())
""", why="counts the draws before crossing, not including the crossing draw"),
    ],
),
]
