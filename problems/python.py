SECTION = "python"

PROBLEMS = [
dict(
    id="py-001",
    title="Top-k tickers by traded quantity, without pandas",
    difficulty="Easy",
    tags=["dicts & counting", "sorting"],
    signature="def solve(trades: list, k: int) -> list:",
    statement="""
`trades` is a list of `(ticker, qty)` tuples, for example `[('AAPL', 100), ('MSFT', 50), ('AAPL', 25)]`. Using plain Python (no pandas), total the quantity per ticker and return the `k` tickers with the largest totals as a list of `(ticker, total)` tuples, sorted by total **descending**, ties broken by ticker **alphabetically**. If there are fewer than `k` tickers, return them all; an empty list of trades gives `[]`.
""",
    setup="""
def make(seed, n=40, k=3, tickers=("AAPL", "MSFT", "NVDA", "AMZN", "META", "TSLA", "GOOG")):
    rng = np.random.default_rng(seed + 40)
    tk = [str(t) for t in rng.choice(tickers, n)]
    qty = [int(q) for q in rng.choice([100, 200, 300, 500], n)]
    return {"trades": list(zip(tk, qty)), "k": k}

EXAMPLE = lambda: make(0, n=12)
""",
    tests="""
TESTS = [
    lambda: make(1, n=200, k=4),
    Test(lambda: {"trades": [("MSFT", 300), ("AAPL", 300), ("NVDA", 500), ("AMZN", 100), ("META", 200),
                             ("AAPL", 100), ("MSFT", 100)], "k": 3}, "tie at the cut-off"),
    Test(lambda: make(2, n=5, k=10, tickers=("AAPL", "MSFT")), "fewer tickers than k"),
    Test(lambda: {"trades": [], "k": 3}, "no trades"),
]
""",
    hint1="Accumulate with `collections.defaultdict(int)`, then `sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))[:k]`.",
    hint2="""
totals = defaultdict(int)
for t, q in trades:
    totals[t] += q
sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
""",
    solution="""
from collections import defaultdict

def solve(trades, k):
    totals = defaultdict(int)
    for ticker, qty in trades:
        totals[ticker] += qty
    return sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
""",
    explanation="""
A sort key can be a tuple: Python compares it element by element, so `(-total, ticker)` sorts totals descending and breaks ties alphabetically in one pass. `Counter.most_common(k)` breaks ties by first appearance instead, which is fine only if the order of ties doesn't matter. `heapq.nsmallest(k, items, key=...)` avoids the full sort when k is small.
""",
    docs=["https://docs.python.org/3/library/collections.html#collections.defaultdict",
          "https://docs.python.org/3/howto/sorting.html"],
    wrong_solutions=[
        dict(code="""
from collections import Counter

def solve(trades, k):
    c = Counter()
    for ticker, qty in trades:
        c[ticker] += qty
    return c.most_common(k)
""", why="most_common breaks ties by first appearance, not alphabetically"),
        dict(code="""
from collections import defaultdict

def solve(trades, k):
    totals = defaultdict(int)
    for ticker, qty in trades:
        totals[ticker] += qty
    return sorted(totals.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)[:k]
""", why="reverse=True also reverses the alphabetical tie-break"),
    ],
),
dict(
    id="py-002",
    title="Parse a raw vendor feed: VWAP per ticker",
    difficulty="Hard",
    tags=["parsing", "dicts & counting"],
    signature="def solve(lines: list) -> tuple:",
    statement="""
A vendor sends trades as text lines, `timestamp,ticker,price,qty`; the first line is that header. Using plain Python (no pandas), compute the volume-weighted average price per ticker, Σ price·qty / Σ qty, over the **valid** lines only. A line is valid when:

- it has exactly 4 comma-separated fields (ignore spaces around each field);
- the ticker is not empty (tickers are case-insensitive: report them in upper case);
- the price is a positive number;
- the quantity is a positive whole number (like `100`).

Blank lines are skipped and are not counted. Return a tuple `(vwap, rejected)`: `vwap` maps each ticker to its VWAP rounded to 4 decimals, and `rejected` is the number of non-blank lines after the header that were not valid.
""",
    setup="""
BAD = [
    "2026-12-01T14:31:00Z,AAPL,N/A,100",
    "2026-12-01T14:31:01Z,MSFT,410.5",
    "2026-12-01T14:31:02Z,NVDA,120.1,0",
    "2026-12-01T14:31:03Z,AMZN,-180.2,50",
    "2026-12-01T14:31:04Z,,190.0,10",
    "2026-12-01T14:31:05Z,AAPL,190.0,10,extra",
    "2026-12-01T14:31:06Z,MSFT,410.0,ten",
    "2026-12-01T14:31:07Z,NVDA,nan,25",
]

def make(seed, n=30, n_bad=8, blanks=2):
    rng = np.random.default_rng(seed + 70)
    base = {"AAPL": 190.0, "MSFT": 410.0, "NVDA": 120.0, "AMZN": 180.0}
    lines = ["timestamp,ticker,price,qty"]
    for i in range(n):
        t = str(rng.choice(list(base)))
        px = round(base[t] * (1 + rng.normal(0, 0.002)), 2)
        q = int(rng.choice([10, 25, 50, 100, 200]))
        tk = t.lower() if rng.random() < 0.15 else t
        sp = " " if rng.random() < 0.2 else ""
        lines.append(f"2026-12-01T14:{30 + i // 60:02d}:{i % 60:02d}Z,{sp}{tk},{px}{sp},{q}")
    for b in rng.permutation(len(BAD))[:n_bad].tolist():
        lines.insert(int(rng.integers(1, len(lines) + 1)), BAD[b])
    for _ in range(blanks):
        lines.insert(int(rng.integers(1, len(lines) + 1)), " " if rng.random() < 0.5 else "")
    return {"lines": lines}

EXAMPLE = lambda: make(0, n=10, n_bad=4, blanks=1)
""",
    tests="""
TESTS = [
    lambda: make(1, n=120, n_bad=8, blanks=3),
    Test(lambda: make(2, n=40, n_bad=0, blanks=0), "clean feed"),
    Test(lambda: {"lines": ["timestamp,ticker,price,qty", "2026-12-01T14:30:00Z,NVDA,nan,25",
                            "2026-12-01T14:30:01Z,nvda,120.00,10", "", "2026-12-01T14:30:02Z, NVDA ,121.00 ,30"]},
         "a 'nan' price and mixed case"),
    Test(lambda: {"lines": ["timestamp,ticker,price,qty"]}, "header only"),
]
""",
    hint1="Loop over `lines[1:]`, `line.split(',')` and `.strip()` each field, convert with `float(...)`/`int(...)` inside `try`/`except ValueError`, and accumulate Σ price·qty and Σ qty in dicts.",
    hint2="""
try:
    _, tk, px, q = (f.strip() for f in line.split(','))
    tk, px, q = tk.upper(), float(px), int(q)
except ValueError:
    tk, px, q = '', 0.0, 0
if not (tk and px > 0 and q > 0): rejected += 1
""",
    solution="""
from collections import defaultdict

def solve(lines):
    num, den, rejected = defaultdict(float), defaultdict(int), 0
    for line in filter(str.strip, lines[1:]):   # skip blank lines
        try:
            _, tk, px, q = (f.strip() for f in line.split(","))
            tk, px, q = tk.upper(), float(px), int(q)
        except ValueError:                       # wrong field count or not a number
            tk, px, q = "", 0.0, 0
        if not (tk and px > 0 and q > 0):
            rejected += 1
            continue
        num[tk] += px * q
        den[tk] += q
    return {t: round(num[t] / den[t], 4) for t in num}, rejected
""",
    explanation="""
Unpacking into exactly four names raises `ValueError` for a wrong field count, just like `float('N/A')` and `int('ten')`, so one `except` covers them. Trap: `float('nan')` parses, and `nan <= 0` is False, so a check written as `px <= 0` lets it through and turns the VWAP into nan; write the condition positively, `px > 0`. Normalize keys (`.upper()`, `.strip()`) before using them in a dict.
""",
    docs=["https://docs.python.org/3/library/stdtypes.html#str.split",
          "https://docs.python.org/3/tutorial/errors.html#handling-exceptions"],
    wrong_solutions=[
        dict(code="""
from collections import defaultdict

def solve(lines):
    num, den, rejected = defaultdict(float), defaultdict(int), 0
    for line in filter(str.strip, lines[1:]):
        try:
            _, tk, px, q = (f.strip() for f in line.split(","))
            tk, px, q = tk.upper(), float(px), int(q)
        except ValueError:
            rejected += 1
            continue
        if not tk or px <= 0 or q <= 0:
            rejected += 1
            continue
        num[tk] += px * q
        den[tk] += q
    return {t: round(num[t] / den[t], 4) for t in num}, rejected
""", why="px <= 0 lets a 'nan' price through"),
        dict(code="""
from collections import defaultdict

def solve(lines):
    num, den, rejected = defaultdict(float), defaultdict(int), 0
    for line in lines[1:]:
        try:
            _, tk, px, q = (f.strip() for f in line.split(","))
            tk, px, q = tk.upper(), float(px), int(q)
        except ValueError:
            tk, px, q = "", 0.0, 0
        if not (tk and px > 0 and q > 0):
            rejected += 1
            continue
        num[tk] += px * q
        den[tk] += q
    return {t: round(num[t] / den[t], 4) for t in num}, rejected
""", why="counts blank lines as rejected"),
        dict(code="""
from collections import defaultdict

def solve(lines):
    num, den, rejected = defaultdict(float), defaultdict(int), 0
    for line in filter(str.strip, lines[1:]):
        try:
            _, tk, px, q = (f.strip() for f in line.split(","))
            px, q = float(px), int(q)
        except ValueError:
            tk, px, q = "", 0.0, 0
        if not (tk and px > 0 and q > 0):
            rejected += 1
            continue
        num[tk] += px * q
        den[tk] += q
    return {t: round(num[t] / den[t], 4) for t in num}, rejected
""", why="does not normalize ticker case"),
        dict(code="""
from collections import defaultdict

def solve(lines):
    tot, cnt, rejected = defaultdict(float), defaultdict(int), 0
    for line in filter(str.strip, lines[1:]):
        try:
            _, tk, px, q = (f.strip() for f in line.split(","))
            tk, px, q = tk.upper(), float(px), int(q)
        except ValueError:
            tk, px, q = "", 0.0, 0
        if not (tk and px > 0 and q > 0):
            rejected += 1
            continue
        tot[tk] += px
        cnt[tk] += 1
    return {t: round(tot[t] / cnt[t], 4) for t in tot}, rejected
""", why="simple average of prices, not volume-weighted"),
    ],
),
dict(
    id="py-003",
    title="Running median of a stream",
    difficulty="Hard",
    tags=["heaps"],
    signature="def solve(values: list) -> list:",
    statement="""
Prices arrive one at a time. After each new value, report the median of all values seen so far (for an even count, the average of the two middle values). Return the list of running medians, one per input value; an empty input gives `[]`.

Aim for O(log n) work per new value: re-sorting everything each time is too slow on the large hidden test.
""",
    setup="""
def make(seed, n, kind="normal"):
    rng = np.random.default_rng(seed + 11)
    if kind == "normal":
        v = rng.normal(100, 5, n)
    elif kind == "trend":
        v = 100 + np.arange(n) * 0.5 + rng.normal(0, 1, n)
    else:
        v = rng.choice([99.5, 100.0, 100.5], n)
    return {"values": [float(x) for x in np.round(v, 2)]}

EXAMPLE = lambda: {"values": [5.0, 1.0, 3.0, 3.0, 8.0, 2.0, 9.0]}
""",
    tests="""
TESTS = [
    lambda: make(1, 200),
    Test(lambda: make(2, 60, "ties"), "many repeated values"),
    Test(lambda: make(3, 100, "trend"), "increasing stream"),
    Test(lambda: {"values": []}, "empty stream"),
    Test(lambda: make(4, 8000), "8,000 values", timed=True),
]
""",
    hint1="Keep two heaps: `heapq.heappush(lo, -x)` for the lower half (a max-heap via negation) and `heapq.heappush(hi, x)` for the upper half; rebalance with `heapq.heappop` so their sizes differ by at most one.",
    hint2="""
if lo and x > -lo[0]: heapq.heappush(hi, x)
else: heapq.heappush(lo, -x)
if len(lo) > len(hi) + 1: heapq.heappush(hi, -heapq.heappop(lo))
elif len(hi) > len(lo): heapq.heappush(lo, -heapq.heappop(hi))
med = -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
""",
    solution="""
import heapq

def solve(values):
    lo, hi, out = [], [], []          # lo: lower half, negated (max-heap); hi: upper half
    for x in values:
        if lo and x > -lo[0]:
            heapq.heappush(hi, x)
        else:
            heapq.heappush(lo, -x)
        if len(lo) > len(hi) + 1:
            heapq.heappush(hi, -heapq.heappop(lo))
        elif len(hi) > len(lo):
            heapq.heappush(lo, -heapq.heappop(hi))
        out.append(-lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2)
    return out
""",
    explanation="""
`heapq` only provides a min-heap, so the lower half stores negated values to act as a max-heap. Invariant: every value in `lo` ≤ every value in `hi`, and `lo` holds the extra element when the count is odd, so the median is at the top of the heaps. `bisect.insort` into a sorted list is a fine simpler answer at this size (its insert is O(n) but fast); re-sorting each prefix is O(n² log n). Streaming medians over limited memory call for approximate quantile sketches.
""",
    docs=["https://docs.python.org/3/library/heapq.html",
          "https://docs.python.org/3/library/bisect.html#bisect.insort"],
    wrong_solutions=[
        dict(code="""
def solve(values):
    out = []
    for i in range(len(values)):
        s = sorted(values[:i + 1])
        n = len(s)
        out.append(s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2)
    return out
""", why="re-sorts every prefix: O(n² log n)"),
        dict(code="""
import bisect

def solve(values):
    s, out = [], []
    for x in values:
        bisect.insort(s, x)
        out.append(s[len(s) // 2])
    return out
""", why="for an even count, takes the upper middle value instead of the average"),
        dict(code="""
import heapq

def solve(values):
    lo, hi, out = [], [], []
    for x in values:
        heapq.heappush(lo, -x)
        if len(lo) > len(hi) + 1:
            heapq.heappush(hi, -heapq.heappop(lo))
        out.append(-lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2)
    return out
""", why="never moves values back from hi: the halves are not ordered"),
    ],
),
]
