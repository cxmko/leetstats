"""Flashcard content.

RECALL_EXTRA: recall cards for common syntax not covered by a problem
(front = one-line task, back = the idiomatic one-liner). One recall card per
problem is generated automatically from its title (or `recall`) and Hint 2
(its level follows the problem: Easy -> basics, Medium -> core, Hard -> advanced).

Every card has a `level` ("basics", "core" or "advanced") and a short `topic`;
the Flashcards page filters decks by type, level and section.
Run `python tools/check_cards.py` after adding or editing a recall card: it executes
every answer against small fixtures. ESSENTIALS_ORDER (bottom) sets the study order.

PREDICT: predict-the-output cards. `code` runs at build time (like a REPL
cell: the repr of a final expression is shown, after anything printed) and
the captured output becomes the answer, so answers are never written by hand.
Keep snippets tiny and focused on one gotcha. `note` explains the answer.
"""

RECALL_EXTRA = [
    dict(id="rx-001", section="pandas", level="core", topic="io", front="Read only the first 1,000 rows of a big CSV", back="pd.read_csv(path, nrows=1000)"),
    dict(id="rx-002", section="pandas", level="advanced", topic="io", front="Process a huge CSV in chunks of 100k rows", back="for chunk in pd.read_csv(path, chunksize=100_000):\n    process(chunk)"),
    dict(id="rx-003", section="pandas", level="basics", topic="io", front="Write a DataFrame to CSV without the index", back="df.to_csv('out.csv', index=False)"),
    dict(id="rx-004", section="pandas", level="basics", topic="columns", front="Rename some columns", back="df.rename(columns={'old': 'new'})"),
    dict(id="rx-005", section="pandas", level="core", topic="columns", front="Normalize all column names to snake_case", back="df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')"),
    dict(id="rx-006", section="pandas", level="basics", topic="columns", front="Drop two columns", back="df.drop(columns=['a', 'b'])"),
    dict(id="rx-007", section="pandas", level="core", topic="columns", front="Keep only the numeric columns", back="df.select_dtypes(include='number')"),
    dict(id="rx-008", section="pandas", level="basics", topic="index", front="Move a column into the index, and back", back="df.set_index('id')\ndf.reset_index()"),
    dict(id="rx-009", section="pandas", level="advanced", topic="inspection", front="Memory usage including string contents", back="df.info(memory_usage='deep')"),
    dict(id="rx-010", section="pandas", level="core", topic="column ops", front="Apply a function element-wise to a whole DataFrame (pandas >= 2.1)", back="df.map(f)   # formerly applymap"),
    dict(id="rx-011", section="pandas", level="advanced", topic="statistics", front="Correlation of every column with the target", back="df.corrwith(df['y'])"),
    dict(id="rx-012", section="pandas", level="basics", topic="sampling", front="Reproducible 10% sample of the rows", back="df.sample(frac=0.1, random_state=0)"),
    dict(id="rx-013", section="pandas", level="core", topic="sampling", front="Shuffle all rows", back="df.sample(frac=1, random_state=0).reset_index(drop=True)"),
    dict(id="rx-014", section="pandas", level="core", topic="group-wise ops", front="Lag a column by one row within each group", back="df.groupby('id')['x'].shift(1)"),
    dict(id="rx-015", section="pandas", level="advanced", topic="dates & times", front="ISO week number of a datetime column", back="df['ts'].dt.isocalendar().week"),
    dict(id="rx-016", section="pandas", level="core", topic="dates & times", front="Floor timestamps to the hour", back="df['ts'].dt.floor('h')"),
    dict(id="rx-017", section="pandas", level="core", topic="dates & times", front="Make naive timestamps UTC, then show them in Paris time", back="s.dt.tz_localize('UTC').dt.tz_convert('Europe/Paris')"),
    dict(id="rx-018", section="pandas", level="core", topic="combining", front="Glue two frames side by side on the index", back="pd.concat([a, b], axis=1)"),
    dict(id="rx-019", section="pandas", level="core", topic="combining", front="Join another frame on the index", back="left.join(right, how='left')"),
    dict(id="rx-020", section="pandas", level="advanced", topic="combining", front="All combinations of two tables (cross join)", back="left.merge(right, how='cross')"),
    dict(id="rx-021", section="pandas", level="advanced", topic="aggregation", front="Flatten MultiIndex columns after an aggregation", back="df.columns = ['_'.join(map(str, c)) for c in df.columns]"),
    dict(id="rx-022", section="pandas", level="core", topic="missing data", front="Replace +/-inf with NaN everywhere", back="df.replace([np.inf, -np.inf], np.nan)"),
    dict(id="rx-023", section="pandas", level="basics", topic="missing data", front="Rows that have at least one missing value", back="df[df.isna().any(axis=1)]"),
    dict(id="rx-024", section="pandas", level="core", topic="missing data", front="Forward-fill within each group", back="df.groupby('id')['x'].ffill()"),
    dict(id="rx-025", section="pandas", level="advanced", topic="time series", front="60-day rolling correlation between two series", back="s1.rolling(60).corr(s2)"),
    dict(id="rx-026", section="pandas", level="core", topic="aggregation", front="Several aggregations of one column, as columns", back="df.groupby('g')['x'].agg(['mean', 'std', 'count'])"),
    dict(id="rx-027", section="pandas", level="basics", topic="column ops", front="Percentage of the column total per row", back="df['x'] / df['x'].sum()"),
    dict(id="rx-028", section="numpy", level="core", topic="indexing", front="Indices where a condition holds", back="np.flatnonzero(x > 0)"),
    dict(id="rx-029", section="numpy", level="core", topic="array creation", front="Repeat each element 3 times / the whole array 3 times", back="np.repeat(a, 3)\nnp.tile(a, 3)"),
    dict(id="rx-030", section="numpy", level="basics", topic="reductions", front="Column index of each row's maximum", back="X.argmax(axis=1)"),
    dict(id="rx-031", section="numpy", level="core", topic="io", front="Save and reload an array", back="np.save('x.npy', x)\nx = np.load('x.npy')"),
    dict(id="rx-032", section="numpy", level="basics", topic="random sampling", front="Reproducible random normals without global state", back="rng = np.random.default_rng(42)\nrng.normal(size=5)"),
    dict(id="rx-033", section="numpy", level="core", topic="comparison", front="Check two float arrays are equal within tolerance", back="np.allclose(a, b, rtol=1e-5, atol=1e-8)"),
    dict(id="rx-034", section="numpy", level="basics", topic="combining", front="Concatenate along rows / columns", back="np.concatenate([a, b], axis=0)\nnp.hstack([a, b])"),
    dict(id="rx-035", section="sklearn", level="core", topic="persistence", front="Save a fitted model and load it back", back="joblib.dump(model, 'model.joblib')\nmodel = joblib.load('model.joblib')"),
    dict(id="rx-036", section="sklearn", level="advanced", topic="pipelines", front="List every tunable parameter name of a pipeline", back="pipe.get_params().keys()"),
    dict(id="rx-037", section="sklearn", level="core", topic="metrics", front="Macro-averaged F1 for multiclass", back="f1_score(y_true, y_pred, average='macro')"),
    dict(id="rx-038", section="sklearn", level="core", topic="metrics", front="Accuracy that isn't fooled by class imbalance", back="balanced_accuracy_score(y_true, y_pred)"),
    dict(id="rx-039", section="sklearn", level="advanced", topic="probabilities", front="Calibrate a classifier's probabilities", back="CalibratedClassifierCV(model, method='isotonic', cv=5)"),
    dict(id="rx-040", section="sklearn", level="advanced", topic="targets", front="Model a skewed target on the log scale (and predict back in original units)", back="TransformedTargetRegressor(regressor=Ridge(), func=np.log1p, inverse_func=np.expm1)"),
    dict(id="rx-041", section="sklearn", level="core", topic="metrics", front="Area under the precision-recall curve", back="average_precision_score(y_true, scores)"),
    dict(id="rx-042", section="plotting", level="basics", topic="figures", front="Save a figure for a report", back="fig.savefig('plot.png', dpi=150, bbox_inches='tight')"),
    dict(id="rx-043", section="plotting", level="core", topic="axes", front="Rotate the x tick labels by 45 degrees", back="ax.tick_params(axis='x', labelrotation=45)"),
    dict(id="rx-044", section="plotting", level="basics", topic="axes", front="Set both axis limits at once", back="ax.set(xlim=(0, 10), ylim=(0, 1))"),
    dict(id="rx-045", section="plotting", level="core", topic="seaborn", front="Pairwise scatter matrix coloured by a class", back="sns.pairplot(df, hue='target')"),
    dict(id="rx-046", section="plotting", level="core", topic="layout", front="Avoid overlapping labels in a multi-panel figure", back="fig, axes = plt.subplots(2, 2, layout='constrained')"),
    dict(id="rx-047", section="stats", level="core", topic="regression", front="OLS with a categorical regressor via a formula", back="smf.ols('y ~ x + C(group)', data=df).fit()"),
    dict(id="rx-048", section="stats", level="basics", topic="hypothesis testing", front="One-sample t-test that the mean is 0", back="stats.ttest_1samp(x, popmean=0)"),
    dict(id="rx-049", section="stats", level="core", topic="hypothesis testing", front="Non-parametric test that two samples differ", back="stats.mannwhitneyu(a, b)"),
    dict(id="rx-050", section="stats", level="advanced", topic="hypothesis testing", front="Two-proportion z-test for conversion rates", back="from statsmodels.stats.proportion import proportions_ztest\nproportions_ztest(count=[x1, x2], nobs=[n1, n2])"),
    # ------------------------------------------------------------ python (new)
    dict(id="rx-051", section='python', level='basics', topic='lists', front='Last element of a list',
         back='xs[-1]'),
    dict(id="rx-052", section='python', level='basics', topic='lists', front='Last three elements of a list',
         back='xs[-3:]'),
    dict(id="rx-053", section='python', level='basics', topic='lists', front='Every second element, starting at index 1',
         back='xs[1::2]'),
    dict(id="rx-054", section='python', level='basics', topic='lists', front='A reversed copy of a list',
         back='xs[::-1]   # or list(reversed(xs))'),
    dict(id="rx-055", section='python', level='basics', topic='lists', front='Add one item to a list, then several',
         back='xs.append(10)\nxs.extend([11, 12])'),
    dict(id="rx-056", section='python', level='basics', topic='lists', front='Insert an item at the front of a list',
         back='xs.insert(0, 99)'),
    dict(id="rx-057", section='python', level='basics', topic='lists', front='Remove and return the last item of a list',
         back='xs.pop()'),
    dict(id="rx-058", section='python', level='basics', topic='lists', front='Remove the first occurrence of a value from a list',
         back='xs.remove(1)   # ValueError if absent'),
    dict(id="rx-059", section='python', level='basics', topic='lists', front='Position of the first occurrence of a value',
         back='xs.index(5)'),
    dict(id="rx-060", section='python', level='basics', topic='lists', front='How many times a value appears in a list',
         back='xs.count(1)'),
    dict(id="rx-061", section='python', level='basics', topic='lists', front='Sum, min, max and mean of a list without NumPy',
         back='sum(xs), min(xs), max(xs), sum(xs) / len(xs)'),
    dict(id="rx-062", section='python', level='basics', topic='lists', front='Position of the largest value in a list',
         back='xs.index(max(xs))'),
    dict(id="rx-063", section='python', level='basics', topic='lists', front='Is any / is every element positive?',
         back='any(x > 0 for x in xs)\nall(x > 0 for x in xs)'),
    dict(id="rx-064", section='python', level='basics', topic='lists', front='Split a list into its first element and the rest',
         back='first, *rest = xs'),
    dict(id="rx-065", section='python', level='basics', topic='lists', front='Split a list into chunks of size k',
         back='[xs[i:i + k] for i in range(0, len(xs), k)]'),
    dict(id="rx-066", section='python', level='basics', topic='lists', front='Shallow copy of a list',
         back='ys = xs.copy()   # or xs[:]'),
    dict(id="rx-067", section='python', level='basics', topic='sorting', front='Sort a list in place, largest first',
         back='xs.sort(reverse=True)'),
    dict(id="rx-068", section='python', level='basics', topic='sorting', front='Sorted copy of words by length',
         back='sorted(words, key=len)'),
    dict(id="rx-069", section='python', level='basics', topic='sorting', front='Sort strings ignoring case',
         back='sorted(words, key=str.lower)'),
    dict(id="rx-070", section='python', level='basics', topic='sorting', front='Sort (name, score) pairs by score',
         back='sorted(pairs, key=lambda p: p[1])'),
    dict(id="rx-071", section='python', level='core', topic='sorting', front='Sort records by score descending, then name ascending',
         back="sorted(rows, key=lambda r: (-r['score'], r['name']))"),
    dict(id="rx-072", section='python', level='core', topic='sorting', front='Sort a dict by value, largest first',
         back='dict(sorted(d.items(), key=lambda kv: kv[1], reverse=True))'),
    dict(id="rx-073", section='python', level='advanced', topic='sorting', front="Sort by name descending, then score ascending (a string key can't be negated)",
         back="rows.sort(key=lambda r: r['score'])                # secondary key first\nrows.sort(key=lambda r: r['name'], reverse=True)   # stable: ties keep the score order"),
    dict(id="rx-074", section='python', level='basics', topic='comprehensions', front='Squares of the even numbers in a list',
         back='[x * x for x in xs if x % 2 == 0]'),
    dict(id="rx-075", section='python', level='basics', topic='comprehensions', front='Flatten a list of lists',
         back='[x for row in rows for x in row]'),
    dict(id="rx-076", section='python', level='basics', topic='comprehensions', front='Dict from words to their lengths',
         back='{w: len(w) for w in words}'),
    dict(id="rx-077", section='python', level='basics', topic='comprehensions', front='Set of the first letters of some words',
         back='{w[0] for w in words}'),
    dict(id="rx-078", section='python', level='basics', topic='iteration', front='Loop with index and value, counting from 1',
         back='for i, x in enumerate(xs, start=1):\n    print(i, x)'),
    dict(id="rx-079", section='python', level='basics', topic='iteration', front='Walk two lists in parallel',
         back='for a_i, b_i in zip(a, b):\n    print(a_i, b_i)'),
    dict(id="rx-080", section='python', level='basics', topic='iteration', front='List of 0, 3, 6, 9',
         back='list(range(0, 10, 3))'),
    dict(id="rx-081", section='python', level='core', topic='iteration', front='Consecutive pairs (x0, x1), (x1, x2), ...',
         back='list(zip(xs, xs[1:]))   # or itertools.pairwise(xs)'),
    dict(id="rx-082", section='python', level='core', topic='iteration', front='First item matching a condition, or None',
         back='next((x for x in xs if x > 4), None)'),
    dict(id="rx-083", section='python', level='core', topic='iteration', front='Transpose a list of lists',
         back='[list(col) for col in zip(*rows)]'),
    dict(id="rx-084", section='python', level='core', topic='itertools', front='Running total of a list',
         back='list(itertools.accumulate(xs))'),
    dict(id="rx-085", section='python', level='core', topic='itertools', front="All pairs of distinct elements (order doesn't matter)",
         back='list(itertools.combinations(xs, 2))'),
    dict(id="rx-086", section='python', level='core', topic='itertools', front='Every (a, b) pair from two lists',
         back='list(itertools.product(a, b))'),
    dict(id="rx-087", section='python', level='core', topic='itertools', front='Lengths of runs of equal consecutive values',
         back='[(k, len(list(g))) for k, g in itertools.groupby(xs)]'),
    dict(id="rx-088", section='python', level='core', topic='itertools', front='Iterate over several lists one after another',
         back='for x in itertools.chain(a, b):\n    print(x)'),
    dict(id="rx-089", section='python', level='basics', topic='dicts', front='Look up a key with a default',
         back="d.get('z', 0)"),
    dict(id="rx-090", section='python', level='basics', topic='dicts', front='Count occurrences with a plain dict',
         back='counts = {}\nfor w in words:\n    counts[w] = counts.get(w, 0) + 1'),
    dict(id="rx-091", section='python', level='basics', topic='dicts', front="Loop over a dict's keys and values",
         back='for k, v in d.items():\n    print(k, v)'),
    dict(id="rx-092", section='python', level='basics', topic='dicts', front='Key with the largest value',
         back='max(d, key=d.get)'),
    dict(id="rx-093", section='python', level='basics', topic='dicts', front='Remove a key if present, without an error',
         back="d.pop('z', None)"),
    dict(id="rx-094", section='python', level='basics', topic='dicts', front='Swap keys and values',
         back='{v: k for k, v in d.items()}'),
    dict(id="rx-095", section='python', level='basics', topic='dicts', front='Merge two dicts (the right one wins on clashes)',
         back='{**d1, **d2}   # or d1 | d2'),
    dict(id="rx-096", section='python', level='basics', topic='sets', front='Remove duplicates, keeping first-seen order',
         back='list(dict.fromkeys(xs))'),
    dict(id="rx-097", section='python', level='basics', topic='sets', front='Intersection, union and difference of two sets',
         back='s1 & s2, s1 | s2, s1 - s2'),
    dict(id="rx-098", section='python', level='core', topic='counting', front='Count words and get the three most common',
         back='from collections import Counter\nCounter(words).most_common(3)'),
    dict(id="rx-099", section='python', level='core', topic='counting', front='Group items into lists by a key',
         back='from collections import defaultdict\ngroups = defaultdict(list)\nfor w in words:\n    groups[len(w)].append(w)'),
    dict(id="rx-100", section='python', level='core', topic='counting', front='Sum quantities per ticker',
         back='from collections import defaultdict\ntotals = defaultdict(int)\nfor ticker, qty in trades:\n    totals[ticker] += qty'),
    dict(id="rx-101", section='python', level='basics', topic='strings', front='Split on commas and strip the spaces',
         back="[p.strip() for p in s.split(',')]"),
    dict(id="rx-102", section='python', level='basics', topic='strings', front="Join words with ', '",
         back="', '.join(words)"),
    dict(id="rx-103", section='python', level='basics', topic='strings', front='Upper, lower and title case',
         back='s.upper(), s.lower(), s.title()'),
    dict(id="rx-104", section='python', level='basics', topic='strings', front='Does a string start / end with something?',
         back="s.startswith('AA'), s.endswith('.csv')"),
    dict(id="rx-105", section='python', level='basics', topic='strings', front='Replace every occurrence of a substring',
         back="s.replace(',', ';')"),
    dict(id="rx-106", section='python', level='basics', topic='strings', front='Is a substring present?',
         back="'AA' in s"),
    dict(id="rx-107", section='python', level='basics', topic='strings', front='Number with 2 decimals and thousands separators',
         back="f'{x:,.2f}'"),
    dict(id="rx-108", section='python', level='basics', topic='strings', front='A ratio as a percentage with 1 decimal',
         back="f'{r:.1%}'"),
    dict(id="rx-109", section='python', level='basics', topic='strings', front='Integer padded with zeros to width 3',
         back="f'{i:03d}'"),
    dict(id="rx-110", section='python', level='basics', topic='strings', front='Right-align a value in a column 8 wide',
         back="f'{x:>8}'"),
    dict(id="rx-111", section='python', level='core', topic='strings', front='All the numbers in a string, as floats',
         back="[float(m) for m in re.findall(r'-?\\d+(?:\\.\\d+)?', s)]"),
    dict(id="rx-112", section='python', level='core', topic='strings', front='Split a string on several separators',
         back="re.split(r'[;,\\s]+', s)"),
    dict(id="rx-113", section='python', level='basics', topic='basics', front='Quotient and remainder at once',
         back='q, r = divmod(17, 5)   # 3, 2'),
    dict(id="rx-114", section='python', level='basics', topic='basics', front='Swap two variables',
         back='a, b = b, a'),
    dict(id="rx-115", section='python', level='basics', topic='basics', front='One-line if/else expression',
         back="label = 'pos' if x > 0 else 'neg'"),
    dict(id="rx-116", section='python', level='basics', topic='basics', front="Convert text to a number, or None if it isn't one",
         back='try:\n    v = float(text)\nexcept ValueError:\n    v = None'),
    dict(id="rx-117", section='python', level='basics', topic='basics', front='Raise an error with a helpful message',
         back="raise ValueError(f'quantity must be positive, got {q}')"),
    dict(id="rx-118", section='python', level='basics', topic='functions', front='Function with a default argument and a keyword-only flag',
         back='def f(x, n=10, *, verbose=False):\n    ...'),
    dict(id="rx-119", section='python', level='basics', topic='functions', front='Anonymous function that squares its input',
         back='lambda x: x ** 2'),
    dict(id="rx-120", section='python', level='core', topic='functions', front='Avoid a mutable default argument',
         back='def add(x, acc=None):\n    acc = [] if acc is None else acc\n    acc.append(x)\n    return acc'),
    dict(id="rx-121", section='python', level='core', topic='functions', front='Generator that yields the squares of 0..n-1',
         back='def squares(n):\n    for i in range(n):\n        yield i * i'),
    dict(id="rx-122", section='python', level='core', topic='functions', front='Cache a slow recursive function',
         back='@functools.lru_cache(maxsize=None)\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)'),
    dict(id="rx-123", section='python', level='core', topic='classes', front='A record type with named fields',
         back='from dataclasses import dataclass\n\n@dataclass\nclass Trade:\n    ticker: str\n    qty: int\n    price: float'),
    dict(id="rx-124", section='python', level='core', topic='classes', front='A lightweight immutable record',
         back="from collections import namedtuple\nTrade = namedtuple('Trade', ['ticker', 'qty', 'price'])"),
    dict(id="rx-125", section='python', level='core', topic='classes', front='Class with an __init__ and a readable repr',
         back="class Order:\n    def __init__(self, ticker, qty):\n        self.ticker, self.qty = ticker, qty\n\n    def __repr__(self):\n        return f'Order({self.ticker!r}, {self.qty})'"),
    dict(id="rx-126", section='python', level='basics', topic='files', front='Read a text file line by line',
         back="with open(path) as f:\n    for line in f:\n        print(line.rstrip('\\n'))"),
    dict(id="rx-127", section='python', level='basics', topic='files', front='Write lines to a text file',
         back="with open(path, 'w') as f:\n    f.write('\\n'.join(lines))"),
    dict(id="rx-128", section='python', level='core', topic='files', front='Read a CSV into a list of dicts without pandas',
         back="import csv\nwith open(path, newline='') as f:\n    rows = list(csv.DictReader(f))"),
    dict(id="rx-129", section='python', level='core', topic='files', front='Load and save JSON',
         back="import json\nwith open(path) as f:\n    data = json.load(f)\nwith open(path, 'w') as f:\n    json.dump(data, f, indent=2)"),
    dict(id="rx-130", section='python', level='core', topic='dates', front='Parse an ISO timestamp and format it',
         back="from datetime import datetime\nt = datetime.fromisoformat('2026-12-01T14:30:00')\nt.strftime('%Y-%m-%d %H:%M')"),
    dict(id="rx-131", section='python', level='core', topic='dates', front='Three days later, and the gap between two datetimes in hours',
         back='from datetime import timedelta\nt + timedelta(days=3)\n(t2 - t1).total_seconds() / 3600'),
    dict(id="rx-132", section='python', level='core', topic='basics', front='Time a block of code',
         back='t0 = time.perf_counter()\n...\nelapsed = time.perf_counter() - t0'),
    dict(id="rx-133", section='python', level='core', topic='basics', front='Deep copy of a nested list',
         back='copy.deepcopy(nested)'),
    dict(id="rx-134", section='python', level='core', topic='heaps', front='Push to and pop from a min-heap',
         back='heapq.heappush(h, x)\nsmallest = heapq.heappop(h)'),
    dict(id="rx-135", section='python', level='core', topic='heaps', front='The 3 largest values without sorting everything',
         back='heapq.nlargest(3, xs)'),
    dict(id="rx-136", section='python', level='core', topic='heaps', front='Max-heap with heapq',
         back='heapq.heappush(h, -x)\nlargest = -heapq.heappop(h)'),
    dict(id="rx-137", section='python', level='advanced', topic='heaps', front='Merge several already-sorted lists',
         back='list(heapq.merge(a, b))'),
    dict(id="rx-138", section='python', level='core', topic='bisect', front='Insert into a sorted list, keeping it sorted',
         back='bisect.insort(sorted_xs, x)'),
    dict(id="rx-139", section='python', level='core', topic='bisect', front='Where would x go in a sorted list?',
         back='bisect.bisect_left(sorted_xs, x)'),
    dict(id="rx-140", section='python', level='advanced', topic='bisect', front='Is x in a sorted list? (binary search)',
         back='i = bisect.bisect_left(sorted_xs, x)\nfound = i < len(sorted_xs) and sorted_xs[i] == x'),
    dict(id="rx-141", section='python', level='core', topic='deque', front='Queue with fast pops from the left',
         back='from collections import deque\nq = deque()\nq.append(x)\nfirst = q.popleft()'),
    dict(id="rx-142", section='python', level='core', topic='deque', front='Keep only the last 5 values seen',
         back='from collections import deque\nwindow = deque(maxlen=5)\nwindow.append(x)'),
    # ------------------------------------------------------------ numpy (new)
    dict(id="rx-143", section='numpy', level='basics', topic='array creation', front='Array from a list',
         back='np.array([1, 2, 3])'),
    dict(id="rx-144", section='numpy', level='basics', topic='array creation', front='Zeros and ones of shape (3, 4)',
         back='np.zeros((3, 4)), np.ones((3, 4))'),
    dict(id="rx-145", section='numpy', level='basics', topic='array creation', front='0, 1, ..., 9 and 5 evenly spaced points in [0, 1]',
         back='np.arange(10)\nnp.linspace(0, 1, 5)'),
    dict(id="rx-146", section='numpy', level='basics', topic='array creation', front='3x3 identity matrix',
         back='np.eye(3)'),
    dict(id="rx-147", section='numpy', level='basics', topic='inspection', front='Shape, number of dimensions and dtype of an array',
         back='X.shape, X.ndim, X.dtype'),
    dict(id="rx-148", section='numpy', level='basics', topic='reshaping', front='12 values as a 3x4 matrix',
         back='np.arange(12).reshape(3, 4)'),
    dict(id="rx-149", section='numpy', level='basics', topic='reshaping', front='Flatten a matrix to 1-D',
         back='X.ravel()   # a view when possible; X.flatten() always copies'),
    dict(id="rx-150", section='numpy', level='basics', topic='reshaping', front='Transpose a matrix',
         back='X.T'),
    dict(id="rx-151", section='numpy', level='basics', topic='indexing', front='First row and first column of a matrix',
         back='X[0], X[:, 0]'),
    dict(id="rx-152", section='numpy', level='basics', topic='indexing', front='Elements greater than 0',
         back='a[a > 0]'),
    dict(id="rx-153", section='numpy', level='basics', topic='indexing', front='Elements between 0 and 1 (two conditions)',
         back='a[(a > 0) & (a < 1)]'),
    dict(id="rx-154", section='numpy', level='basics', topic='reductions', front='How many elements are positive, and what share',
         back='(a > 0).sum(), (a > 0).mean()'),
    dict(id="rx-155", section='numpy', level='basics', topic='reductions', front='Column means and row sums of a matrix',
         back='X.mean(axis=0), X.sum(axis=1)'),
    dict(id="rx-156", section='numpy', level='basics', topic='reductions', front='Sample standard deviation (n - 1)',
         back='a.std(ddof=1)'),
    dict(id="rx-157", section='numpy', level='basics', topic='reductions', front='5th and 95th percentiles',
         back='np.percentile(a, [5, 95])'),
    dict(id="rx-158", section='numpy', level='basics', topic='conditional logic', front='Replace negative values with 0',
         back='np.where(a < 0, 0, a)   # or np.maximum(a, 0)'),
    dict(id="rx-159", section='numpy', level='basics', topic='conditional logic', front='Clip values to [0, 1]',
         back='np.clip(a, 0, 1)'),
    dict(id="rx-160", section='numpy', level='basics', topic='math', front='Element-wise exp, log and square root',
         back='np.exp(a), np.log(a), np.sqrt(a)'),
    dict(id="rx-161", section='numpy', level='basics', topic='math', front='Matrix product',
         back='A @ B'),
    dict(id="rx-162", section='numpy', level='basics', topic='missing data', front='Mean ignoring NaN, and how many NaN there are',
         back='np.nanmean(a), np.isnan(a).sum()'),
    dict(id="rx-163", section='numpy', level='basics', topic='sorting & ranking', front='Sort ascending, and descending',
         back='np.sort(a), np.sort(a)[::-1]'),
    dict(id="rx-164", section='numpy', level='basics', topic='set operations', front='Unique values and their counts',
         back='np.unique(a, return_counts=True)'),
    dict(id="rx-165", section='numpy', level='basics', topic='cumulative ops', front='Running sum and growth of 1 under returns r',
         back='np.cumsum(a)\nnp.cumprod(1 + r)'),
    dict(id="rx-166", section='numpy', level='basics', topic='random sampling', front='Seeded generator: 5 uniforms and a 3x2 normal matrix',
         back='rng = np.random.default_rng(0)\nrng.random(5)\nrng.normal(0, 1, size=(3, 2))'),
    dict(id="rx-167", section='numpy', level='basics', topic='random sampling', front='5 random integers from 0 to 9 and 3 items without replacement',
         back='rng.integers(0, 10, size=5)\nrng.choice(a, size=3, replace=False)'),
    dict(id="rx-168", section='numpy', level='basics', topic='dtypes', front='Convert an array to integers / floats',
         back='a.astype(int), a.astype(float)'),
    dict(id="rx-169", section='numpy', level='basics', topic='combining', front='Two 1-D arrays as the columns of a matrix',
         back='np.column_stack([a, b])'),
    dict(id="rx-170", section='numpy', level='core', topic='statistics', front='Correlation and covariance matrices of the columns',
         back='np.corrcoef(X, rowvar=False)\nnp.cov(X, rowvar=False)'),
    dict(id="rx-171", section='numpy', level='core', topic='broadcasting', front='Turn a 1-D array into a column vector',
         back='a[:, None]   # same as a[:, np.newaxis]'),
    dict(id="rx-172", section='numpy', level='core', topic='broadcasting', front='Make each row sum to 1',
         back='X / X.sum(axis=1, keepdims=True)'),
    dict(id="rx-173", section='numpy', level='core', topic='broadcasting', front='z-score every column',
         back='(X - X.mean(axis=0)) / X.std(axis=0)'),
    dict(id="rx-174", section='numpy', level='core', topic='indexing', front="Row and column of a matrix's maximum",
         back='np.unravel_index(X.argmax(), X.shape)'),
    dict(id="rx-175", section='numpy', level='core', topic='sorting & ranking', front='Indices of the k largest values (in any order)',
         back='np.argpartition(a, -k)[-k:]'),
    dict(id="rx-176", section='numpy', level='core', topic='sorting & ranking', front='0-based rank of each element',
         back='a.argsort().argsort()'),
    dict(id="rx-177", section='numpy', level='core', topic='conditional logic', front='Vectorized if / elif / else',
         back='np.select([a < 0, a == 0], [-1, 0], default=1)'),
    dict(id="rx-178", section='numpy', level='core', topic='cumulative ops', front='Running maximum',
         back='np.maximum.accumulate(a)'),
    dict(id="rx-179", section='numpy', level='core', topic='math', front='Log returns from a price array',
         back='np.diff(np.log(p))'),
    dict(id="rx-180", section='numpy', level='core', topic='linear algebra', front='Solve A x = b',
         back='np.linalg.solve(A, b)'),
    dict(id="rx-181", section='numpy', level='core', topic='linear algebra', front='Slope and intercept of a straight-line fit',
         back='slope, intercept = np.polyfit(x, y, 1)'),
    dict(id="rx-182", section='numpy', level='core', topic='comparison', front="Element-wise 'equal within tolerance'",
         back='np.isclose(a, b)'),
    dict(id="rx-183", section='numpy', level='core', topic='combining', front='Stack arrays along a new first axis',
         back='np.stack([a, b])   # shape (2, n)'),
    dict(id="rx-184", section='numpy', level='core', topic='simulation', front='A random walk of n steps of +1 or -1',
         back='np.cumsum(rng.choice([-1, 1], size=n))'),
    dict(id="rx-185", section='numpy', level='core', topic='simulation', front='n_sims Gaussian random walks of T steps, one per row',
         back='rng.standard_normal((n_sims, T)).cumsum(axis=1)'),
    dict(id="rx-186", section='numpy', level='core', topic='simulation', front='Monte Carlo estimate of P(Z > 2) for Z ~ N(0, 1)',
         back='(rng.standard_normal(1_000_000) > 2).mean()'),
    dict(id="rx-187", section='numpy', level='core', topic='simulation', front='Monte Carlo standard error of a simulated mean',
         back='est.std(ddof=1) / np.sqrt(len(est))'),
    dict(id="rx-188", section='numpy', level='advanced', topic='broadcasting', front='All pairwise differences a[i] - b[j]',
         back='a[:, None] - b[None, :]   # or np.subtract.outer(a, b)'),
    dict(id="rx-189", section='numpy', level='advanced', topic='linear algebra', front='Row-wise dot products of two matrices',
         back="np.einsum('ij,ij->i', A, B)   # or (A * B).sum(axis=1)"),
    dict(id="rx-190", section='numpy', level='advanced', topic='indexing', front='Sub-matrix from a list of rows and a list of columns',
         back='X[np.ix_(rows, cols)]'),
    dict(id="rx-191", section='numpy', level='advanced', topic='math', front='Add in place without allocating a new array',
         back='np.add(a, b, out=a)'),
    # ------------------------------------------------------------ pandas (new)
    dict(id="rx-192", section='pandas', level='basics', topic='io', front='Load a CSV file',
         back="df = pd.read_csv('trades.csv')"),
    dict(id="rx-193", section='pandas', level='basics', topic='io', front='Load one sheet of an Excel file',
         back="pd.read_excel('book.xlsx', sheet_name='Sheet1')"),
    dict(id="rx-194", section='pandas', level='basics', topic='inspection', front='First and last 5 rows',
         back='df.head(), df.tail()'),
    dict(id="rx-195", section='pandas', level='basics', topic='inspection', front='Number of rows and columns',
         back='df.shape'),
    dict(id="rx-196", section='pandas', level='basics', topic='inspection', front='Column names and dtypes',
         back='df.columns, df.dtypes'),
    dict(id="rx-197", section='pandas', level='basics', topic='inspection', front='Dtypes plus non-null counts, then summary statistics',
         back='df.info()\ndf.describe()'),
    dict(id="rx-198", section='pandas', level='basics', topic='construction', front='DataFrame from a dict of lists',
         back="pd.DataFrame({'ticker': ['AAPL', 'MSFT'], 'qty': [100, 50]})"),
    dict(id="rx-199", section='pandas', level='basics', topic='selection', front='One column as a Series, two columns as a DataFrame',
         back="df['price']\ndf[['ticker', 'price']]"),
    dict(id="rx-200", section='pandas', level='basics', topic='selection', front='Rows where price > 100',
         back="df[df['price'] > 100]"),
    dict(id="rx-201", section='pandas', level='basics', topic='selection', front="Rows where price > 100 and side is 'buy'",
         back="df[(df['price'] > 100) & (df['side'] == 'buy')]"),
    dict(id="rx-202", section='pandas', level='basics', topic='selection', front='Rows whose ticker is in a list',
         back="df[df['ticker'].isin(['AAPL', 'MSFT'])]"),
    dict(id="rx-203", section='pandas', level='basics', topic='selection', front='Rows 10 to 19 by position',
         back='df.iloc[10:20]'),
    dict(id="rx-204", section='pandas', level='basics', topic='selection', front='Rows by condition, two columns by name',
         back="df.loc[df['qty'] > 0, ['ticker', 'qty']]"),
    dict(id="rx-205", section='pandas', level='basics', topic='selection', front='Last value of a Series by position',
         back='s.iloc[-1]'),
    dict(id="rx-206", section='pandas', level='basics', topic='column ops', front='New column from two others',
         back="df['notional'] = df['price'] * df['qty']"),
    dict(id="rx-207", section='pandas', level='basics', topic='column ops', front='+1 for buys and -1 for sells',
         back="df['sign'] = np.where(df['side'] == 'buy', 1, -1)"),
    dict(id="rx-208", section='pandas', level='basics', topic='column ops', front='Set a column to 0 where it is negative',
         back="df.loc[df['qty'] < 0, 'qty'] = 0"),
    dict(id="rx-209", section='pandas', level='basics', topic='column ops', front="Change a column's dtype",
         back="df['qty'] = df['qty'].astype(int)"),
    dict(id="rx-210", section='pandas', level='basics', topic='column ops', front='Apply a function to each value of a column',
         back="df['ticker'].map(str.lower)"),
    dict(id="rx-211", section='pandas', level='basics', topic='sorting & ranking', front='Sort by price, largest first',
         back="df.sort_values('price', ascending=False)"),
    dict(id="rx-212", section='pandas', level='basics', topic='sorting & ranking', front='The 5 rows with the largest qty',
         back="df.nlargest(5, 'qty')"),
    dict(id="rx-213", section='pandas', level='basics', topic='counting', front='Distinct values, and how many there are',
         back="df['ticker'].unique(), df['ticker'].nunique()"),
    dict(id="rx-214", section='pandas', level='basics', topic='counting', front='How often each value appears',
         back="df['ticker'].value_counts()"),
    dict(id="rx-215", section='pandas', level='basics', topic='counting', front='Number of rows meeting a condition',
         back="(df['price'] > 100).sum()"),
    dict(id="rx-216", section='pandas', level='basics', topic='missing data', front='Missing values per column',
         back='df.isna().sum()'),
    dict(id="rx-217", section='pandas', level='basics', topic='missing data', front='Drop rows with a missing value / fill missing with 0',
         back='df.dropna()\ndf.fillna(0)'),
    dict(id="rx-218", section='pandas', level='basics', topic='missing data', front='Carry the last known value forward',
         back='s.ffill()'),
    dict(id="rx-219", section='pandas', level='basics', topic='aggregation', front='Mean and max of a column',
         back="df['price'].mean(), df['price'].max()"),
    dict(id="rx-220", section='pandas', level='basics', topic='aggregation', front='Average price per ticker',
         back="df.groupby('ticker')['price'].mean()"),
    dict(id="rx-221", section='pandas', level='basics', topic='aggregation', front='Total qty per (date, ticker)',
         back="df.groupby(['date', 'ticker'])['qty'].sum()"),
    dict(id="rx-222", section='pandas', level='basics', topic='aggregation', front='Total qty per ticker as a regular DataFrame (not an index)',
         back="df.groupby('ticker', as_index=False)['qty'].sum()"),
    dict(id="rx-223", section='pandas', level='basics', topic='aggregation', front='Number of rows per ticker',
         back="df.groupby('ticker').size()"),
    dict(id="rx-224", section='pandas', level='basics', topic='aggregation', front='Correlation matrix of the numeric columns',
         back='df.corr(numeric_only=True)'),
    dict(id="rx-225", section='pandas', level='basics', topic='dates & times', front='Parse a text column as dates',
         back="df['date'] = pd.to_datetime(df['date'])"),
    dict(id="rx-226", section='pandas', level='basics', topic='dates & times', front='Year, month and weekday name of a date column',
         back="df['date'].dt.year, df['date'].dt.month, df['date'].dt.day_name()"),
    dict(id="rx-227", section='pandas', level='basics', topic='dates & times', front='Every day of January 2026',
         back="pd.date_range('2026-01-01', '2026-01-31', freq='D')"),
    dict(id="rx-228", section='pandas', level='basics', topic='combining', front='Stack two DataFrames vertically with a fresh index',
         back='pd.concat([df1, df2], ignore_index=True)'),
    dict(id="rx-229", section='pandas', level='basics', topic='combining', front='Add reference columns by ticker (left join)',
         back="df.merge(ref, on='ticker', how='left')"),
    dict(id="rx-230", section='pandas', level='basics', topic='duplicates', front='Drop exact duplicate rows',
         back='df.drop_duplicates()'),
    dict(id="rx-231", section='pandas', level='basics', topic='time series', front='Running total and day-over-day % change',
         back="df['qty'].cumsum()\ndf['price'].pct_change()"),
    dict(id="rx-232", section='pandas', level='basics', topic='index', front='Use the date as a sorted index',
         back="df.set_index('date').sort_index()"),
    dict(id="rx-233", section='pandas', level='basics', topic='conversion', front='A column as a list and as a NumPy array',
         back="df['price'].tolist(), df['price'].to_numpy()"),
    dict(id="rx-234", section='pandas', level='basics', topic='iteration', front='Loop over rows (small frames only)',
         back='for row in df.itertuples(index=False):\n    print(row.ticker, row.qty)'),
    dict(id="rx-235", section='pandas', level='core', topic='time series', front='20-day rolling mean, allowing 5 points at the start',
         back='s.rolling(20, min_periods=5).mean()'),
    dict(id="rx-236", section='pandas', level='core', topic='time series', front='Expanding (since-inception) mean',
         back='s.expanding().mean()'),
    dict(id="rx-237", section='pandas', level='core', topic='time series', front='Daily series to month-end values',
         back="s.resample('ME').last()"),
    dict(id="rx-238", section='pandas', level='core', topic='time series', front='Weekly totals from a date column',
         back="df.groupby(pd.Grouper(key='date', freq='W'))['qty'].sum()"),
    dict(id="rx-239", section='pandas', level='core', topic='group-wise ops', front="Each row's share of its ticker's total qty",
         back="df['qty'] / df.groupby('ticker')['qty'].transform('sum')"),
    dict(id="rx-240", section='pandas', level='core', topic='group-wise ops', front='Last row of each ticker by date',
         back="df.sort_values('date').groupby('ticker').tail(1)"),
    dict(id="rx-241", section='pandas', level='core', topic='group-wise ops', front='Row with the largest qty in each ticker',
         back="df.loc[df.groupby('ticker')['qty'].idxmax()]"),
    dict(id="rx-242", section='pandas', level='core', topic='group-wise ops', front='5-row rolling mean within each ticker, aligned to df',
         back="df.groupby('ticker')['price'].transform(lambda s: s.rolling(5).mean())"),
    dict(id="rx-243", section='pandas', level='core', topic='aggregation', front='Different aggregations for different columns',
         back="df.groupby('ticker').agg({'qty': 'sum', 'price': ['min', 'max']})"),
    dict(id="rx-244", section='pandas', level='core', topic='outliers', front='Clip a column to its 1st and 99th percentiles',
         back='lo, hi = s.quantile([0.01, 0.99])\ns.clip(lo, hi)'),
    dict(id="rx-245", section='pandas', level='core', topic='column ops', front='Recode values with a dict, keeping the others',
         back="s.replace({'B': 'buy', 'S': 'sell'})"),
    dict(id="rx-246", section='pandas', level='core', topic='column ops', front='Apply a function to each row (slow: vectorize if you can)',
         back="df.apply(lambda r: r['price'] * r['qty'], axis=1)"),
    dict(id="rx-247", section='pandas', level='core', topic='counting', front='Value counts including missing values',
         back='s.value_counts(dropna=False)'),
    dict(id="rx-248", section='pandas', level='core', topic='dates & times', front='Ten business days from a date',
         back="pd.bdate_range('2026-01-01', periods=10)"),
    dict(id="rx-249", section='pandas', level='core', topic='dates & times', front='Days between two date columns',
         back="(df['end'] - df['start']).dt.days"),
    dict(id="rx-250", section='pandas', level='core', topic='dates & times', front='Rows dated in Q1 2026',
         back="df[df['date'].between('2026-01-01', '2026-03-31')]"),
    dict(id="rx-251", section='pandas', level='core', topic='dates & times', front='All rows of March 2026 from a DatetimeIndex',
         back="df.loc['2026-03']"),
    dict(id="rx-252", section='pandas', level='core', topic='dates & times', front='Shift dates by one day, and by one business day',
         back="df['date'] + pd.Timedelta(days=1)\ndf['date'] + pd.offsets.BDay(1)"),
    dict(id="rx-253", section='pandas', level='core', topic='data quality', front='Is any (date, ticker) pair duplicated?',
         back="df.duplicated(['date', 'ticker']).any()"),
    dict(id="rx-254", section='pandas', level='core', topic='data quality', front='Is the index unique, and are timestamps sorted?',
         back="df.index.is_unique, df['ts'].is_monotonic_increasing"),
    dict(id="rx-255", section='pandas', level='core', topic='data quality', front='Are two DataFrames exactly equal (NaN matches NaN)?',
         back='df1.equals(df2)'),
    dict(id="rx-256", section='pandas', level='core', topic='dtypes', front='Store a repetitive text column compactly',
         back="df['ticker'] = df['ticker'].astype('category')"),
    dict(id="rx-257", section='pandas', level='core', topic='display', front='Show every column when printing',
         back="pd.set_option('display.max_columns', None)"),
    dict(id="rx-258", section='pandas', level='advanced', topic='time series', front='Rolling median with a NumPy function',
         back='s.rolling(20).apply(np.median, raw=True)'),
    dict(id="rx-259", section='pandas', level='advanced', topic='group-wise ops', front='Grouped rolling mean assigned back to the rows',
         back="df['ma'] = df.groupby('ticker')['price'].rolling(5).mean().droplevel(0)"),
    dict(id="rx-260", section='pandas', level='advanced', topic='group-wise ops', front='Number each group 0, 1, 2, ...',
         back="df.groupby('ticker').ngroup()"),
    dict(id="rx-261", section='pandas', level='advanced', topic='encoding', front='Integer codes for labels, plus the unique labels',
         back="codes, uniques = pd.factorize(df['ticker'])"),
    dict(id="rx-262", section='pandas', level='advanced', topic='io', front='Flatten a list of nested JSON records into columns',
         back='pd.json_normalize(records)'),
    dict(id="rx-263", section='pandas', level='advanced', topic='dates & times', front='Move each date to its month end',
         back="df['date'] + pd.offsets.MonthEnd(0)"),
    dict(id="rx-264", section='pandas', level='advanced', topic='dates & times', front='Drop the time zone (keep the local wall time)',
         back='s.dt.tz_localize(None)'),
    dict(id="rx-265", section='pandas', level='advanced', topic='data quality', front='Cell-by-cell differences between two frames',
         back='df1.compare(df2)'),
    # ------------------------------------------------------------ quant (new)
    dict(id="rx-266", section='quant', level='basics', topic='returns', front='Total return from daily returns r',
         back='(1 + r).prod() - 1'),
    dict(id="rx-267", section='quant', level='basics', topic='returns', front='Annualized mean return and volatility from daily returns',
         back='r.mean() * 252, r.std() * np.sqrt(252)'),
    dict(id="rx-268", section='quant', level='basics', topic='microstructure', front='Mid price and spread in basis points',
         back='mid = (bid + ask) / 2\nspread_bps = (ask - bid) / mid * 1e4'),
    dict(id="rx-269", section='quant', level='basics', topic='microstructure', front='VWAP of a set of trades',
         back="(df['price'] * df['qty']).sum() / df['qty'].sum()"),
    dict(id="rx-270", section='quant', level='basics', topic='backtesting', front="Trade on yesterday's signal (no lookahead)",
         back='pos = signal.shift(1)'),
    dict(id="rx-271", section='quant', level='basics', topic='backtesting', front='Daily strategy return and total PnL',
         back='strat = pos * ret\nstrat.sum()'),
    dict(id="rx-272", section='quant', level='core', topic='returns', front='Simple return from a log return',
         back='np.expm1(lr)   # exp(lr) - 1'),
    dict(id="rx-273", section='quant', level='core', topic='microstructure', front='VWAP per ticker',
         back="g = df.assign(pq=df['price'] * df['qty']).groupby('ticker')[['pq', 'qty']].sum()\ng['pq'] / g['qty']"),
    dict(id="rx-274", section='quant', level='core', topic='backtesting', front='Turnover of a position series',
         back='pos.diff().abs().sum()'),
    dict(id="rx-275", section='quant', level='advanced', topic='risk', front='60-day rolling beta to the market',
         back='r.rolling(60).cov(m) / m.rolling(60).var()'),
    # ------------------------------------------------------------ stats (new)
    dict(id="rx-276", section='stats', level='basics', topic='distributions', front='Standard normal CDF at 1.96 and the 97.5% quantile',
         back='stats.norm.cdf(1.96), stats.norm.ppf(0.975)'),
    dict(id="rx-277", section='stats', level='basics', topic='estimation', front='Standard error of the mean',
         back='x.std(ddof=1) / np.sqrt(len(x))'),
    dict(id="rx-278", section='stats', level='basics', topic='estimation', front='z-score a sample',
         back='(x - x.mean()) / x.std()'),
    dict(id="rx-279", section='stats', level='basics', topic='simulation', front='Expected value of a die roll by simulation',
         back='rng.integers(1, 7, size=100_000).mean()'),
    dict(id="rx-280", section='stats', level='core', topic='distributions', front='Critical t value for a 95% interval with n observations',
         back='stats.t.ppf(0.975, df=n - 1)'),
    dict(id="rx-281", section='stats', level='core', topic='estimation', front='95% t-interval for a mean',
         back='m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x))\nh = stats.t.ppf(0.975, len(x) - 1) * se\n(m - h, m + h)'),
    dict(id="rx-282", section='stats', level='core', topic='distributions', front='P(exactly 3 successes in 10 trials, p = 0.2) and P(2 events) for Poisson(1.5)',
         back='stats.binom.pmf(3, 10, 0.2), stats.poisson.pmf(2, 1.5)'),
    dict(id="rx-283", section='stats', level='core', topic='regression', front='Slope, intercept, r and p-value of a simple regression',
         back='res = stats.linregress(x, y)\nres.slope, res.intercept, res.rvalue, res.pvalue'),
    dict(id="rx-284", section='stats', level='core', topic='estimation', front='Skewness and excess kurtosis',
         back='stats.skew(x), stats.kurtosis(x)   # kurtosis is 0 for a normal'),
    dict(id="rx-285", section='stats', level='advanced', topic='hypothesis testing', front='Exact binomial test: 60 heads in 100 tosses',
         back='stats.binomtest(60, 100, p=0.5).pvalue'),
    dict(id="rx-286", section='stats', level='advanced', topic='hypothesis testing', front='Test whether standardized data look normal',
         back="stats.kstest(z, 'norm')"),
    # ---- 2026-12-04: gap-filling pass (essentials to advanced, every section)
    dict(id="rx-287", section='numpy', level='basics', topic='array creation', front='Array of shape (2, 3) filled with 7, and zeros shaped like X',
         back='np.full((2, 3), 7)\nnp.zeros_like(X)'),
    dict(id="rx-288", section='numpy', level='basics', topic='inspection', front='Number of elements, and length of the first axis',
         back='a.size, len(a)'),
    dict(id="rx-289", section='numpy', level='basics', topic='indexing', front='Rows 1 to 2 and the last two columns of a matrix',
         back='X[1:3, -2:]'),
    dict(id="rx-290", section='numpy', level='basics', topic='indexing', front='Elements at positions 0, 2 and 4',
         back='a[[0, 2, 4]]'),
    dict(id="rx-291", section='numpy', level='basics', topic='indexing', front='Set every negative element to 0, in place',
         back='a[a < 0] = 0'),
    dict(id="rx-292", section='numpy', level='basics', topic='reductions', front='Overall sum, min, max and median',
         back='a.sum(), a.min(), a.max(), np.median(a)'),
    dict(id="rx-293", section='numpy', level='basics', topic='reductions', front='Position of the smallest and of the largest element',
         back='a.argmin(), a.argmax()'),
    dict(id="rx-294", section='numpy', level='basics', topic='reductions', front='Is any element negative? Are all positive?',
         back='(a < 0).any(), (a > 0).all()'),
    dict(id="rx-295", section='numpy', level='basics', topic='math', front='Absolute values, and rounding to 2 decimals',
         back='np.abs(a), np.round(a, 2)'),
    dict(id="rx-296", section='numpy', level='basics', topic='math', front='Differences between consecutive elements',
         back='np.diff(a)   # length n - 1'),
    dict(id="rx-297", section='numpy', level='basics', topic='math', front='Element-wise maximum of two arrays',
         back='np.maximum(a, b)'),
    dict(id="rx-298", section='numpy', level='basics', topic='reshaping', front='Let NumPy infer one dimension: a column vector, and rows of 2',
         back='a.reshape(-1, 1)\na.reshape(-1, 2)   # needs an even length'),
    dict(id="rx-299", section='numpy', level='basics', topic='combining', front='Stack two 1-D arrays as the rows of a matrix',
         back='np.vstack([a, b])'),
    dict(id="rx-300", section='numpy', level='basics', topic='random sampling', front='Random permutation of an array, and of 0..n-1',
         back='rng.permutation(a)\nrng.permutation(n)'),
    dict(id="rx-301", section='numpy', level='core', topic='random sampling', front='1,000 draws from Exponential(mean 2), Binomial(10, 0.3) and Poisson(4)',
         back='rng.exponential(2, size=1000)\nrng.binomial(10, 0.3, size=1000)\nrng.poisson(4, size=1000)'),
    dict(id="rx-302", section='numpy', level='core', topic='random sampling', front='Draw labels with given probabilities',
         back="rng.choice(['a', 'b', 'c'], size=10, p=[0.5, 0.3, 0.2])"),
    dict(id="rx-303", section='numpy', level='core', topic='indexing', front='Index of the first True in each row of a boolean matrix (and which rows have one)',
         back='first = b.argmax(axis=1)\nhas = b.any(axis=1)   # argmax is 0 for a row with no True'),
    dict(id="rx-304", section='numpy', level='core', topic='sorting & ranking', front='Indices that sort a, largest first',
         back="np.argsort(-a, kind='stable')   # or a.argsort()[::-1]"),
    dict(id="rx-305", section='numpy', level='core', topic='sorting & ranking', front='Sort each row of a matrix',
         back='np.sort(X, axis=1)'),
    dict(id="rx-306", section='numpy', level='core', topic='indexing', front='One element per row: X[i, idx[i]] for every row i',
         back='X[np.arange(len(X)), idx]'),
    dict(id="rx-307", section='numpy', level='core', topic='views & copies', front='Take a slice you can change without changing a',
         back='b = a[1:4].copy()   # a plain slice is a view: b[0] = 9 would change a'),
    dict(id="rx-308", section='numpy', level='core', topic='set operations', front='Which elements are in a list of values',
         back='np.isin(a, [1, 2, 3])'),
    dict(id="rx-309", section='numpy', level='core', topic='random sampling', front='500 correlated normal pairs with correlation 0.8',
         back='cov = [[1, 0.8], [0.8, 1]]\nZ = rng.multivariate_normal([0, 0], cov, size=500)'),
    dict(id="rx-310", section='numpy', level='core', topic='random sampling', front='Shuffle the rows of a matrix (columns stay together)',
         back='X[rng.permutation(len(X))]'),
    dict(id="rx-311", section='numpy', level='core', topic='binning', front='Counts in 10 equal-width bins',
         back='counts, edges = np.histogram(a, bins=10)'),
    dict(id="rx-312", section='numpy', level='core', topic='binning', front='Bin number of each value, given sorted bin edges',
         back='np.digitize(a, edges)'),
    dict(id="rx-313", section='numpy', level='core', topic='sorting & ranking', front='Where would each value of v go in the sorted array s?',
         back='np.searchsorted(s, v)'),
    dict(id="rx-314", section='numpy', level='core', topic='math', front='Moving average of window k without pandas',
         back="np.convolve(a, np.ones(k) / k, mode='valid')"),
    dict(id="rx-315", section='numpy', level='core', topic='missing data', front='Max and 90th percentile ignoring NaN, then NaN replaced by 0',
         back='np.nanmax(a), np.nanpercentile(a, 90)\nnp.nan_to_num(a, nan=0.0)'),
    dict(id="rx-316", section='numpy', level='core', topic='linear algebra', front='Length of a vector, and of each row of a matrix',
         back='np.linalg.norm(v)\nnp.linalg.norm(X, axis=1)'),
    dict(id="rx-317", section='numpy', level='core', topic='linear algebra', front='OLS coefficients of y on X, with an intercept',
         back='X1 = np.column_stack([np.ones(len(X)), X])\nbeta, *_ = np.linalg.lstsq(X1, y, rcond=None)'),
    dict(id="rx-318", section='numpy', level='core', topic='linear algebra', front='Inverse and determinant of a square matrix',
         back='np.linalg.inv(A), np.linalg.det(A)   # to solve A x = b, use np.linalg.solve'),
    dict(id="rx-319", section='numpy', level='core', topic='math', front='Outer product of two vectors',
         back='np.outer(a, b)   # shape (len(a), len(b))'),
    dict(id="rx-320", section='numpy', level='core', topic='array creation', front='Evaluate a function on a 2-D grid of x and y values',
         back='xx, yy = np.meshgrid(xs, ys)\nzz = xx ** 2 + yy ** 2'),
    dict(id="rx-321", section='numpy', level='advanced', topic='group operations', front='Sum of w per integer label (a NumPy groupby)',
         back='np.bincount(labels, weights=w)'),
    dict(id="rx-322", section='numpy', level='advanced', topic='group operations', front="Unique keys, plus each element's group number",
         back='keys, ids = np.unique(a, return_inverse=True)'),
    dict(id="rx-323", section='numpy', level='advanced', topic='windows', front='All windows of length k, one per row',
         back='from numpy.lib.stride_tricks import sliding_window_view\nW = sliding_window_view(a, k)   # shape (n - k + 1, k)'),
    dict(id="rx-324", section='numpy', level='advanced', topic='sorting & ranking', front='The k largest values of each row, largest first',
         back='np.sort(X, axis=1)[:, ::-1][:, :k]'),
    dict(id="rx-325", section='numpy', level='advanced', topic='linear algebra', front='Eigenvalues and eigenvectors of a covariance matrix',
         back='vals, vecs = np.linalg.eigh(C)   # ascending; eigh is for symmetric matrices'),
    dict(id="rx-326", section='numpy', level='advanced', topic='indexing', front='Values above the diagonal of a correlation matrix',
         back='C[np.triu_indices_from(C, k=1)]'),
    dict(id="rx-327", section='numpy', level='advanced', topic='random sampling', front='Correlated normals from a Cholesky factor',
         back='L = np.linalg.cholesky(C)\nZ = rng.standard_normal((n, len(C))) @ L.T'),
    dict(id="rx-328", section='pandas', level='basics', topic='construction', front='Series with labels',
         back="pd.Series([1.5, 2.0], index=['a', 'b'])"),
    dict(id="rx-329", section='pandas', level='basics', topic='construction', front='DataFrame from a list of dicts (one dict per row)',
         back="pd.DataFrame([{'ticker': 'A', 'qty': 1}, {'ticker': 'B', 'qty': 2}])"),
    dict(id="rx-330", section='pandas', level='basics', topic='selection', front='One cell by label, and one by position',
         back="df.loc[3, 'price'], df.iloc[0, 1]"),
    dict(id="rx-331", section='pandas', level='basics', topic='selection', front='Rows whose ticker is NOT in a list',
         back="df[~df['ticker'].isin(['AAPL', 'MSFT'])]"),
    dict(id="rx-332", section='pandas', level='basics', topic='sorting & ranking', front='Sort by ticker, then by price largest first',
         back="df.sort_values(['ticker', 'price'], ascending=[True, False])"),
    dict(id="rx-333", section='pandas', level='basics', topic='counting', front='Share of each value (proportions)',
         back="df['ticker'].value_counts(normalize=True)"),
    dict(id="rx-334", section='pandas', level='basics', topic='time series', front='Previous value, and the change since it',
         back='s.shift(1), s.diff()'),
    dict(id="rx-335", section='pandas', level='basics', topic='column ops', front='Look up values with a dict (keys not in the dict give NaN)',
         back="df['ticker'].map({'AAPL': 'tech', 'XOM': 'energy'})"),
    dict(id="rx-336", section='pandas', level='basics', topic='column ops', front='Round price to 2 decimals and ret to 4',
         back="df.round({'price': 2, 'ret': 4})   # df.round(2) warns if there are date columns"),
    dict(id="rx-337", section='pandas', level='basics', topic='aggregation', front='Row-wise mean across several columns',
         back="df[['a', 'b', 'c']].mean(axis=1)"),
    dict(id="rx-338", section='pandas', level='basics', topic='sorting & ranking', front='Label of the largest value of a Series',
         back='s.idxmax()'),
    dict(id="rx-339", section='pandas', level='basics', topic='strings', front='Lower-case a text column and strip the spaces',
         back="df['ticker'].str.lower().str.strip()"),
    dict(id="rx-340", section='pandas', level='basics', topic='combining', front='Join on two key columns',
         back="a.merge(b, on=['date', 'ticker'], how='inner')"),
    dict(id="rx-341", section='pandas', level='basics', topic='aggregation', front='Rows per ticker as a DataFrame with a column n',
         back="df.groupby('ticker').size().reset_index(name='n')"),
    dict(id="rx-342", section='pandas', level='core', topic='aggregation', front='Named aggregations: row count, total qty and mean price per ticker',
         back="df.groupby('ticker').agg(n=('qty', 'size'),\n                          total=('qty', 'sum'),\n                          avg_px=('price', 'mean'))"),
    dict(id="rx-343", section='pandas', level='core', topic='conversion', front='Text column to numbers, bad values to NaN',
         back="pd.to_numeric(df['qty'], errors='coerce')"),
    dict(id="rx-344", section='pandas', level='core', topic='group-wise ops', front='Daily returns per ticker in a long table',
         back="df.sort_values('date').groupby('ticker')['price'].pct_change()"),
    dict(id="rx-345", section='pandas', level='core', topic='reshaping', front='Long (date, ticker, price) to one column per ticker',
         back="df.pivot(index='date', columns='ticker', values='price')"),
    dict(id="rx-346", section='pandas', level='core', topic='reshaping', front='Pivot table: summed qty per date and ticker, 0 where missing',
         back="df.pivot_table(index='date', columns='ticker', values='qty',\n               aggfunc='sum', fill_value=0)"),
    dict(id="rx-347", section='pandas', level='core', topic='reshaping', front='Wide (one column per ticker) back to long',
         back="wide.reset_index().melt(id_vars='date', var_name='ticker',\n                        value_name='price')"),
    dict(id="rx-348", section='pandas', level='core', topic='reshaping', front='Inner index level to columns, and back',
         back='s.unstack()\nwide.stack()'),
    dict(id="rx-349", section='pandas', level='core', topic='combining', front='Join when the key columns have different names',
         back="orders.merge(customers, left_on='cust_id',\n             right_on='customer_id', how='left')"),
    dict(id="rx-350", section='pandas', level='core', topic='combining', front='Rows of a with no match in b (anti-join)',
         back="m = a.merge(b, on='key', how='left', indicator=True)\nm[m['_merge'] == 'left_only']"),
    dict(id="rx-351", section='pandas', level='core', topic='combining', front='Merge that fails on duplicate right keys, with suffixes for clashing names',
         back="a.merge(b, on='key', how='left', validate='many_to_one',\n        suffixes=('', '_ref'))"),
    dict(id="rx-352", section='pandas', level='core', topic='binning', front='Bin ages into labelled ranges',
         back="pd.cut(df['age'], bins=[0, 30, 50, 120],\n       labels=['young', 'mid', 'senior'])"),
    dict(id="rx-353", section='pandas', level='core', topic='binning', front='Quintile (1 to 5) of each value',
         back='pd.qcut(s, 5, labels=False) + 1'),
    dict(id="rx-354", section='pandas', level='core', topic='sorting & ranking', front='Rank values (ties share the average rank)',
         back="s.rank()   # method='min', 'dense' or 'first' for other tie rules"),
    dict(id="rx-355", section='pandas', level='core', topic='group-wise ops', front='Rank within each date, as a percentile',
         back="df.groupby('date')['score'].rank(pct=True)"),
    dict(id="rx-356", section='pandas', level='core', topic='group-wise ops', front='Position of each row within its ticker (0, 1, 2, ...)',
         back="df.groupby('ticker').cumcount()"),
    dict(id="rx-357", section='pandas', level='core', topic='group-wise ops', front='Top 3 rows by qty in each ticker',
         back="df.sort_values('qty', ascending=False).groupby('ticker').head(3)"),
    dict(id="rx-358", section='pandas', level='core', topic='group-wise ops', front='Keep only tickers with at least 5 rows',
         back="df.groupby('ticker').filter(lambda g: len(g) >= 5)"),
    dict(id="rx-359", section='pandas', level='core', topic='missing data', front="Fill missing prices with their ticker's median",
         back="df['price'].fillna(df.groupby('ticker')['price'].transform('median'))"),
    dict(id="rx-360", section='pandas', level='core', topic='duplicates', front='Keep the latest row per id',
         back="df.sort_values('updated').drop_duplicates('id', keep='last')"),
    dict(id="rx-361", section='pandas', level='core', topic='duplicates', front='Every row involved in a duplicated (date, ticker) pair',
         back="df[df.duplicated(['date', 'ticker'], keep=False)]"),
    dict(id="rx-362", section='pandas', level='core', topic='strings', front="Rows whose name contains 'bank', any case (missing names count as no)",
         back="df[df['name'].str.contains('bank', case=False, na=False)]"),
    dict(id="rx-363", section='pandas', level='core', topic='strings', front="Parse '$1,234.50' text into floats",
         back="df['amount'].str.replace(r'[$,]', '', regex=True).astype(float)"),
    dict(id="rx-364", section='pandas', level='core', topic='strings', front="Split 'AAPL-US' into two new columns",
         back="df[['sym', 'cty']] = df['code'].str.split('-', n=1, expand=True)"),
    dict(id="rx-365", section='pandas', level='core', topic='strings', front='First number inside a text column',
         back="df['txt'].str.extract(r'(\\d+)', expand=False).astype(float)"),
    dict(id="rx-366", section='pandas', level='core', topic='dates & times', front='Parse day-first text dates; bad ones become NaT',
         back="pd.to_datetime(s, format='%d/%m/%Y', errors='coerce')"),
    dict(id="rx-367", section='pandas', level='core', topic='dates & times', front="Month of each date, as a period and as 'YYYY-MM' text",
         back="df['date'].dt.to_period('M'), df['date'].dt.strftime('%Y-%m')"),
    dict(id="rx-368", section='pandas', level='core', topic='io', front="Read a ';'-separated CSV, two columns only, dates parsed",
         back="pd.read_csv(path, sep=';', usecols=['date', 'price'],\n            parse_dates=['date'])"),
    dict(id="rx-369", section='pandas', level='core', topic='column ops', front='Keep values where a condition holds, else 0 (and the opposite)',
         back='s.where(s > 0, 0)\ns.mask(s > 0, 0)'),
    dict(id="rx-370", section='pandas', level='core', topic='column ops', front='Add several columns in one chain (the second uses the first)',
         back="df.assign(notional=df['price'] * df['qty'],\n          big=lambda d: d['notional'] > 1e4)"),
    dict(id="rx-371", section='pandas', level='core', topic='selection', front='Filter rows with a query string',
         back='df.query("price > 100 and side == \'buy\'")'),
    dict(id="rx-372", section='pandas', level='core', topic='selection', front="Columns from 'a' to 'c', and the columns whose name contains 'ret'",
         back="df.loc[:, 'a':'c']\ndf.filter(like='ret')"),
    dict(id="rx-373", section='pandas', level='core', topic='counting', front='Counts of side per ticker, and shares within each ticker',
         back="pd.crosstab(df['ticker'], df['side'])\npd.crosstab(df['ticker'], df['side'], normalize='index')"),
    dict(id="rx-374", section='pandas', level='core', topic='encoding', front='One-hot encode a categorical column',
         back="pd.get_dummies(df, columns=['side'], dtype=int)"),
    dict(id="rx-375", section='pandas', level='core', topic='time series', front='Exponentially weighted mean and volatility',
         back='s.ewm(span=20).mean()\ns.ewm(span=20).std()'),
    dict(id="rx-376", section='pandas', level='core', topic='time series', front='7-day rolling sum on a DatetimeIndex (a time window, not 7 rows)',
         back="s.rolling('7D').sum()"),
    dict(id="rx-377", section='pandas', level='core', topic='time series', front='Rolling z-score',
         back='(s - s.rolling(20).mean()) / s.rolling(20).std()'),
    dict(id="rx-378", section='pandas', level='core', topic='time series', front='Every calendar day, carrying values forward',
         back="s.asfreq('D').ffill()"),
    dict(id="rx-379", section='pandas', level='core', topic='time series', front='Reindex to a full date range, 0 where missing',
         back='s.reindex(pd.date_range(s.index.min(), s.index.max()), fill_value=0)'),
    dict(id="rx-380", section='pandas', level='core', topic='time series', front='Weekly bars: last price and total qty (DatetimeIndex)',
         back="df.resample('W').agg({'price': 'last', 'qty': 'sum'})"),
    dict(id="rx-381", section='pandas', level='core', topic='time series', front='Fill gaps by linear interpolation',
         back='s.interpolate()'),
    dict(id="rx-382", section='pandas', level='core', topic='statistics', front='Lag-1 autocorrelation of a series',
         back='s.autocorr(lag=1)'),
    dict(id="rx-383", section='pandas', level='core', topic='aggregation', front='Several statistics of several columns at once',
         back="df[['price', 'qty']].agg(['mean', 'std', 'min', 'max'])"),
    dict(id="rx-384", section='pandas', level='core', topic='dtypes', front='Set several column dtypes at once',
         back="df.astype({'qty': 'int64', 'ticker': 'category'})"),
    dict(id="rx-385", section='pandas', level='core', topic='column ops', front='A column of lists to one row per element',
         back="df.explode('tags')"),
    dict(id="rx-386", section='pandas', level='core', topic='counting', front='Value counts as a two-column DataFrame',
         back="s.value_counts().rename_axis('ticker').reset_index(name='n')"),
    dict(id="rx-387", section='pandas', level='advanced', topic='group-wise ops', front='Quintile (1 to 5) within each date',
         back="df.groupby('date')['score'].transform(\n    lambda x: pd.qcut(x, 5, labels=False)) + 1"),
    dict(id="rx-388", section='pandas', level='advanced', topic='combining', front='Latest quote at or before each trade (as-of join)',
         back="pd.merge_asof(trades.sort_values('ts'), quotes.sort_values('ts'),\n              on='ts', by='ticker', direction='backward')"),
    dict(id="rx-389", section='pandas', level='advanced', topic='index', front="One ticker's rows from a (date, ticker) MultiIndex",
         back="df.xs('AAPL', level='ticker')"),
    dict(id="rx-390", section='pandas', level='advanced', topic='index', front='All dates, two tickers, from a (date, ticker) MultiIndex',
         back="df.sort_index().loc[pd.IndexSlice[:, ['AAPL', 'MSFT']], :]"),
    dict(id="rx-391", section='pandas', level='advanced', topic='time series', front='5-minute OHLC bars from tick prices (DatetimeIndex)',
         back="s.resample('5min').ohlc()"),
    dict(id="rx-392", section='pandas', level='advanced', topic='time series', front='Month-end price per ticker from a long table',
         back="df.set_index('date').groupby('ticker')['price'].resample('ME').last()"),
    dict(id="rx-393", section='pandas', level='advanced', topic='group-wise ops', front='Winsorize x at the 1st and 99th percentiles within each date',
         back="g = df.groupby('date')['x']\ndf['x'].clip(g.transform(lambda s: s.quantile(0.01)),\n             g.transform(lambda s: s.quantile(0.99)))"),
    dict(id="rx-394", section='pandas', level='advanced', topic='combining', front='Fill the gaps of a with values from b',
         back='a.combine_first(b)'),
    dict(id="rx-395", section='pandas', level='advanced', topic='dtypes', front='Categories that sort in a meaningful order',
         back="pd.Categorical(s, categories=['low', 'mid', 'high'], ordered=True)"),
    dict(id="rx-396", section='pandas', level='advanced', topic='dtypes', front='Integer column that can hold missing values',
         back="s.astype('Int64')"),
    dict(id="rx-397", section='pandas', level='advanced', topic='combining', front='Concatenate with a key level saying where each row came from',
         back="pd.concat({'train': a, 'test': b}, names=['split'])"),
    dict(id="rx-398", section='pandas', level='advanced', topic='chaining', front='Your own functions inside a method chain',
         back='df.pipe(clean).pipe(add_features, window=20)'),
    dict(id="rx-399", section='python', level='basics', topic='basics', front='Round to 2 decimals; integer division, remainder and power',
         back='round(x, 2), 7 // 2, 7 % 2, 2 ** 10'),
    dict(id="rx-400", section='python', level='basics', topic='basics', front='Convert between types',
         back="int('42'), float('3.5'), str(7), list('abc')"),
    dict(id="rx-401", section='python', level='basics', topic='dicts', front='Dict from two parallel lists',
         back='dict(zip(keys, values))'),
    dict(id="rx-402", section='python', level='basics', topic='dicts', front='Is a key present? Keys and values as lists',
         back="'a' in d, list(d), list(d.values())"),
    dict(id="rx-403", section='python', level='basics', topic='sets', front='Fast membership tests while looping',
         back='seen = set()\nseen.add(x)\nx in seen   # O(1); the same test on a list is O(n)'),
    dict(id="rx-404", section='python', level='basics', topic='lists', front='Item with the smallest key',
         back="min(words, key=len)\nmin(rows, key=lambda r: r['score'])"),
    dict(id="rx-405", section='python', level='basics', topic='lists', front='Sorted unique values',
         back='sorted(set(xs))'),
    dict(id="rx-406", section='python', level='basics', topic='strings', front='First 3 and last 2 characters, and the length',
         back='s[:3], s[-2:], len(s)'),
    dict(id="rx-407", section='python', level='basics', topic='strings', front='Split on any whitespace; is a string all digits?',
         back="s.split()\n'2026'.isdigit()"),
    dict(id="rx-408", section='python', level='basics', topic='iteration', front='Skip some items and stop a loop early',
         back='for x in xs:\n    if x < 0:\n        continue\n    if x > 100:\n        break'),
    dict(id="rx-409", section='python', level='basics', topic='iteration', front='Loop until a condition holds',
         back='while total < target:\n    total += step'),
    dict(id="rx-410", section='python', level='basics', topic='testing', front='Quick self-check of your function in CoderPad',
         back="assert solve([1, 2, 3]) == 6, 'sum of 1..3'"),
    dict(id="rx-411", section='python', level='core', topic='lists', front='n x m grid of zeros (the right way)',
         back='grid = [[0] * m for _ in range(n)]   # [[0] * m] * n repeats ONE row n times'),
    dict(id="rx-412", section='python', level='core', topic='dicts', front='Append to a list stored under a key (creating it if needed)',
         back='d.setdefault(k, []).append(x)'),
    dict(id="rx-413", section='python', level='core', topic='random', front='Seeded randomness without NumPy',
         back='import random\nrandom.seed(0)\nrandom.random(), random.randint(1, 6)\nrandom.choice(xs), random.sample(xs, 3)'),
    dict(id="rx-414", section='python', level='core', topic='random', front='Shuffle a list in place, and draw 5 with replacement',
         back='random.shuffle(xs)\nrandom.choices(xs, k=5)'),
    dict(id="rx-415", section='python', level='core', topic='statistics', front='Mean, median and sample standard deviation without NumPy',
         back='import statistics\nstatistics.mean(xs), statistics.median(xs), statistics.stdev(xs)'),
    dict(id="rx-416", section='python', level='core', topic='math', front='Square root, log, infinity, n choose k',
         back='import math\nmath.sqrt(2), math.log(10), math.inf, math.comb(10, 3)'),
    dict(id="rx-417", section='python', level='core', topic='functions', front='Type-hinted function signature',
         back='def top_k(xs: list[float], k: int = 3) -> list[float]:\n    ...'),
    dict(id="rx-418", section='python', level='core', topic='functions', front='Accept any positional and keyword arguments',
         back="def f(*args, **kwargs):\n    return args, kwargs\n\nf(1, 2, k=3)   # ((1, 2), {'k': 3})"),
    dict(id="rx-419", section='python', level='core', topic='functions', front='map and filter, and the comprehension that replaces them',
         back='list(map(float, parts))\n[x for x in xs if x > 0]   # = list(filter(lambda x: x > 0, xs))'),
    dict(id="rx-420", section='python', level='core', topic='sorting', front='Sort pairs by second item, then first, with itemgetter',
         back='from operator import itemgetter\nsorted(pairs, key=itemgetter(1, 0))'),
    dict(id="rx-421", section='python', level='core', topic='errors', front='try / except / else / finally',
         back="try:\n    v = float(text)\nexcept ValueError:\n    v = None\nelse:\n    print('parsed')\nfinally:\n    print('done')"),
    dict(id="rx-422", section='python', level='core', topic='basics', front='Is a value a number?',
         back='isinstance(x, (int, float))'),
    dict(id="rx-423", section='python', level='advanced', topic='basics', front='Assign and test in one expression',
         back='if (n := len(xs)) > 10:\n    print(n)'),
    dict(id="rx-424", section='python', level='advanced', topic='itertools', front='First 5 items of any iterator',
         back='list(itertools.islice(gen, 5))'),
    dict(id="rx-425", section='python', level='advanced', topic='itertools', front='Zip lists of different lengths, padding the short one',
         back='list(itertools.zip_longest(a, b, fillvalue=0))'),
    dict(id="rx-426", section='python', level='advanced', topic='functools', front='Fold a list with a function; fix some arguments of a function',
         back='functools.reduce(lambda acc, x: acc * x, xs)\nround2 = functools.partial(round, ndigits=2)'),
    dict(id="rx-427", section='python', level='advanced', topic='classes', front='Dataclass objects that sort by one field only',
         back='from dataclasses import dataclass, field\n\n@dataclass(order=True)\nclass Job:\n    priority: int\n    name: str = field(compare=False)'),
    dict(id="rx-428", section='python', level='advanced', topic='classes', front='A computed, read-only attribute',
         back='class Trade:\n    def __init__(self, px, qty):\n        self.px, self.qty = px, qty\n\n    @property\n    def notional(self):\n        return self.px * self.qty'),
    dict(id="rx-429", section='plotting', level='basics', topic='figures', front='One plot: line, axis labels, title, legend, shown',
         back="fig, ax = plt.subplots()\nax.plot(x, y, label='price')\nax.set(xlabel='day', ylabel='price', title='AAPL')\nax.legend()\nplt.show()"),
    dict(id="rx-430", section='plotting', level='basics', topic='charts', front='Scatter plot with small, transparent points',
         back='ax.scatter(x, y, s=10, alpha=0.5)'),
    dict(id="rx-431", section='plotting', level='basics', topic='charts', front='Histogram with 30 bins',
         back='ax.hist(a, bins=30)'),
    dict(id="rx-432", section='plotting', level='basics', topic='charts', front='Bar chart of totals per category',
         back='ax.bar(names, values)'),
    dict(id="rx-433", section='plotting', level='basics', topic='pandas plotting', front='Every column of a DataFrame against its index',
         back='df.plot()   # one line per column; returns an Axes'),
    dict(id="rx-434", section='plotting', level='basics', topic='axes', front='Log scale on y, or on both axes',
         back="ax.set_yscale('log')\nax.loglog(x, y)"),
    dict(id="rx-435", section='plotting', level='core', topic='layout', front='2 x 2 grid, drawing in the bottom-right panel',
         back='fig, axes = plt.subplots(2, 2, figsize=(8, 6))\naxes[1, 1].plot(x, y)'),
    dict(id="rx-436", section='plotting', level='core', topic='layout', front='Two panels stacked, sharing the x axis',
         back='fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)'),
    dict(id="rx-437", section='plotting', level='core', topic='pandas plotting', front='Bar chart straight from a groupby',
         back="df.groupby('ticker')['qty'].sum().plot.bar(ax=ax)"),
    dict(id="rx-438", section='plotting', level='core', topic='annotations', front='Horizontal line at 0 and a dashed vertical line at x = 5',
         back="ax.axhline(0, color='k', lw=0.8)\nax.axvline(5, ls='--')"),
    dict(id="rx-439", section='plotting', level='core', topic='annotations', front='Shaded band between two curves (a confidence band)',
         back='ax.fill_between(x, lo, hi, alpha=0.3)'),
    dict(id="rx-440", section='plotting', level='core', topic='charts', front='Points with error bars',
         back="ax.errorbar(x, y, yerr=se, fmt='o', capsize=3)"),
    dict(id="rx-441", section='plotting', level='core', topic='axes', front='A second y axis on the right',
         back="ax2 = ax.twinx()\nax2.plot(x, z, color='C1')"),
    dict(id="rx-442", section='plotting', level='core', topic='charts', front='Matrix as a heatmap with a colour bar',
         back="im = ax.imshow(C, cmap='viridis')\nfig.colorbar(im, ax=ax)"),
    dict(id="rx-443", section='plotting', level='core', topic='annotations', front='Label a point with text',
         back="ax.annotate('peak', xy=(x0, y0))"),
    dict(id="rx-444", section='plotting', level='core', topic='seaborn', front='Correlation heatmap with the values written in',
         back="sns.heatmap(df.corr(numeric_only=True), annot=True, fmt='.2f',\n            cmap='coolwarm')"),
    dict(id="rx-445", section='plotting', level='core', topic='seaborn', front='Box plot of price per ticker',
         back="sns.boxplot(data=df, x='ticker', y='price')"),
    dict(id="rx-446", section='plotting', level='core', topic='seaborn', front='Overlaid histograms per group',
         back="sns.histplot(data=df, x='price', hue='side', bins=30)"),
    dict(id="rx-447", section='plotting', level='core', topic='dates', front='Readable, rotated date ticks',
         back='fig.autofmt_xdate()'),
    dict(id="rx-448", section='plotting', level='advanced', topic='axes', front='y tick labels as percentages',
         back='from matplotlib.ticker import PercentFormatter\nax.yaxis.set_major_formatter(PercentFormatter(1.0))'),
    dict(id="rx-449", section='plotting', level='advanced', topic='seaborn', front='One line per ticker over time',
         back="sns.lineplot(data=df, x='date', y='price', hue='ticker')"),
    dict(id="rx-450", section='sklearn', level='basics', topic='splitting', front='80/20 split, reproducible, keeping the class shares',
         back='X_tr, X_te, y_tr, y_te = train_test_split(\n    X, y, test_size=0.2, random_state=0, stratify=y)'),
    dict(id="rx-451", section='sklearn', level='basics', topic='models', front='Fit, predict and score a linear regression',
         back='model = LinearRegression().fit(X_tr, y_tr)\npred = model.predict(X_te)\nmodel.score(X_te, y_te)   # R²'),
    dict(id="rx-452", section='sklearn', level='basics', topic='models', front='Coefficients and intercept of a fitted linear model',
         back='model.coef_, model.intercept_'),
    dict(id="rx-453", section='sklearn', level='basics', topic='models', front='Probability of class 1 from a classifier',
         back='clf = LogisticRegression(max_iter=1000).fit(X_tr, y_tr)\np = clf.predict_proba(X_te)[:, 1]'),
    dict(id="rx-454", section='sklearn', level='basics', topic='metrics', front='Accuracy, ROC AUC and the confusion matrix',
         back='accuracy_score(y_te, pred), roc_auc_score(y_te, p)\nconfusion_matrix(y_te, pred)'),
    dict(id="rx-455", section='sklearn', level='basics', topic='metrics', front='RMSE, MAE and R² of a regression',
         back='root_mean_squared_error(y, pred), mean_absolute_error(y, pred), r2_score(y, pred)'),
    dict(id="rx-456", section='sklearn', level='basics', topic='preprocessing', front='Standardize features, fitting on the training set only',
         back='sc = StandardScaler().fit(X_tr)\nX_tr_s, X_te_s = sc.transform(X_tr), sc.transform(X_te)'),
    dict(id="rx-457", section='sklearn', level='core', topic='pipelines', front='Scaler and model as one estimator',
         back='pipe = make_pipeline(StandardScaler(), LogisticRegression())\npipe.fit(X_tr, y_tr)'),
    dict(id="rx-458", section='sklearn', level='core', topic='validation', front='5-fold cross-validated ROC AUC',
         back="cross_val_score(pipe, X, y, cv=5, scoring='roc_auc')"),
    dict(id="rx-459", section='sklearn', level='core', topic='validation', front='Time-ordered folds (never train on the future)',
         back='cross_val_score(model, X, y, cv=TimeSeriesSplit(n_splits=5))'),
    dict(id="rx-460", section='sklearn', level='core', topic='validation', front='Shuffled, stratified 5-fold splitter',
         back='StratifiedKFold(n_splits=5, shuffle=True, random_state=0)'),
    dict(id="rx-461", section='sklearn', level='core', topic='tuning', front='Grid search over the regularisation strength C',
         back="gs = GridSearchCV(pipe, {'logisticregression__C': [0.1, 1, 10]}, cv=5)\ngs.fit(X, y)\ngs.best_params_, gs.best_score_"),
    dict(id="rx-462", section='sklearn', level='core', topic='preprocessing', front='One-hot the text columns, scale the numeric ones',
         back="ColumnTransformer([\n    ('cat', OneHotEncoder(handle_unknown='ignore'), ['side']),\n    ('num', StandardScaler(), ['price', 'qty'])])"),
    dict(id="rx-463", section='sklearn', level='core', topic='preprocessing', front='Median imputation inside a pipeline',
         back="make_pipeline(SimpleImputer(strategy='median'), Ridge())"),
    dict(id="rx-464", section='sklearn', level='core', topic='metrics', front='Precision, recall and F1 for every class',
         back='print(classification_report(y_te, pred))'),
    dict(id="rx-465", section='sklearn', level='core', topic='models', front='Ridge and Lasso regressions',
         back='Ridge(alpha=1.0).fit(X, y)\nLasso(alpha=0.1).fit(X, y)'),
    dict(id="rx-466", section='sklearn', level='core', topic='models', front='Random forest and its feature importances',
         back='rf = RandomForestClassifier(n_estimators=200, random_state=0)\nrf.fit(X_tr, y_tr).feature_importances_'),
    dict(id="rx-467", section='sklearn', level='core', topic='unsupervised', front='PCA: 2 components and the variance they explain',
         back='pca = PCA(n_components=2).fit(X)\nZ = pca.transform(X)\npca.explained_variance_ratio_'),
    dict(id="rx-468", section='sklearn', level='core', topic='unsupervised', front='k-means with 3 clusters',
         back='km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X)\nkm.labels_'),
    dict(id="rx-469", section='sklearn', level='advanced', topic='validation', front='Out-of-fold probability for every row',
         back="cross_val_predict(model, X, y, cv=5, method='predict_proba')[:, 1]"),
    dict(id="rx-470", section='sklearn', level='advanced', topic='imbalance', front='Reweight classes in a classifier',
         back="LogisticRegression(class_weight='balanced')"),
    dict(id="rx-471", section='sklearn', level='advanced', topic='thresholds', front='False and true positive rates for every threshold',
         back='fpr, tpr, thr = roc_curve(y_te, p)'),
    dict(id="rx-472", section='stats', level='basics', topic='hypothesis testing', front='Two-sample t-test without assuming equal variances (Welch)',
         back='stats.ttest_ind(a, b, equal_var=False)'),
    dict(id="rx-473", section='stats', level='basics', topic='correlation', front='Pearson and Spearman correlation, with p-values',
         back='stats.pearsonr(x, y)\nstats.spearmanr(x, y)'),
    dict(id="rx-474", section='stats', level='basics', topic='distributions', front='100 samples from N(0, 2²) with SciPy',
         back='stats.norm(loc=0, scale=2).rvs(size=100, random_state=0)'),
    dict(id="rx-475", section='stats', level='basics', topic='estimation', front='Median and interquartile range',
         back='np.median(x), stats.iqr(x)'),
    dict(id="rx-476", section='stats', level='core', topic='distributions', front='Normal density at 0, P(Z > 2), and the two-sided p-value of z',
         back='stats.norm.pdf(0), stats.norm.sf(2)\n2 * stats.norm.sf(abs(z))'),
    dict(id="rx-477", section='stats', level='core', topic='estimation', front='95% t-interval in one call',
         back='stats.t.interval(0.95, df=len(x) - 1, loc=x.mean(), scale=stats.sem(x))'),
    dict(id="rx-478", section='stats', level='core', topic='hypothesis testing', front='Paired t-test (before / after on the same units)',
         back='stats.ttest_rel(before, after)'),
    dict(id="rx-479", section='stats', level='core', topic='hypothesis testing', front='Chi-square test of independence of two categorical columns',
         back="chi2, p, dof, expected = stats.chi2_contingency(\n    pd.crosstab(df['a'], df['b']))"),
    dict(id="rx-480", section='stats', level='core', topic='hypothesis testing', front='One-way ANOVA across three groups',
         back='stats.f_oneway(g1, g2, g3)'),
    dict(id="rx-481", section='stats', level='core', topic='regression', front='OLS on arrays: coefficients, standard errors, p-values',
         back='res = sm.OLS(y, sm.add_constant(X)).fit()\nres.params, res.bse, res.pvalues'),
    dict(id="rx-482", section='stats', level='advanced', topic='regression', front='OLS with heteroskedasticity-robust standard errors',
         back="smf.ols('y ~ x', data=df).fit(cov_type='HC3')"),
    dict(id="rx-483", section='stats', level='advanced', topic='regression', front='Logistic regression with a formula',
         back="smf.logit('y ~ x + C(group)', data=df).fit(disp=0)"),
    dict(id="rx-484", section='stats', level='advanced', topic='hypothesis testing', front='Benjamini-Hochberg adjusted p-values',
         back="from statsmodels.stats.multitest import multipletests\nreject, p_adj, *_ = multipletests(pvals, method='fdr_bh')"),
    dict(id="rx-485", section='stats', level='advanced', topic='estimation', front='Bootstrap 95% CI for the median with SciPy',
         back='stats.bootstrap((x,), np.median, confidence_level=0.95,\n                random_state=0).confidence_interval'),
    dict(id="rx-486", section='stats', level='advanced', topic='distributions', front='Kernel density estimate on a grid',
         back='kde = stats.gaussian_kde(x)\nkde(np.linspace(-3, 3, 100))'),
    dict(id="rx-487", section='stats', level='advanced', topic='power', front='Sample size per group for effect size 0.3 at 80% power',
         back='from statsmodels.stats.power import TTestIndPower\nTTestIndPower().solve_power(effect_size=0.3, power=0.8, alpha=0.05)'),
    dict(id="rx-488", section='quant', level='basics', topic='returns', front='Simple and log returns from a price Series',
         back='p.pct_change(), np.log(p).diff()'),
    dict(id="rx-489", section='quant', level='basics', topic='returns', front='Growth of 1 from daily returns',
         back='(1 + r).cumprod()'),
    dict(id="rx-490", section='quant', level='basics', topic='portfolios', front='Equal-weight portfolio return from a returns table (one column per asset)',
         back='R.mean(axis=1)'),
    dict(id="rx-491", section='quant', level='basics', topic='backtesting', front='Hit rate: share of positive days',
         back='(strat > 0).mean()'),
    dict(id="rx-492", section='quant', level='core', topic='risk', front='Annualized Sharpe ratio (zero risk-free rate)',
         back='r.mean() / r.std() * np.sqrt(252)'),
    dict(id="rx-493", section='quant', level='core', topic='risk', front='Drawdown series and maximum drawdown',
         back='w = (1 + r).cumprod()\ndd = w / w.cummax() - 1\ndd.min()'),
    dict(id="rx-494", section='quant', level='core', topic='risk', front='20-day rolling volatility, annualized',
         back='r.rolling(20).std() * np.sqrt(252)'),
    dict(id="rx-495", section='quant', level='core', topic='risk', front='Beta to the market over the full sample',
         back='r.cov(m) / m.var()'),
    dict(id="rx-496", section='quant', level='core', topic='returns', front='Monthly returns from daily prices',
         back="p.resample('ME').last().pct_change()"),
    dict(id="rx-497", section='quant', level='core', topic='portfolios', front='Portfolio return from a weights table (rows = dates, columns = assets)',
         back='(W.shift(1) * R).sum(axis=1)   # weights decided the day before'),
    dict(id="rx-498", section='quant', level='core', topic='factor research', front='Cross-sectional z-score of a signal on each date',
         back="g = df.groupby('date')['score']\n(df['score'] - g.transform('mean')) / g.transform('std')"),
    dict(id="rx-499", section='quant', level='core', topic='labels', front='Next-day return per ticker (a target, never a feature)',
         back="df.groupby('ticker')['ret'].shift(-1)"),
    dict(id="rx-500", section='quant', level='core', topic='backtesting', front='Net returns after a 5 bp cost per unit of position traded',
         back='gross = pos.shift(1) * ret\nnet = gross - 0.0005 * pos.diff().abs()'),
    dict(id="rx-501", section='quant', level='advanced', topic='factor research', front='Information coefficient per date (Spearman of signal vs forward return)',
         back="df.groupby('date')[['signal', 'fwd_ret']].apply(\n    lambda g: g['signal'].corr(g['fwd_ret'], method='spearman'))"),
    dict(id="rx-502", section='quant', level='advanced', topic='factor research', front='Long-short return: top quintile minus bottom quintile, per date',
         back="q = df.groupby('date')['signal'].transform(\n    lambda s: pd.qcut(s, 5, labels=False))\nby = df.groupby([df['date'], q])['fwd_ret'].mean().unstack()\nby[4] - by[0]"),
    dict(id="rx-503", section='quant', level='advanced', topic='risk', front='Historical 99% VaR and expected shortfall of daily returns',
         back='var = -np.quantile(r, 0.01)\nes = -r[r <= -var].mean()'),
    dict(id="rx-504", section='quant', level='advanced', topic='microstructure', front='Signed volume per minute from trades',
         back="sv = np.where(df['side'] == 'buy', 1, -1) * df['qty']\ndf.assign(sv=sv).resample('1min', on='ts')['sv'].sum()"),
    dict(id="rx-505", section='pandas', level='core', topic='missing data', front='Drop rows missing a price only; fill other gaps column by column',
         back="df.dropna(subset=['price'])\ndf.fillna({'qty': 0, 'side': 'unknown'})"),
    dict(id="rx-506", section='pandas', level='core', topic='dates & times', front='Keep weekdays only',
         back="df[df['date'].dt.dayofweek < 5]   # Monday = 0"),
    dict(id="rx-507", section='numpy', level='core', topic='missing data', front='Keep only the finite values (no NaN or inf)',
         back='a[np.isfinite(a)]'),
    dict(id="rx-508", section='python', level='basics', topic='strings', front='Print variables with their names while debugging',
         back="print(f'{x=}, {len(xs)=}')"),
]

# Study order. Flashcards shows the new cards of a level by rank (position in this list),
# then any unlisted card in file order. NumPy + pandas come first, interleaved by how often
# you'd use them; the other sections follow, ordered by level, section and topic below.
_NUMPY_PANDAS_ORDER = [
    "rx-192", "rx-194", "rx-195", "rx-196", "rx-199", "rx-200", "rx-201", "rx-206",
    "rx-220", "rx-219", "rx-143", "rx-147", "rx-155", "rx-152", "rx-154", "rx-211",
    "rx-332", "rx-214", "rx-333", "rx-216", "rx-229", "rx-340", "rx-221", "rx-222",
    "rx-341", "rx-204", "rx-330", "rx-198", "rx-329", "rx-328", "rx-144", "rx-287",
    "rx-145", "rx-166", "rx-032", "rx-292", "rx-293", "rx-151", "rx-289", "rx-158",
    "rx-291", "rx-334", "rx-225", "rx-226", "rx-213", "rx-215", "rx-223", "rx-228",
    "rx-202", "rx-331", "rx-203", "rx-205", "rx-207", "rx-208", "rx-217", "rx-335",
    "rx-004", "rx-006", "rx-339", "rx-337", "rx-338", "rx-148", "rx-298", "rx-288",
    "rx-290", "rx-153", "rx-294", "rx-156", "rx-157", "rx-160", "rx-295", "rx-296",
    "rx-297", "rx-161", "rx-165", "rx-231", "rx-212", "rx-008", "rx-232", "rx-233",
    "rx-209", "rx-168", "rx-163", "rx-164", "rx-030", "rx-167", "rx-300", "rx-162",
    "rx-150", "rx-149", "rx-146", "rx-169", "rx-299", "rx-034", "rx-159", "rx-230",
    "rx-218", "rx-227", "rx-224", "rx-023", "rx-027", "rx-336", "rx-210", "rx-197",
    "rx-012", "rx-234", "rx-003", "rx-193", "rx-342", "rx-239", "rx-026", "rx-243",
    "rx-171", "rx-172", "rx-173", "rx-177", "rx-344", "rx-014", "rx-345", "rx-346",
    "rx-347", "rx-348", "rx-303", "rx-185", "rx-186", "rx-187", "rx-184", "rx-349",
    "rx-350", "rx-351", "rx-018", "rx-019", "rx-301", "rx-302", "rx-309", "rx-310",
    "rx-343", "rx-505", "rx-359", "rx-024", "rx-304", "rx-175", "rx-176", "rx-305",
    "rx-306", "rx-360", "rx-361", "rx-240", "rx-241", "rx-357", "rx-356", "rx-358",
    "rx-028", "rx-174", "rx-308", "rx-307", "rx-352", "rx-353", "rx-354", "rx-355",
    "rx-369", "rx-370", "rx-371", "rx-245", "rx-246", "rx-010", "rx-178", "rx-179",
    "rx-372", "rx-007", "rx-005", "rx-362", "rx-363", "rx-364", "rx-365", "rx-311",
    "rx-312", "rx-313", "rx-314", "rx-366", "rx-367", "rx-249", "rx-250", "rx-251",
    "rx-252", "rx-506", "rx-016", "rx-017", "rx-248", "rx-315", "rx-507", "rx-235",
    "rx-242", "rx-377", "rx-376", "rx-375", "rx-236", "rx-237", "rx-380", "rx-238",
    "rx-378", "rx-379", "rx-381", "rx-382", "rx-170", "rx-181", "rx-317", "rx-180",
    "rx-316", "rx-318", "rx-319", "rx-320", "rx-373", "rx-247", "rx-386", "rx-383",
    "rx-374", "rx-384", "rx-256", "rx-385", "rx-029", "rx-183", "rx-253", "rx-254",
    "rx-255", "rx-033", "rx-182", "rx-244", "rx-022", "rx-013", "rx-368", "rx-001",
    "rx-031", "rx-257", "rx-387", "rx-259", "rx-388", "rx-188", "rx-321", "rx-322",
    "rx-021", "rx-389", "rx-390", "rx-392", "rx-391", "rx-393", "rx-323", "rx-324",
    "rx-025", "rx-011", "rx-189", "rx-260", "rx-261", "rx-325", "rx-326", "rx-327",
    "rx-263", "rx-015", "rx-264", "rx-394", "rx-395", "rx-396", "rx-397", "rx-398",
    "rx-020", "rx-265", "rx-258", "rx-190", "rx-191", "rx-262", "rx-002", "rx-009",
]
_SECTION_ORDER = ["python", "stats", "quant", "plotting", "sklearn"]
_TOPIC_ORDER = {
    "python": ["basics", "lists", "iteration", "dicts", "strings", "sorting", "comprehensions", "sets", "testing",
               "counting", "functions", "errors", "heaps", "bisect", "deque", "itertools", "random", "statistics",
               "math", "dates", "files", "classes", "functools"],
    "stats": ["estimation", "distributions", "hypothesis testing", "correlation", "simulation", "regression", "power"],
    "quant": ["returns", "backtesting", "risk", "portfolios", "microstructure", "factor research", "labels"],
    "plotting": ["figures", "charts", "pandas plotting", "axes", "layout", "annotations", "seaborn", "dates"],
    "sklearn": ["splitting", "models", "metrics", "preprocessing", "pipelines", "validation", "tuning",
                "unsupervised", "persistence", "imbalance", "thresholds", "probabilities", "targets"],
}


def _other_sections_order():
    lvl = {"basics": 0, "core": 1, "advanced": 2}
    rest = [(i, c) for i, c in enumerate(RECALL_EXTRA) if c["section"] in _SECTION_ORDER]

    def key(ic):
        i, c = ic
        topics = _TOPIC_ORDER[c["section"]]
        t = topics.index(c["topic"]) if c["topic"] in topics else len(topics)
        return lvl[c["level"]], _SECTION_ORDER.index(c["section"]), t, i
    return [c["id"] for _, c in sorted(rest, key=key)]


ESSENTIALS_ORDER = _NUMPY_PANDAS_ORDER + _other_sections_order()


PREDICT = [
    # ---------------------------------------------------------------- pandas: groupby
    dict(id="po-001", section="pandas", level="core", topic="transform vs agg", code="""
df = pd.DataFrame({"g": ["a", "a", "b"], "x": [1, 2, 3]})
print(df.groupby("g")["x"].agg("sum").shape)
print(df.groupby("g")["x"].transform("sum").shape)
""", note="`agg` returns one row per group; `transform` returns one value per original row, aligned to the input index."),
    dict(id="po-002", section="pandas", level="core", topic="transform vs agg", code="""
df = pd.DataFrame({"g": ["a", "a", "b"], "x": [1, 2, 3]})
df["share"] = df["x"] / df.groupby("g")["x"].sum()
df
""", note="Dividing by the aggregated Series aligns on the **index** (0, 1, 2 vs 'a', 'b'): nothing matches, so every value is NaN. Use `transform('sum')`."),
    dict(id="po-003", section="pandas", level="core", topic="NaN group keys", code="""
df = pd.DataFrame({"k": ["x", None, "x", None], "v": [1, 2, 3, 4]})
df.groupby("k")["v"].sum()
""", note="Rows whose key is missing are dropped by default. Pass `dropna=False` to keep a NaN group."),
    dict(id="po-004", section="pandas", level="core", topic="size vs count", code="""
df = pd.DataFrame({"g": ["a", "a", "b"], "x": [1.0, None, 3.0]})
g = df.groupby("g")["x"]
print(g.size().tolist(), g.count().tolist())
""", note="`size` counts rows; `count` counts non-missing values."),
    dict(id="po-005", section="pandas", level="core", topic="as_index", code="""
df = pd.DataFrame({"g": ["b", "a", "b"], "x": [1, 2, 3]})
df.groupby("g", as_index=False)["x"].sum()
""", note="`as_index=False` keeps the key as a column, and groups come out **sorted** by key (`sort=False` keeps first-seen order)."),
    dict(id="po-006", section="pandas", level="advanced", topic="categorical groupby", code="""
s = pd.Series(pd.Categorical(["a", "a"], categories=["a", "b"]))
pd.DataFrame({"c": s, "v": [1, 2]}).groupby("c")["v"].sum()
""", note="pandas 3 changed the default to `observed=True`: categories with no rows are no longer listed (pandas 2 showed `b` with 0, plus a FutureWarning)."),
    dict(id="po-007", section="pandas", level="core", topic="cumcount", code="""
df = pd.DataFrame({"user": ["u1", "u2", "u1", "u1"]})
df.groupby("user").cumcount().tolist()
""", note="`cumcount` numbers rows within each group from 0, in the current row order."),
    # ---------------------------------------------------------------- pandas: merge
    dict(id="po-008", section="pandas", level="core", topic="merge with duplicate keys", code="""
left = pd.DataFrame({"k": [1, 1, 2], "a": ["x", "y", "z"]})
right = pd.DataFrame({"k": [1, 1, 3], "b": ["p", "q", "r"]})
len(left.merge(right, on="k"))
""", note="Each left row with key 1 matches each right row with key 1: 2 x 2 = 4 rows; key 2 and 3 don't match (inner join)."),
    dict(id="po-009", section="pandas", level="core", topic="merge with duplicate keys", code="""
left = pd.DataFrame({"k": [1, 2], "a": [10, 20]})
right = pd.DataFrame({"k": [1, 1], "b": [7, 8]})
len(left.merge(right, on="k", how="left"))
""", note="A **left** join can still return more rows than the left table when right keys repeat. `validate='many_to_one'` would raise."),
    dict(id="po-010", section="pandas", level="core", topic="merge suffixes", code="""
a = pd.DataFrame({"id": [1], "v": [10]})
b = pd.DataFrame({"id": [1], "v": [20]})
a.merge(b, on="id").columns.tolist()
""", note="Overlapping non-key columns get `_x` / `_y` suffixes; change them with `suffixes=('_left', '_right')`."),
    dict(id="po-011", section="pandas", level="advanced", topic="merge on NaN keys", code="""
a = pd.DataFrame({"k": [1.0, np.nan], "a": [1, 2]})
b = pd.DataFrame({"k": [np.nan], "b": [9]})
a.merge(b, on="k")
""", note="Unlike SQL, pandas **matches NaN keys with each other** in merges. Drop or fill missing keys first."),
    dict(id="po-012", section="pandas", level="core", topic="concat index", code="""
a = pd.DataFrame({"x": [1, 2]})
b = pd.DataFrame({"x": [3]})
pd.concat([a, b]).index.tolist()
""", note="`concat` keeps the original labels, so the index has duplicates; pass `ignore_index=True` for 0..n-1."),
    # ---------------------------------------------------------------- pandas: shift / time
    dict(id="po-013", section="pandas", level="basics", topic="shift direction", code="""
s = pd.Series([10, 20, 30])
print(s.shift(1).tolist())
print(s.shift(-1).tolist())
""", note="`shift(1)` moves values **down**: each row sees the previous one (the past). `shift(-1)` brings the next row up (the future)."),
    dict(id="po-014", section="pandas", level="core", topic="pct_change", code="""
s = pd.Series([100.0, 110.0, 99.0])
s.pct_change().round(4).tolist()
""", note="`pct_change` = x / x.shift(1) - 1, NaN on the first row."),
    dict(id="po-015", section="pandas", level="core", topic="rolling warm-up", code="""
s = pd.Series([1.0, 2.0, 3.0, 4.0])
print(s.rolling(3).mean().tolist())
print(s.rolling(3, min_periods=1).mean().tolist())
""", note="By default a window needs all of its observations, so the first `window - 1` results are NaN."),
    dict(id="po-016", section="pandas", level="basics", topic="diff", code="""
s = pd.Series([5, 8, 6])
s.diff().tolist()
""", note="`diff()` is x - x.shift(1); the result is float because of the leading NaN."),
    dict(id="po-017", section="pandas", level="core", topic="resample labels", code="""
s = pd.Series(1, index=pd.date_range("2024-01-30", periods=4, freq="D"))
s.resample("ME").sum()
""", note="`'ME'` buckets by calendar month and labels each bucket by its **month end**."),
    dict(id="po-018", section="pandas", level="core", topic="date_range", code="""
pd.date_range("2024-01-31", periods=3, freq="ME").strftime("%Y-%m-%d").tolist()
""", note="Month-end frequency handles different month lengths (and leap years) for you."),
    dict(id="po-019", section="pandas", level="core", topic="cumsum and NaN", code="""
pd.Series([1, np.nan, 2]).cumsum().tolist()
""", note="Cumulative functions skip NaN (the position stays NaN) and keep accumulating afterwards."),
    # ---------------------------------------------------------------- pandas: binning
    dict(id="po-020", section="pandas", level="core", topic="cut edges", code="""
pd.cut([0, 5, 10], bins=[0, 5, 10]).astype(str).tolist()
""", note="Bins are right-closed `(a, b]` by default, so the left edge 0 falls outside every bin (NaN)."),
    dict(id="po-021", section="pandas", level="core", topic="cut edges", code="""
pd.cut([0, 5, 10], bins=[0, 5, 10], right=False).astype(str).tolist()
""", note="With `right=False` bins are `[a, b)`: now 0 is in, but the top edge 10 falls out."),
    dict(id="po-022", section="pandas", level="advanced", topic="cut include_lowest", code="""
pd.cut([0, 5, 10], bins=[0, 5, 10], include_lowest=True).astype(str).tolist()
""", note="`include_lowest=True` makes the first interval closed on the left too."),
    dict(id="po-023", section="pandas", level="core", topic="qcut vs cut", code="""
x = pd.Series([1, 2, 3, 4, 100])
print(pd.cut(x, 2, labels=False).tolist())
print(pd.qcut(x, 2, labels=False).tolist())
""", note="`cut` splits the **range** into equal widths (the outlier gets a bin to itself); `qcut` splits by **quantiles** (equal counts)."),
    # ---------------------------------------------------------------- pandas: counting/sorting
    dict(id="po-024", section="pandas", level="basics", topic="value_counts sorting", code="""
pd.Series(["b", "a", "b", "c", "a", "b"]).value_counts()
""", note="`value_counts` sorts by count, descending; use `.sort_index()` for label order."),
    dict(id="po-025", section="pandas", level="core", topic="value_counts and NaN", code="""
s = pd.Series(["x", None, "x"])
print(s.value_counts().to_dict())
print(s.value_counts(dropna=False).to_dict())
""", note="Missing values are excluded unless `dropna=False`."),
    dict(id="po-026", section="pandas", level="core", topic="nunique and NaN", code="""
pd.Series([1, 1, np.nan, 2]).nunique()
""", note="`nunique` ignores NaN by default (`dropna=False` counts it)."),
    dict(id="po-027", section="pandas", level="core", topic="rank methods", code="""
s = pd.Series([10, 20, 20, 30])
print(s.rank().tolist())
print(s.rank(method="min").tolist())
print(s.rank(method="first").tolist())
""", note="Default `average` shares tied ranks; `min` is competition ranking; `first` breaks ties by position."),
    dict(id="po-028", section="pandas", level="core", topic="sort and NaN", code="""
pd.Series([3, np.nan, 1]).sort_values().tolist()
""", note="NaN goes last whatever the direction (`na_position='first'` to change it)."),
    dict(id="po-029", section="pandas", level="core", topic="drop_duplicates keep", code="""
df = pd.DataFrame({"id": [1, 1, 2], "v": ["old", "new", "x"]})
df.drop_duplicates("id", keep="last")["v"].tolist()
""", note="`subset` defines duplicates; `keep` decides which copy survives (by row position)."),
    # ---------------------------------------------------------------- pandas: indexing
    dict(id="po-030", section="pandas", level="basics", topic="loc vs iloc", code="""
s = pd.Series([10, 20, 30], index=[2, 0, 1])
print(s.loc[0], s.iloc[0])
""", note="`loc` uses **labels** (label 0 is the second element); `iloc` uses **positions**."),
    dict(id="po-031", section="pandas", level="basics", topic="slice ends", code="""
s = pd.Series([1, 2, 3, 4], index=["a", "b", "c", "d"])
print(s.loc["a":"c"].tolist())
print(s.iloc[0:2].tolist())
""", note="Label slices **include** the end label; positional slices exclude the end, like Python lists."),
    dict(id="po-032", section="pandas", level="core", topic="integer index []", code="""
s = pd.Series([10, 20, 30], index=[1, 2, 3])
s[1]
""", note="With an integer index, `s[1]` is a **label** lookup. Write `.loc` or `.iloc` to be explicit."),
    dict(id="po-033", section="pandas", level="core", topic="boolean logic", code="""
s = pd.Series([1, 5, 9])
try:
    s[s > 2 and s < 8]
except ValueError as e:
    print("ValueError:", str(e)[:45])
s[(s > 2) & (s < 8)].tolist()
""", note="`and`/`or` need a single True/False; element-wise logic needs `&`, `|`, `~`, with parentheses."),
    dict(id="po-034", section="pandas", level="core", topic="isin and NaN", code="""
pd.Series([1.0, np.nan]).isin([np.nan]).tolist()
""", note="`isin` treats NaN as matching NaN, unlike `==`."),
    dict(id="po-035", section="pandas", level="core", topic="NaN comparisons", code="""
s = pd.Series([1.0, np.nan])
print((s == np.nan).tolist())
print(s.isna().tolist())
""", note="NaN is never equal to anything, itself included: always use `isna()`."),
    # ---------------------------------------------------------------- pandas: copies & dtypes
    dict(id="po-036", section="pandas", level="advanced", topic="copy-on-write", code="""
df = pd.DataFrame({"a": [1, 2, 3]})
sub = df[df["a"] > 1]
sub["a"] = 0
df["a"].tolist()
""", note="Since Copy-on-Write (pandas 3), a selection behaves like a copy: modifying `sub` never changes `df`. Use `df.loc[mask, 'a'] = 0`."),
    dict(id="po-037", section="pandas", level="advanced", topic="chained assignment", code="""
import warnings
df = pd.DataFrame({"a": [1, 2, 3], "b": [0, 0, 0]})
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    df[df["a"] > 1]["b"] = 9
df["b"].tolist()
""", note="Chained assignment `df[mask]['b'] = ...` writes into a temporary and never reaches `df` (pandas 3 warns with `ChainedAssignmentError`)."),
    dict(id="po-038", section="pandas", level="core", topic="int + NaN", code="""
pd.Series([1, 2, None]).dtype
""", note="NumPy int columns can't hold NaN, so a missing value upcasts to float64. The nullable `Int64` dtype keeps integers."),
    dict(id="po-039", section="pandas", level="advanced", topic="string dtype", code="""
pd.Series(["a", "b"]).dtype
""", note="pandas 3 infers its new string dtype (`str`, NaN as missing value) for text; pandas 2 used `object`."),
    dict(id="po-040", section="pandas", level="core", topic="str.contains and NaN", code="""
print(pd.Series(["pro", None]).str.contains("pro").tolist())
print(pd.Series(["pro", None], dtype=object).str.contains("pro").tolist())
""", note="With pandas 3's `str` dtype, string predicates return False for missing values; on object columns they return a missing value (None here), which breaks boolean indexing. `na=False` makes both explicit."),
    dict(id="po-041", section="pandas", level="core", topic="astype(int) truncation", code="""
pd.Series([1.7, -1.7]).astype(int).tolist()
""", note="`astype(int)` truncates toward zero; round first if that's what you mean."),
    dict(id="po-042", section="pandas", level="basics", topic="mean of booleans", code="""
pd.Series([True, False, True, True]).mean()
""", note="True counts as 1, so the mean of a boolean column is the share of True (a rate)."),
    dict(id="po-043", section="pandas", level="core", topic="map vs replace", code="""
s = pd.Series(["a", "b", "z"])
print(s.map({"a": 1, "b": 2}).tolist())
print(s.replace({"a": "A"}).tolist())
""", note="`map(dict)` turns unmapped values into NaN; `replace(dict)` leaves them alone."),
    dict(id="po-044", section="pandas", level="core", topic="where vs mask", code="""
s = pd.Series([-1.0, np.nan, 2.0])
print(s.where(s > 0, 0).tolist())
print(s.mask(s < 0, 0).tolist())
""", note="`where` keeps values where the condition is True. NaN > 0 is False, so `where` replaces NaN too; `mask` replaces only where its condition is True."),
    dict(id="po-045", section="pandas", level="core", topic="pivot_table default", code="""
df = pd.DataFrame({"r": ["N", "N", "S"], "v": [10, 20, 5]})
df.pivot_table(index="r", values="v")
""", note="`pivot_table` aggregates with **mean** unless you pass `aggfunc`."),
    dict(id="po-046", section="pandas", level="advanced", topic="stack keeps NaN", code="""
df = pd.DataFrame({"a": [1.0, np.nan]})
len(df.stack())
""", note="Since pandas 3, `stack()` keeps missing values (the old `dropna=True` default is gone); call `.dropna()` yourself."),
    dict(id="po-047", section="pandas", level="core", topic="idxmax returns a label", code="""
s = pd.Series([3, 9, 9], index=["x", "y", "z"])
print(s.idxmax(), s.max())
""", note="`idxmax` returns the **label** of the first maximum; `max` the value."),
    # ---------------------------------------------------------------- numpy
    dict(id="po-048", section="numpy", level="core", topic="views vs copies", code="""
a = np.arange(5)
b = a[1:3]
b[0] = 99
a
""", note="Basic slices are **views**: writing through `b` changes `a`."),
    dict(id="po-049", section="numpy", level="core", topic="views vs copies", code="""
a = np.arange(5)
b = a[[1, 2]]
b[0] = 99
a
""", note="Fancy (integer-array) indexing returns a **copy**, so `a` is untouched."),
    dict(id="po-050", section="numpy", level="basics", topic="broadcasting", code="""
(np.ones((3, 1)) + np.ones(4)).shape
""", note="Shapes align from the right: (3, 1) and (4,) broadcast to (3, 4)."),
    dict(id="po-051", section="numpy", level="core", topic="keepdims", code="""
X = np.ones((2, 3))
print(X.sum(axis=1).shape, X.sum(axis=1, keepdims=True).shape)
""", note="`keepdims=True` keeps a length-1 axis so the result broadcasts back against `X`."),
    dict(id="po-052", section="numpy", level="core", topic="arange with floats", code="""
len(np.arange(0.1, 0.4, 0.1))
""", note="Float steps accumulate rounding error, so the stop value can sneak in (here 4 values, not 3). Use `np.linspace` for float grids."),
    dict(id="po-053", section="numpy", level="advanced", topic="integer overflow", code="""
np.array([200], dtype=np.uint8) + np.uint8(100)
""", note="Fixed-width integers wrap around silently: 300 mod 256 = 44."),
    dict(id="po-054", section="numpy", level="core", topic="round half to even", code="""
np.round([0.5, 1.5, 2.5])
""", note="NumPy (and Python's `round`) use banker's rounding: halves go to the nearest **even** number."),
    dict(id="po-055", section="numpy", level="core", topic="reshape order", code="""
np.arange(6).reshape(2, 3).T.ravel()
""", note="`reshape` fills row by row; `.T.ravel()` reads the transposed array row by row, i.e. the original column by column."),
    dict(id="po-056", section="numpy", level="basics", topic="argsort", code="""
np.argsort([30, 10, 20])
""", note="`argsort` returns the **indices** that would sort the array, not the ranks."),
    dict(id="po-057", section="numpy", level="core", topic="nan propagation", code="""
x = np.array([1.0, np.nan, 3.0])
print(x.mean(), np.nanmean(x))
""", note="Any NaN poisons the plain reduction; the `nan*` functions skip missing values."),
    # ---------------------------------------------------------------- sklearn / stats
    dict(id="po-058", section="sklearn", level="core", topic="std ddof", code="""
x = np.array([1.0, 2.0, 3.0, 4.0])
print(np.std(x), pd.Series(x).std())
""", note="NumPy defaults to the population std (`ddof=0`), pandas to the sample std (`ddof=1`). `StandardScaler` uses ddof=0."),
    dict(id="po-059", section="sklearn", level="core", topic="classes_ order", code="""
from sklearn.linear_model import LogisticRegression
m = LogisticRegression().fit([[0], [1], [2], [3]], ["yes", "no", "yes", "no"])
m.classes_
""", note="Columns of `predict_proba` follow `classes_`, the **sorted** labels, so here column 1 is 'yes'."),
    dict(id="po-060", section="sklearn", level="core", topic="train_test_split sizes", code="""
from sklearn.model_selection import train_test_split
a, b = train_test_split(np.arange(10), test_size=0.25, random_state=0)
print(len(a), len(b))
""", note="The test size is rounded **up**: ceil(0.25 x 10) = 3."),
    dict(id="po-061", section="sklearn", level="core", topic="predict vs predict_proba", code="""
from sklearn.linear_model import LogisticRegression
X, y = np.array([[0], [1], [2], [3]]), np.array([0, 0, 1, 1])
m = LogisticRegression().fit(X, y)
print(m.predict([[2.2]]), m.predict_proba([[2.2]]).round(3))
""", note="`predict` thresholds the class-1 probability at 0.5; ranking metrics like ROC AUC need `predict_proba`."),
    dict(id="po-062", section="stats", level="core", topic="Pearson vs Spearman", code="""
x = np.arange(1, 8)
y = np.exp(x)
print(round(np.corrcoef(x, y)[0, 1], 3), pd.Series(x).corr(pd.Series(y), method="spearman"))
""", note="A perfectly monotonic but curved relationship has Spearman 1.0 and a lower Pearson."),
    # ------------------------------------------------------------ python (new)
    dict(id="po-063", section='python', level='basics', topic='slicing', code="""
xs = [10, 20, 30, 40, 50]
xs[1:3], xs[-2:], xs[::2]
""", note='The end of a slice is excluded; negative indices count from the end; the third number is the step.'),
    dict(id="po-064", section='python', level='basics', topic='slicing', code="""
xs = [1, 2, 3]
print(xs[5:])
print(xs[1:100])
xs[3]
""", note='Slices never raise: out-of-range bounds are clipped. Indexing one element past the end does raise `IndexError`.'),
    dict(id="po-065", section='python', level='basics', topic='aliasing', code="""
a = [1, 2]
b = a
b.append(3)
c = a.copy()
c.append(4)
a
""", note='`b = a` binds a second name to the **same** list, so appending through `b` changes `a`. `a.copy()` makes a new list.'),
    dict(id="po-066", section='python', level='advanced', topic='aliasing', code="""
grid = [[0] * 2] * 2
grid[0][0] = 1
grid
""", note='`[row] * 2` repeats a reference to the same inner list. Build rows independently: `[[0] * 2 for _ in range(2)]`.'),
    dict(id="po-067", section='python', level='core', topic='functions', code="""
def add(x, acc=[]):
    acc.append(x)
    return acc

add(1)
add(2)
""", note='The default list is created once, when the function is defined, and shared by every call. Use `acc=None` and create the list inside.'),
    dict(id="po-068", section='python', level='core', topic='numbers', code="""
-7 // 2, -7 % 2, 7 / 2
""", note='`//` floors toward minus infinity (−3.5 → −4), and `%` takes the sign of the divisor so that `(a // b) * b + a % b == a`.'),
    dict(id="po-069", section='python', level='basics', topic='numbers', code="""
0.1 + 0.2 == 0.3, abs(0.1 + 0.2 - 0.3) < 1e-9
""", note="Binary floating point can't represent 0.1 exactly. Compare floats with a tolerance (`math.isclose`, `np.isclose`)."),
    dict(id="po-070", section='python', level='core', topic='numbers', code="""
round(2.5), round(3.5), round(2.675, 2)
""", note="Python rounds halves to the even neighbour (banker's rounding), and 2.675 is stored as 2.67499999..., so it rounds down."),
    dict(id="po-071", section='python', level='basics', topic='numbers', code="""
int(3.9), int(-3.9), int("42"), float("1e3")
""", note="`int()` truncates toward zero (it doesn't round), and it parses integer strings; `float()` understands scientific notation."),
    dict(id="po-072", section='python', level='basics', topic='numbers', code="""
divmod(17, 5), 2 ** 10, 7 / 2, 7 // 2
""", note='`/` always returns a float; `//` is floor division; `divmod` returns both quotient and remainder.'),
    dict(id="po-073", section='python', level='basics', topic='strings', code="""
"ab" * 3 + "c", "abc"[::-1], len("héllo")
""", note='Strings support `*` (repeat) and `+` (concatenate) and the same slicing as lists. `len` counts characters, not bytes.'),
    dict(id="po-074", section='python', level='core', topic='strings', code="""
print("a,b,,c".split(","))
print("a  b".split())
print("a  b".split(" "))
""", note='With an explicit separator every occurrence splits, so empty strings appear. With no argument, `split()` splits on runs of whitespace and drops empties.'),
    dict(id="po-075", section='python', level='basics', topic='strings', code="""
s = "abc"
s.upper()
s
""", note='Strings are immutable: methods return a new string and leave `s` unchanged. Assign the result: `s = s.upper()`.'),
    dict(id="po-076", section='python', level='core', topic='strings', code="""
"10" < "9", sorted(["10", "9", "100"])
""", note="Strings compare character by character, so '1' < '9' decides it. Convert to numbers before sorting numeric text."),
    dict(id="po-077", section='python', level='core', topic='strings', code="""
f"{3.14159:.2f}|{42:>5}|{0.256:.1%}|{1234567:,}|{7:03d}"
""", note='Format specs: `.2f` decimals, `>5` right-align in 5 characters, `.1%` multiply by 100 with one decimal, `,` thousands separator, `03d` zero-pad.'),
    dict(id="po-078", section='python', level='basics', topic='sorting', code="""
xs = [3, 1, 2]
print(xs.sort())
xs
""", note='`list.sort()` sorts in place and returns `None`; `sorted(xs)` returns a new list. `xs = xs.sort()` is a classic bug.'),
    dict(id="po-079", section='python', level='core', topic='sorting', code="""
sorted(["bb", "a", "ccc", "dd"], key=len)
""", note="Python's sort is stable: 'bb' and 'dd' have the same key and keep their original order."),
    dict(id="po-080", section='python', level='core', topic='sorting', code="""
sorted([3, None, 1])
""", note='Python 3 refuses to order `None` against numbers. Filter them out or use a key such as `key=lambda v: (v is None, v)`.'),
    dict(id="po-081", section='python', level='basics', topic='dicts', code="""
d = {"a": 1}
print(d.get("z"))
d["z"]
""", note='`get` returns `None` (or your default) for a missing key; square brackets raise `KeyError`.'),
    dict(id="po-082", section='python', level='core', topic='dicts', code="""
d = {"b": 1, "a": 2}
d["c"] = 3
d["b"] = 9
list(d)
""", note='Dicts keep insertion order. Updating an existing key keeps its original position.'),
    dict(id="po-083", section='python', level='core', topic='dicts', code="""
{len(w): w for w in ["hi", "yo", "hey"]}
""", note='Duplicate keys in a dict comprehension: the last value wins.'),
    dict(id="po-084", section='python', level='core', topic='dicts', code="""
d = {"a": 3, "b": 7, "c": 5}
max(d), max(d, key=d.get), sorted(d, key=d.get)
""", note='Iterating a dict yields its keys, so `max(d)` is the largest **key**. Pass `key=d.get` to compare by value.'),
    dict(id="po-085", section='python', level='basics', topic='sets', code="""
len({1, 1, 2, 2, 3}), {1, 2} | {2, 3}, {1, 2} & {2, 3}, {1, 2} - {2, 3}
""", note='Sets drop duplicates; `|` union, `&` intersection, `-` difference.'),
    dict(id="po-086", section='python', level='basics', topic='truthiness', code="""
bool([]), bool([0]), bool(""), bool("0"), bool(0.0), bool(None)
""", note="Empty containers, zero and `None` are falsy; anything non-empty is truthy, even `[0]` and `'0'`."),
    dict(id="po-087", section='python', level='basics', topic='truthiness', code="""
True + True, sum([True, False, True])
""", note='`bool` is a subclass of `int` (True == 1), which is why summing a list of booleans counts the Trues.'),
    dict(id="po-088", section='python', level='core', topic='identity', code="""
a = [1]
b = [1]
a == b, a is b
""", note='`==` compares values; `is` checks whether two names refer to the same object. Use `is` only for `None`.'),
    dict(id="po-089", section='python', level='basics', topic='iteration', code="""
list(zip([1, 2, 3], "ab")), list(enumerate("ab", start=1))
""", note='`zip` stops at the shortest input (use `itertools.zip_longest` to pad); `enumerate` can start counting at any number.'),
    dict(id="po-090", section='python', level='basics', topic='iteration', code="""
list(range(2, 10, 3)), len(range(10)), list(range(5, 0, -2))
""", note='`range(start, stop, step)` excludes `stop`; a negative step counts down.'),
    dict(id="po-091", section='python', level='core', topic='comprehensions', code="""
[x if x % 2 else -x for x in range(5)]
""", note='An `if/else` before `for` transforms every element (nothing is dropped); an `if` after `for` filters.'),
    dict(id="po-092", section='python', level='core', topic='iteration', code="""
g = (x * x for x in range(3))
print(sum(g))
sum(g)
""", note='A generator can be consumed only once: the second `sum` sees an exhausted iterator and returns 0.'),
    dict(id="po-093", section='python', level='advanced', topic='functions', code="""
fs = [lambda: i for i in range(3)]
[f() for f in fs]
""", note='Closures look up `i` when called, after the loop finished. Bind the value at definition time: `lambda i=i: i`.'),
    dict(id="po-094", section='python', level='basics', topic='unpacking', code="""
first, *mid, last = [1, 2, 3, 4, 5]
first, mid, last
""", note="The starred name collects everything the other names don't take, as a list."),
    dict(id="po-095", section='python', level='basics', topic='lists', code="""
xs = [1, 2, 1, 3]
xs.remove(1)
print(xs)
print(xs.pop(0))
xs
""", note='`remove(v)` deletes the first occurrence of a value; `pop(i)` removes and returns the item at position i.'),
    dict(id="po-096", section='python', level='core', topic='counting', code="""
from collections import Counter
Counter("abracadabra").most_common(3)
""", note="`most_common` sorts by count; equal counts keep first-seen order ('b' before 'r'), not alphabetical order."),
    dict(id="po-097", section='python', level='core', topic='heaps', code="""
import heapq
h = [5, 1, 4, 2]
heapq.heapify(h)
print(h[0])
[heapq.heappop(h) for _ in range(4)]
""", note='`heapq` is a min-heap: `h[0]` is always the smallest item, and repeated `heappop` returns items in ascending order.'),
    dict(id="po-098", section='python', level='core', topic='bisect', code="""
import bisect
xs = [1, 3, 3, 5]
bisect.bisect_left(xs, 3), bisect.bisect_right(xs, 3), bisect.bisect_left(xs, 4)
""", note='`bisect_left` returns the first position where the value could be inserted (before equal items), `bisect_right` the last.'),
    dict(id="po-099", section='python', level='core', topic='exceptions', code="""
def f(x):
    try:
        return 1 / x
    except ZeroDivisionError:
        return "div by zero"
    finally:
        print("finally runs")

f(0)
""", note='`finally` runs whether or not an exception happened, even when the `try` or `except` block returns.'),
    # ------------------------------------------------------------ numpy (new)
    dict(id="po-100", section='numpy', level='basics', topic='arithmetic', code="""
print([1, 2, 3] * 2)
np.array([1, 2, 3]) * 2
""", note='Lists repeat with `*`; NumPy arrays do element-wise arithmetic.'),
    dict(id="po-101", section='numpy', level='basics', topic='dtypes', code="""
np.array([1, 2]).dtype, np.array([1, 2.5]).dtype, np.array([1, 2]) / 2
""", note='One float makes the whole array float64; `/` always produces floats.'),
    dict(id="po-102", section='numpy', level='core', topic='dtypes', code="""
a = np.array([1, 2, 3])
a[0] = 9.7
a
""", note="Assigning into an integer array casts the value to the array's dtype: 9.7 is truncated to 9. Create the array as float if you need decimals."),
    dict(id="po-103", section='numpy', level='core', topic='indexing', code="""
X = np.arange(6).reshape(2, 3)
X[0].shape, X[[0]].shape, X[0:1].shape, X[:, 1].shape
""", note='An integer index drops that axis; a list or a slice keeps it. A single column `X[:, 1]` is 1-D.'),
    dict(id="po-104", section='numpy', level='basics', topic='reductions', code="""
X = np.array([[1, 2], [3, 4]])
print(X.mean(axis=0), X.mean(axis=1), X.sum())
""", note='`axis=0` collapses the rows (one value per column); `axis=1` collapses the columns (one value per row); no axis reduces everything.'),
    dict(id="po-105", section='numpy', level='core', topic='boolean logic', code="""
a = np.array([1, 5, 9])
print((a > 2) & (a < 8))
(a > 2) and (a < 8)
""", note="Use `&`, `|`, `~` with parentheses for element-wise logic. `and`/`or` need a single truth value, which an array doesn't have."),
    dict(id="po-106", section='numpy', level='core', topic='statistics', code="""
x = [1, 2, 3, 4]
print(np.std(x), pd.Series(x).std(), np.std(x, ddof=1))
""", note="NumPy's `std` divides by n (ddof=0); pandas divides by n − 1 (ddof=1). Same data, different answers."),
    dict(id="po-107", section='numpy', level='basics', topic='missing data', code="""
print(np.nan == np.nan, np.isnan(np.nan), np.sum([1, np.nan]), np.nansum([1, np.nan]))
""", note='NaN is not equal to anything, itself included, so test with `isnan`. Most reductions propagate NaN; the `nan*` versions skip it.'),
    dict(id="po-108", section='numpy', level='basics', topic='sorting & ranking', code="""
print(np.argmax([3, 7, 7, 1]), np.unique([3, 1, 3, 2]))
""", note='`argmax` returns the first position of the maximum; `np.unique` returns sorted unique values.'),
    dict(id="po-109", section='numpy', level='core', topic='broadcasting', code="""
(np.ones((3, 1)) + np.ones(4)).shape, (np.ones((2, 3)) * np.arange(3)).shape
""", note='Shapes are aligned from the right; a dimension of 1 (or a missing one) stretches to match: (3, 1) with (4,) gives (3, 4).'),
    dict(id="po-110", section='numpy', level='basics', topic='array creation', code="""
np.arange(12).reshape(-1, 4).shape, np.linspace(0, 1, 5), np.arange(0, 1, 0.25)
""", note='`-1` lets NumPy infer that dimension. `linspace` includes the end point and takes a count; `arange` excludes the stop and takes a step.'),
    dict(id="po-111", section='numpy', level='basics', topic='random sampling', code="""
a = np.random.default_rng(0).random(2)
b = np.random.default_rng(0).random(2)
c = np.random.default_rng(1).random(2)
print((a == b).all(), (a == c).all())
""", note='The same seed gives the same stream of numbers, which is what makes simulations reproducible.'),
    dict(id="po-112", section='numpy', level='basics', topic='cumulative ops', code="""
np.cumsum([1, 2, 3, 4]), np.diff([1, 4, 9, 16]), np.cumprod([1.1, 0.9])
""", note='`diff` returns one element fewer than its input. Growth over two periods is a product: 1.1 × 0.9 = 0.99, not 1.'),
    dict(id="po-113", section='numpy', level='basics', topic='statistics', code="""
print(np.percentile([1, 2, 3, 4], 50), np.median([1, 2, 3, 4]), np.percentile([1, 2, 3, 4], 25))
""", note='By default percentiles interpolate linearly between data points, so the median of an even count is the average of the two middle values.'),
    # ------------------------------------------------------------ pandas (new)
    dict(id="po-114", section='pandas', level='core', topic='alignment', code="""
a = pd.Series([1, 2], index=["x", "y"])
b = pd.Series([10, 20], index=["y", "z"])
a + b
""", note='Arithmetic between Series aligns on the index, not on position: labels present on only one side give NaN. `a.add(b, fill_value=0)` treats them as 0.'),
    dict(id="po-115", section='pandas', level='core', topic='missing data', code="""
print(pd.Series([1, None, 3]).mean(), np.mean(np.array([1, np.nan, 3])))
""", note="pandas reductions skip NaN by default (`skipna=True`); NumPy's propagate it."),
    dict(id="po-116", section='pandas', level='basics', topic='counting', code="""
s = pd.Series([1, None, 3])
print(len(s), s.count(), s.size, s.isna().sum())
""", note='`count()` counts non-missing values; `len` and `size` count every row.'),
    dict(id="po-117", section='pandas', level='basics', topic='selection', code="""
s = pd.Series([5, 1, 7])
print(s[s > 1])
s[s > 1].reset_index(drop=True)
""", note='Filtering keeps the original index labels (0 and 2). `reset_index(drop=True)` renumbers from 0.'),
    dict(id="po-118", section='pandas', level='basics', topic='methods return copies', code="""
df = pd.DataFrame({"a": [1], "b": [2]})
df.drop(columns="b")
list(df.columns)
""", note="Most pandas methods return a new object and leave the original alone: assign the result, `df = df.drop(columns='b')`."),
    dict(id="po-119", section='pandas', level='basics', topic='selection', code="""
df = pd.DataFrame({"x": [1, 2, 3]}, index=[10, 20, 30])
print(df.iloc[0, 0], df.loc[10, "x"], df["x"].iloc[-1])
""", note='`iloc` is by position, `loc` by label. With a non-default index they differ: label 10 is position 0.'),
    dict(id="po-120", section='pandas', level='basics', topic='aggregation', code="""
pd.Series([1, 2, 3, 4], index=["b", "a", "b", "a"]).groupby(level=0).sum()
""", note='`groupby` sorts the group keys by default (`sort=False` keeps first-seen order).'),
    dict(id="po-121", section='pandas', level='basics', topic='sorting & ranking', code="""
pd.Series([3, 1, 2]).sort_values().index.tolist()
""", note="Sorting moves the index labels along with the values; that's how you get 'argsort' in pandas."),
    dict(id="po-122", section='pandas', level='core', topic='dates & times', code="""
pd.to_datetime("03/04/2026"), pd.to_datetime("03/04/2026", dayfirst=True)
""", note="Slashed dates are parsed month-first by default. European exports need `dayfirst=True`, or better an explicit `format='%d/%m/%Y'`."),
    dict(id="po-123", section='pandas', level='core', topic='dates & times', code="""
pd.date_range("2026-01-31", periods=3, freq="ME")
""", note="'ME' means month end: each step lands on the last day of the month (28 February in 2026)."),
    dict(id="po-124", section='pandas', level='advanced', topic='dates & times', code="""
t = pd.Timestamp("2026-03-08 01:30", tz="America/New_York")
t + pd.Timedelta(hours=1)
""", note='Clocks in New York jump from 2:00 to 3:00 on 8 March 2026: one elapsed hour after 01:30 EST is 03:30 EDT (UTC−4).'),
    dict(id="po-125", section='pandas', level='core', topic='missing data', code="""
s = pd.Series([1.0, np.nan, np.nan, 4.0])
s.ffill().tolist(), s.fillna(0).tolist(), s.interpolate().tolist()
""", note='Three ways to fill gaps: carry the last value forward, use a constant, or interpolate linearly between neighbours.'),
    # ------------------------------------------------------------ stats (new)
    dict(id="po-126", section='stats', level='basics', topic='simulation', code="""
rng = np.random.default_rng(0)
z = rng.standard_normal(1_000_000)
print(round(z.mean(), 3), round(z.std(), 3), round((z > 1.96).mean(), 4))
""", note='A million draws pin the mean near 0, the sd near 1 and P(Z > 1.96) near 0.025: simulation error shrinks like 1/√n.'),
    # ------------------------------------------------------------ quant (new)
    dict(id="po-127", section='quant', level='basics', topic='returns', code="""
r = pd.Series([0.10, -0.10])
print(round((1 + r).prod() - 1, 6), r.sum())
""", note="+10% then −10% loses 1%: simple returns compound, they don't add. Summing them is only an approximation for small returns."),
    dict(id="po-128", section='quant', level='core', topic='returns', code="""
lr = np.log(1 + pd.Series([0.10, -0.10]))
print(round(lr.sum(), 6), round(np.expm1(lr.sum()), 6))
""", note='Log returns do add over time; `expm1` converts the total back to a simple return (−1%).'),
]
