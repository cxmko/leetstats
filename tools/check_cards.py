"""Run every syntax card's answer (content/cards.py RECALL_EXTRA) against small fixtures.

The build doesn't execute recall answers (they're snippets, not programs), so this is the
check to run after adding or editing cards:

    python tools/check_cards.py            # all cards
    python tools/check_cards.py rx-301 ... # some cards

Each answer runs in a fresh namespace (imports + fixtures for its section, plus the
per-card overrides below) inside a temporary folder, with warnings turned into errors.
Use the pinned validation environment (requirements-validate.txt) so the pandas/NumPy
behaviour matches the site.
"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import traceback
import warnings

import matplotlib

matplotlib.use("Agg")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PRELUDE = """
import numpy as np, pandas as pd, math, random, statistics, re, json, csv, copy, time, bisect, heapq
import itertools, functools, collections, datetime as dt_mod
from collections import Counter, defaultdict, deque, namedtuple
from datetime import datetime, timedelta
import scipy.stats as stats
import statsmodels.api as sm, statsmodels.formula.api as smf
import matplotlib.pyplot as plt, seaborn as sns
import joblib
from sklearn.model_selection import (train_test_split, cross_val_score, cross_val_predict, GridSearchCV,
                                     TimeSeriesSplit, StratifiedKFold, KFold)
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline, Pipeline
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (accuracy_score, roc_auc_score, confusion_matrix, root_mean_squared_error,
                             mean_absolute_error, r2_score, classification_report, f1_score,
                             balanced_accuracy_score, average_precision_score, roc_curve)
rng = np.random.default_rng(0)
"""

BASE = """
n, k, T, n_sims, B = 12, 3, 20, 50, 100
x = rng.normal(size=60)
y = 2 * x + rng.normal(size=60)
z = rng.normal(size=60)
v = np.array([3.0, 4.0])
X = rng.normal(size=(8, 4))
A = np.array([[3.0, 1.0, 0.0], [1.0, 4.0, 1.0], [0.0, 1.0, 5.0]])
b_vec = np.array([1.0, 2.0, 3.0])
p = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 300))),
              index=pd.bdate_range('2026-01-01', periods=300))
r = p.pct_change().dropna()
m = r * 0.8 + rng.normal(0, 0.005, len(r))
ret = r
pos = pd.Series(np.sign(rng.normal(size=len(r))), index=r.index)
signal = pos
strat = pos.shift(1) * r
R = pd.DataFrame(rng.normal(0, 0.01, (50, 3)), columns=['A', 'B', 'C'],
                 index=pd.bdate_range('2026-01-01', periods=50))
W = pd.DataFrame(1 / 3, index=R.index, columns=R.columns)
lr = np.log1p(r)
bid, ask = 99.9, 100.1
est = rng.normal(size=500)
pvals = np.array([0.001, 0.01, 0.03, 0.2, 0.5])
"""

PANDAS = """
dates = pd.date_range('2026-01-01', periods=20, freq='D')
tick = ['AAPL', 'MSFT', 'XOM']
df = pd.DataFrame({
    'date': np.repeat(dates, 3), 'ticker': tick * 20,
    'price': np.round(rng.uniform(50, 150, 60), 2), 'qty': rng.integers(1, 100, 60),
    'side': rng.choice(['buy', 'sell'], 60),
    'name': ['Big Bank', 'tech co', None] * 20, 'a': rng.normal(size=60), 'b': rng.normal(size=60),
    'c': rng.normal(size=60), 'score': rng.normal(size=60), 'x': rng.normal(size=60),
    'y': rng.normal(size=60), 'g': ['g1', 'g2'] * 30, 'group': ['u', 'v', 'w'] * 20,
    'id': np.arange(60) % 25, 'updated': pd.date_range('2026-02-01', periods=60, freq='h'),
    'age': rng.integers(18, 90, 60),
    'code': ['AAPL-US', 'SAP-DE', 'BP-UK'] * 20, 'txt': ['lot 12', 'n/a', 'size 300'] * 20,
    'amount': ['$1,234.50', '$99.00', '$12,000.00'] * 20, 'ret': rng.normal(0, 0.01, 60),
    'signal': rng.normal(size=60), 'fwd_ret': rng.normal(0, 0.01, 60), 'target': rng.integers(0, 2, 60),
    'ts': pd.date_range('2026-03-02 09:30', periods=60, freq='37s'),
    'start': pd.Timestamp('2026-01-01'), 'end': pd.Timestamp('2026-01-01') + pd.to_timedelta(np.arange(60), unit='D'),
    'customer_id': ['C1', 'C2', 'C3'] * 20, 'cust_id': ['C1', 'C2', 'C9'] * 20, 'key': np.arange(60) % 7,
    'qty_txt': ['10', 'unknown', '7'] * 20,
})
s = df['price'].copy()
s.index = pd.date_range('2026-01-01', periods=60, freq='D')
s.iloc[[5, 9]] = np.nan
s1, s2 = s.ffill(), s.ffill().shift(1).bfill()
ref = pd.DataFrame({'ticker': tick, 'sector': ['tech', 'tech', 'energy']})
customers = pd.DataFrame({'customer_id': ['C1', 'C2', 'C3'], 'segment': ['retail', 'pro', 'retail']})
orders = df
wide = df.pivot(index='date', columns='ticker', values='price')
df1, df2 = df.head(5), df.head(5).copy()
left, right = df[['id', 'price']].head(5).set_index('id'), df[['id', 'qty']].iloc[5:10].set_index('id')
records = [{'id': 1, 'info': {'px': 10, 'qty': 2}}, {'id': 2, 'info': {'px': 11, 'qty': 3}}]
"""

PYTHON = """
xs = [5, 1, 4, 1, 5, 9, 2, 6]
words = ['delta', 'Alpha', 'bravo', 'charlie', 'echo', 'alpha']
s = 'AAPL, MSFT ,XOM; 12.5 and -3'
d = {'a': 3, 'b': 7, 'c': 1}
d1, d2 = {'a': 1, 'b': 2}, {'b': 3, 'c': 4}
rows = [{'name': 'x', 'score': 3}, {'name': 'y', 'score': 5}, {'name': 'z', 'score': 3}]
pairs = [('x', 3), ('y', 1), ('z', 3)]
nested = [[1, 2], [3, [4]]]
sorted_xs = [1, 3, 5, 7, 9]
trades = [('AAPL', 10), ('MSFT', 5), ('AAPL', 3)]
a, b = [1, 2, 3], [4, 5]
keys, values = ['a', 'b'], [1, 2]
parts = ['1.5', '2']
x, r, q, i = 1234.5678, 0.1234, 5, 7
text = '3.5'
t = datetime(2026, 12, 1, 9, 0)
t1, t2 = t, t + timedelta(hours=5)
h = [3, 1, 2]
heapq.heapify(h)
gen = iter(range(100))
total, target, step = 0, 10, 3
k = 3
def solve(v):
    return sum(v)
"""

# Per-card overrides, run after the section fixtures.
OVERRIDES = {
    # numpy
    "rx-297": "b = rng.normal(size=a.size)",
    "rx-298": "a = np.arange(12.0)",
    "rx-299": "b = rng.normal(size=a.size)",
    "rx-303": "b = rng.random((5, 6)) > 0.8",
    "rx-306": "idx = rng.integers(0, X.shape[1], len(X))",
    "rx-312": "edges = np.array([-1.0, 0.0, 1.0])",
    "rx-313": "s = np.sort(a); v = np.array([0.0, 0.5])",
    "rx-314": "k = 3",
    "rx-315": "a = a.copy(); a[2] = np.nan",
    "rx-319": "b = np.array([1.0, 2.0])",
    "rx-320": "xs = np.linspace(-1, 1, 5); ys = np.linspace(0, 1, 3)",
    "rx-321": "labels = rng.integers(0, 4, 20); w = rng.random(20)",
    "rx-322": "a = rng.integers(0, 5, 20)",
    "rx-323": "k = 4",
    "rx-327": "n = 100",
    "rx-317": "X = rng.normal(size=(60, 2)); y = X @ np.array([1.0, -2.0]) + 0.5",
    "rx-180": "b = b_vec",
    "rx-161": "B = rng.normal(size=(3, 2))",
    "rx-188": "b = rng.normal(size=4)",
    "rx-189": "A = rng.normal(size=(5, 3)); B = rng.normal(size=(5, 3))",
    "rx-191": "a = a.astype(float); b = np.ones_like(a)",
    "rx-169": "b = rng.normal(size=a.size)",
    "rx-034": "b = rng.normal(size=a.size)",
    "rx-183": "b = rng.normal(size=a.size)",
    "rx-033": "b = a + 1e-9",
    "rx-182": "b = a + 1e-9",
    "rx-174": "pass",
    "rx-179": "p = np.array([100.0, 101.0, 99.5])",
    "rx-167": "a = np.arange(10)",
    "rx-031": "x = np.arange(3)",
    # pandas
    "rx-002": "process = lambda chunk: None; df.to_csv('data.csv', index=False); path = 'data.csv'",
    "rx-385": "df = df.assign(tags=[['a', 'b'], ['c'], []] * 20)",
    "rx-018": "a, b = df[['price']], df[['qty']]",
    "rx-097": "s1, s2 = {1, 2, 3}, {2, 3, 4}",
    "rx-190": "rows, cols = [0, 2], [1, 3]",
    "rx-192": "df.to_csv('trades.csv', index=False)",
    "rx-160": "a = np.abs(a) + 0.1",
    "rx-010": "df = df[['a', 'b']]; f = abs",
    "rx-011": "df = df[['a', 'b', 'y']]",
    "rx-017": "s = df['ts']",
    "rx-021": "df = df.groupby('ticker').agg({'qty': ['sum', 'max']})",
    "rx-022": "df = df[['a', 'b']].assign(a=lambda d: d['a'].where(d['a'] > 0, np.inf))",
    "rx-020": "left, right = df[['ticker']].head(2), df[['side']].head(2)",
    "rx-025": "s1, s2 = df['a'], df['b']",
    "rx-251": "df = df.set_index('ts')",
    "rx-254": "df = df.set_index('id').drop_duplicates()",
    "rx-259": "df = df.sort_values(['ticker', 'date'])",
    "rx-264": "s = df['ts'].dt.tz_localize('UTC')",
    "rx-265": "df2.loc[0, 'price'] = 0.0",
    "rx-340": "a = df[['date', 'ticker', 'price']]; b = df[['date', 'ticker', 'qty']]",
    "rx-343": "df = df.assign(qty=df['qty_txt'])",
    "rx-348": "s = df.set_index(['date', 'ticker'])['price']",
    "rx-350": "a = pd.DataFrame({'key': [1, 2, 3]}); b = pd.DataFrame({'key': [2]})",
    "rx-351": "a = pd.DataFrame({'key': [1, 2], 'v': [1, 2]}); b = pd.DataFrame({'key': [1, 2], 'v': [3, 4]})",
    "rx-353": "s = df['a']",
    "rx-354": "s = df['a']",
    "rx-366": "s = pd.Series(['31/01/2026', 'bad', '01/02/2026'])",
    "rx-368": "pd.DataFrame({'date': ['2026-01-01'], 'price': [1.0], 'z': [0]}).to_csv('data.csv', sep=';', index=False); path = 'data.csv'",
    "rx-001": "df.to_csv('data.csv', index=False); path = 'data.csv'",
    "rx-369": "s = df['a']",
    "rx-378": "s = s.iloc[::2]",
    "rx-379": "s = s.dropna().iloc[::2]",
    "rx-380": "df = df.set_index('date')",
    "rx-386": "s = df['ticker']",
    "rx-388": "trades = df[['ts', 'ticker', 'qty']]; quotes = df[['ts', 'ticker', 'price']].iloc[::3]",
    "rx-389": "df = df.set_index(['date', 'ticker'])",
    "rx-390": "df = df.set_index(['date', 'ticker'])",
    "rx-391": "s = df.set_index('ts')['price']",
    "rx-394": "a = pd.DataFrame({'v': [1.0, np.nan]}); b = pd.DataFrame({'v': [9.0, 2.0]})",
    "rx-395": "s = pd.Series(['mid', 'low', 'high'])",
    "rx-396": "s = pd.Series([1.0, np.nan, 3.0])",
    "rx-397": "a, b = df.head(2), df.tail(2)",
    "rx-398": "clean = lambda d: d.dropna(); add_features = lambda d, window: d.assign(ma=d['price'].rolling(window, min_periods=1).mean())",
    "rx-505": "df = df.assign(price=df['price'].where(df['a'] > 0))",
    "rx-024": "df = df.assign(x=df['x'].where(df['a'] > 0))",
    "rx-244": "s = df['a']",
    "rx-245": "s = df['side'].map({'buy': 'B', 'sell': 'S'})",
    "rx-258": "s = df['a']",
    # python
    "rx-117": "q = 5",
    "rx-126": "open('data.txt', 'w').write('a\\nb\\n'); path = 'data.txt'",
    "rx-127": "path = 'out.txt'; lines = ['a', 'b']",
    "rx-128": "open('data.csv', 'w').write('a,b\\n1,2\\n'); path = 'data.csv'",
    "rx-129": "open('data.json', 'w').write('{\"a\": 1}'); path = 'data.json'",
    "rx-138": "sorted_xs = list(sorted_xs); x = 4",
    "rx-139": "x = 4",
    "rx-140": "x = 5",
    "rx-141": "x = 1",
    "rx-142": "x = 1",
    "rx-134": "x = 0",
    "rx-136": "x = 4; h = []",
    "rx-137": "a, b = [1, 4], [2, 3]", "rx-083": "rows = [[1, 2], [3, 4]]", "rx-075": "rows = [[1, 2], [3, 4]]", "rx-104": "s = 'AAPL.csv'", "rx-106": "s = 'xAAy'", "rx-407": "s = 'a b  c'",
    "rx-411": "n, m = 2, 3",
    "rx-412": "d, k, x = {}, 'a', 1",
    # plotting
    "rx-042": "fig, ax = plt.subplots()",
    "rx-043": "fig, ax = plt.subplots()",
    "rx-044": "fig, ax = plt.subplots()",
    "rx-045": "df = df[['a', 'b', 'side']].rename(columns={'side': 'target'})",
    # sklearn
}
PLOT = """
fig, ax = plt.subplots()
C = np.corrcoef(rng.normal(size=(50, 3)), rowvar=False)
x = np.arange(20.0); y = x ** 2 + 1; z = np.sqrt(x); lo, hi = y - 1, y + 1; se = np.ones(20)
a = rng.normal(size=200); names, values = ['a', 'b'], [3, 5]
x0, y0 = 5.0, 26.0
"""
SKLEARN = """
from sklearn.datasets import make_classification
X, y = make_classification(n_samples=200, n_features=5, random_state=0)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0)
model = LogisticRegression(max_iter=1000).fit(X_tr, y_tr)
pred = model.predict(X_te)
p = model.predict_proba(X_te)[:, 1]
scores = p
y_true, y_pred = y_te, pred
pipe = make_pipeline(StandardScaler(), LogisticRegression())
"""
STATS = """
x = rng.normal(0.2, 1, 50); y = 0.5 * x + rng.normal(size=50); z = (x - x.mean()) / x.std()
a, b = rng.normal(0, 1, 40), rng.normal(0.3, 2, 30)
before, after = rng.normal(size=20), rng.normal(0.2, 1, 20)
g1, g2, g3 = rng.normal(size=10), rng.normal(size=10), rng.normal(1, 1, 10)
n, x1, x2, n1, n2 = 30, 40, 55, 400, 410
X = rng.normal(size=(50, 2)); yv = X @ [1.0, -1.0] + rng.normal(size=50)
df = pd.DataFrame({'x': x, 'y': (y > 0).astype(int), 'group': ['u', 'v'] * 25,
                   'a': rng.choice(['p', 'q'], 50), 'b': rng.choice(['r', 's'], 50)})
"""
QUANT_PANEL = """
df = pd.DataFrame({'date': np.repeat(pd.date_range('2026-01-01', periods=6, freq='ME'), 10),
                   'ticker': list('ABCDEFGHIJ') * 6, 'score': rng.normal(size=60),
                   'signal': rng.normal(size=60), 'fwd_ret': rng.normal(0, 0.05, 60),
                   'ret': rng.normal(0, 0.01, 60), 'price': rng.uniform(10, 20, 60), 'qty': rng.integers(1, 9, 60),
                   'side': rng.choice(['buy', 'sell'], 60),
                   'ts': pd.date_range('2026-03-02 09:30', periods=60, freq='17s')})
"""
SECTION_FIXTURES = {"numpy": "", "pandas": PANDAS, "python": PYTHON, "plotting": PANDAS + PLOT,
                    "sklearn": SKLEARN, "stats": STATS, "quant": PANDAS + QUANT_PANEL}
NUMPY = """
C = np.corrcoef(rng.normal(size=(50, 3)), rowvar=False)
a = rng.normal(size=12)
b = rng.normal(size=12) > 0
labels = rng.integers(0, 3, 12)
"""
SECTION_FIXTURES["numpy"] = NUMPY
CARD_EXTRA = {  # cards whose answer needs a different y or X than the section default
    "rx-481": "y = yv",
    "rx-040": "y = rng.lognormal(size=200); X = rng.normal(size=(200, 3)); Ridge = Ridge",
    "rx-451": "X, y = rng.normal(size=(100, 3)), rng.normal(size=100); X_tr, X_te, y_tr, y_te = train_test_split(X, y, random_state=0)",
    "rx-452": "model = LinearRegression().fit(X, y)",
    "rx-455": "y, pred = rng.normal(size=20), rng.normal(size=20)",
    "rx-463": "X = X.copy(); X[0, 0] = np.nan",
    "rx-447": "fig = plt.figure()",
    "rx-270": "signal = pos",
}
SKIP = {"rx-193": "needs an Excel file (openpyxl)"}
EXPECT_RAISE = {"rx-117"}   # the answer is a raise statement
IGNORED = ["vert: bool will be deprecated"]   # seaborn internals, same as the harness


def load_cards():
    spec = importlib.util.spec_from_file_location("cards", os.path.join(ROOT, "content", "cards.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.RECALL_EXTRA


def run_card(card):
    ns = {}
    setup = PRELUDE + BASE + SECTION_FIXTURES.get(card["section"], "")
    if card["section"] == "quant" and card["id"] in {"rx-498", "rx-499", "rx-501", "rx-502"}:
        setup += QUANT_PANEL
    if card["section"] == "quant" and card["id"] in {"rx-504"}:
        setup += QUANT_PANEL
    setup += "\n" + OVERRIDES.get(card["id"], "") + "\n" + CARD_EXTRA.get(card["id"], "")
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        cwd = os.getcwd()
        os.chdir(tmp)
        try:
            exec(setup, ns)
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                for msg in IGNORED:
                    warnings.filterwarnings("ignore", message=msg)
                try:
                    exec(card["back"], ns)
                except Exception:
                    if card["id"] not in EXPECT_RAISE:
                        raise
        finally:
            os.chdir(cwd)
            import matplotlib.pyplot as plt
            plt.close("all")


def main(ids):
    cards = load_cards()
    if ids:
        cards = [c for c in cards if c["id"] in ids]
    bad = 0
    for c in cards:
        if c["id"] in SKIP:
            continue
        try:
            run_card(c)
        except Exception:
            bad += 1
            print(f"FAIL {c['id']} ({c['section']}): {c['front']}\n{c['back']}\n"
                  + "".join(traceback.format_exc().splitlines(True)[-3:]))
    skipped = sum(c["id"] in SKIP for c in cards)
    print(f"{len(cards) - bad - skipped}/{len(cards)} cards ran cleanly, {bad} failed, {skipped} skipped")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(set(sys.argv[1:])) else 0)
