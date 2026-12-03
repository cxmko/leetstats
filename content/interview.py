"""Interview deck: flashcards for one dated interview, unlocked day by day.

The Flashcards page has an "Interview" mode. Each day it shows every card
whose `day` has been reached (cumulative: earlier cards come back every
day). "Again" brings a card back later in the same session; "Got it" marks it
done for that calendar day. Review state lives in the normal card store
(`S().cards[id]`), so it syncs like the other cards.

Fields
  INTERVIEW["days"]: one entry per study day, in order; day 1 = days[0].
  card: id ("iv-NNN", permanent), day (1-based index into days), topic,
        front (the question), code (optional, shown as code) and/or
        text (optional markdown). At least one of code/text.
Keep code lines short (<= ~50 chars) so the cards read well on a phone.
"""

INTERVIEW = dict(
    key="hrt-2026-12",
    title="HRT phone screen",
    when="2026-12-07T16:00:00+01:00",     # Mon 7 Dec, 10:00 New York = 16:00 Paris
    days=[
        dict(date="2026-12-03", label="Thu 3", focus="Simulation, part 1"),
        dict(date="2026-12-04", label="Fri 4", focus="pandas core"),
        dict(date="2026-12-05", label="Sat 5", focus="Simulation 2, dates, returns, Python"),
        dict(date="2026-12-06", label="Sun 6", focus="Traps and how you present"),
        dict(date="2026-12-07", label="Mon 7", focus="Interview day"),
    ],
)

CARDS = [
    # ---------------------------------------------------------------- day 1
    dict(id="iv-001", day=1, topic="simulation",
         front="Create a random generator with seed 0 (the current NumPy way).",
         code="rng = np.random.default_rng(0)",
         text="Not `np.random.seed`: the generator object is the current API and keeps runs reproducible."),
    dict(id="iv-002", day=1, topic="simulation",
         front="Simulate n_sims samples of n standard normal readings, one sample per row.",
         code="x = rng.standard_normal((n_sims, n))",
         text="Shape (n_sims, n): rows are simulations, columns are readings."),
    dict(id="iv-003", day=1, topic="simulation",
         front="A (n_sims, n) array that is True with probability p, independently in every cell.",
         code="mask = rng.random((n_sims, n)) < p"),
    dict(id="iv-004", day=1, topic="simulation",
         front="Readings equal to mu exactly where mask is True, mu + standard normal noise elsewhere.",
         code="noise = rng.standard_normal((n_sims, n))\nx = np.where(mask, mu, mu + noise)"),
    dict(id="iv-005", day=1, topic="simulation",
         front="One sample mean and one sample median per simulation (per row of x).",
         code="means = x.mean(axis=1)\nmeds = np.median(x, axis=1)"),
    dict(id="iv-006", day=1, topic="numpy",
         front="x has shape (1000, 80). What does axis=1 mean, and what is the shape of x.mean(axis=1)?",
         code="x.mean(axis=1).shape   # (1000,)\nx.mean(axis=0).shape   # (80,)",
         text="axis=1 collapses the columns: one value per row. axis=0 collapses the rows: one value per column."),
    dict(id="iv-007", day=1, topic="simulation",
         front="From simulated estimates est, estimate P(|est − mu| > eps).",
         code="(np.abs(est - mu) > eps).mean()",
         text="The mean of a boolean array is the share of True values, so it is a probability."),
    dict(id="iv-008", day=1, topic="simulation",
         front="Mean absolute error of the simulated estimates est.",
         code="np.abs(est - mu).mean()"),
    dict(id="iv-009", day=1, topic="simulation",
         front="B bootstrap means of a 1-D array x, in one vectorised line.",
         code="rng.choice(x, size=(B, len(x)), replace=True).mean(axis=1)",
         text="Each row is one resample, the same size as x, drawn with replacement."),
    dict(id="iv-010", day=1, topic="numpy",
         front="Signal: 1 where z > t, −1 where z < −t, 0 otherwise.",
         code="np.select([z > t, z < -t], [1, -1], default=0)",
         text="Two outcomes: `np.where(cond, a, b)`. More than two: `np.select`."),
    dict(id="iv-011", day=1, topic="numpy",
         front="Indices of the k largest scores, largest first.",
         code='np.argsort(-scores, kind="stable")[:k]',
         text="`argsort` sorts ascending, so negate. `kind='stable'` keeps ties in their original order."),
    dict(id="iv-012", day=1, topic="stats",
         front="Readings are mu exactly with probability p, otherwise mu + N(0, 1). Mean or median: which wins, and why?",
         text="The **median**. With a point mass at mu it usually lands exactly on mu (about 90% of the time at n = 80, p = 0.2), "
              "so its error is far smaller. Both are unbiased (the distribution is symmetric), so that doesn't decide. "
              "With p = 0 (pure normal) the mean wins: the median's variance is about π/2 times larger."),
    dict(id="iv-013", day=1, topic="stats",
         front="Monte Carlo standard error of a probability p_hat estimated from N simulations. And of a mean?",
         code="np.sqrt(p_hat * (1 - p_hat) / N)\nest.std(ddof=1) / np.sqrt(N)",
         text="Give it with the answer, e.g. \"0.32 ± 0.005\". It shows you know the result is itself noisy."),
    dict(id="iv-014", day=1, topic="interview",
         front="Before running a big simulation, what do you do?",
         text="Fix the seed, run a small number of simulations first, print `x.shape` and a few values, "
              "then scale up and report the Monte Carlo error."),
    dict(id="iv-015", day=1, topic="interview",
         front="The question appears. What do you say in the first 2 minutes?",
         text="1. Restate the task and the exact output (type, shape).\n"
              "2. Ask about edge cases: missing values, ties, empty input, sizes.\n"
              "3. Say your plan in words. Then type."),
    dict(id="iv-016", day=1, topic="interview",
         front="You can't remember the syntax. What now?",
         text="Say what you want in words, write the simplest version that works (a loop is fine), run it, "
              "then vectorise if there's time. A working loop shows you understand; a broken one-liner shows nothing."),

    # ---------------------------------------------------------------- day 2
    dict(id="iv-017", day=2, topic="pandas",
         front="Orders from region 'North' with revenue > 500, keeping only order_id and revenue.",
         code='mask = ((orders["region"] == "North")\n'
              '        & (orders["revenue"] > 500))\n'
              'orders.loc[mask, ["order_id", "revenue"]]',
         text="Use `&` and `|`, never `and`/`or`, and put each condition in parentheses: `&` binds tighter than `==`."),
    dict(id="iv-018", day=2, topic="pandas",
         front="Keep the orders whose category is in a list cats.",
         code='orders[orders["category"].isin(cats)]'),
    dict(id="iv-019", day=2, topic="pandas",
         front="Per region: number of orders, total revenue and mean quantity, as named columns.",
         code='orders.groupby("region").agg(\n'
              '    n_orders=("order_id", "count"),\n'
              '    revenue=("revenue", "sum"),\n'
              '    avg_qty=("quantity", "mean"),\n'
              ')'),
    dict(id="iv-020", day=2, topic="pandas",
         front="After a groupby: agg vs transform. What comes out of each?",
         text="`agg`: one row per group (a summary table).\n\n"
              "`transform`: same length as the original table; each row gets its group's value, so you can compare a row with its group."),
    dict(id="iv-021", day=2, topic="pandas",
         front="Each order's share of its region's total revenue.",
         code='tot = orders.groupby("region")["revenue"].transform("sum")\n'
              'orders["revenue"] / tot'),
    dict(id="iv-022", day=2, topic="pandas",
         front="Revenue per (customer_id, region), keeping the keys as normal columns.",
         code='orders.groupby(["customer_id", "region"],\n'
              '               as_index=False)["revenue"].sum()',
         text="Or a normal groupby followed by `.reset_index()`."),
    dict(id="iv-023", day=2, topic="pandas",
         front="Add each customer's segment to orders. The key is cust_id in orders and customer_id in customers.",
         code='orders.merge(customers[["customer_id", "segment"]],\n'
              '             left_on="cust_id",\n'
              '             right_on="customer_id", how="left")'),
    dict(id="iv-024", day=2, topic="pandas",
         front="Make a left join fail loudly if the right table has duplicate keys.",
         code='left.merge(right, on="key", how="left",\n'
              '           validate="many_to_one")',
         text="Duplicate keys on the right multiply rows silently. Also compare `len` before and after a merge."),
    dict(id="iv-025", day=2, topic="pandas",
         front="Share of each category among orders, in percent, rounded to 1 decimal.",
         code='orders["category"].value_counts(normalize=True)\\\n'
              '    .mul(100).round(1)'),
    dict(id="iv-026", day=2, topic="pandas",
         front="Sort orders by region ascending, then revenue descending.",
         code='orders.sort_values(["region", "revenue"],\n'
              '                   ascending=[True, False])'),
    dict(id="iv-027", day=2, topic="pandas",
         front="In a groupby, count() vs size(): what's the difference?",
         code='g = orders.groupby("region")\ng["revenue"].count()   # non-missing values\ng.size()               # rows, NaN included'),
    dict(id="iv-028", day=2, topic="pandas",
         front="First look at an unknown DataFrame df: four calls.",
         code="df.shape\ndf.head()\ndf.dtypes\ndf.isna().sum()",
         text="Say what you see out loud. It catches numbers stored as text early, and interviewers like it."),
    dict(id="iv-029", day=2, topic="pandas",
         front="Number of distinct customers per region.",
         code='orders.groupby("region")["customer_id"].nunique()'),
    dict(id="iv-030", day=2, topic="pandas",
         front="A new column unit_price = revenue / quantity, without modifying orders in place.",
         code='orders.assign(\n    unit_price=orders["revenue"] / orders["quantity"])'),

    # ---------------------------------------------------------------- day 3
    dict(id="iv-031", day=3, topic="stats",
         front="Unbiased sample variance of each row of x. What are NumPy's and pandas' defaults?",
         code="x.var(axis=1, ddof=1)",
         text="NumPy's default is `ddof=0` (divide by n); pandas' default is `ddof=1` (divide by n − 1). Say which one you use."),
    dict(id="iv-032", day=3, topic="stats",
         front="Bias, variance and MSE of simulated estimates est of a true value theta.",
         code="bias = est.mean() - theta\nvar = est.var()\nmse = ((est - theta) ** 2).mean()",
         text="MSE = bias² + variance. For normal data the `ddof=0` variance is biased but has the lower MSE."),
    dict(id="iv-033", day=3, topic="stats",
         front="95% normal-approximation interval for the mean of each row of x (n columns).",
         code="m = x.mean(axis=1)\nse = x.std(axis=1, ddof=1) / np.sqrt(n)\nlo, hi = m - 1.96 * se, m + 1.96 * se"),
    dict(id="iv-034", day=3, topic="stats",
         front="Share of the simulated intervals [lo, hi] that contain the true mean mu.",
         code="((lo <= mu) & (mu <= hi)).mean()",
         text="With skewed data (e.g. exponential) and small n the interval covers less than 95%, and its misses are lopsided."),
    dict(id="iv-035", day=3, topic="numpy",
         front="Running total along each row of a matrix x.",
         code="x.cumsum(axis=1)"),
    dict(id="iv-036", day=3, topic="numpy",
         front="In each row of a boolean matrix b, the index of the first True.",
         code="b.argmax(axis=1)",
         text="`argmax` returns the first maximum. Trap: a row with no True also returns 0, so check `b.any(axis=1)`."),
    dict(id="iv-037", day=3, topic="simulation",
         front="Draw Uniform(0, 1) numbers until the sum passes 1. E[number of draws]? Check it by simulation.",
         code="cs = rng.random((n_sims, 20)).cumsum(axis=1)\n((cs > 1).argmax(axis=1) + 1).mean()",
         text="e ≈ 2.718. With 20 columns every run crosses 1. For a larger threshold t, use more columns."),
    dict(id="iv-038", day=3, topic="numpy",
         front="Divide each row of X by its row total.",
         code="X / X.sum(axis=1, keepdims=True)",
         text="`keepdims` keeps shape (n, 1), which stretches across the columns. Shape (n,) would line up with the columns instead: wrong, or an error."),
    dict(id="iv-039", day=3, topic="numpy",
         front="The broadcasting rule in one sentence.",
         text="Compare shapes from the right: each pair of sizes must be equal or one of them 1, and size-1 dimensions are stretched. "
              "(n, k) with (k,) works; (n, k) with (n,) doesn't, so use (n, 1)."),
    dict(id="iv-040", day=3, topic="pandas",
         front="Total revenue per region and month, from a datetime column order_date.",
         code='o = orders.assign(\n    month=orders["order_date"].dt.to_period("M"))\n'
              'o.groupby(["region", "month"])["revenue"].sum()',
         text="For a 'YYYY-MM' string instead: `.dt.strftime('%Y-%m')`."),
    dict(id="iv-041", day=3, topic="pandas",
         front="Monthly totals of a Series s indexed by date.",
         code='s.resample("ME").sum()',
         text="`'ME'` = month end since pandas 2.2. Older pandas: `'M'`. Check `pd.__version__` in CoderPad."),
    dict(id="iv-042", day=3, topic="pandas",
         front="Daily returns per ticker in a long table (date, ticker, close).",
         code='prices = prices.sort_values(["ticker", "date"])\n'
              'prices.groupby("ticker")["close"].pct_change()',
         text="Without the groupby, each ticker's first return is computed from the previous ticker's last price."),
    dict(id="iv-043", day=3, topic="quant",
         front="Simple and log returns of a price Series close.",
         code="close.pct_change()\nnp.log(close).diff()",
         text="Log returns add up over time; simple returns add up across the assets of a portfolio."),
    dict(id="iv-044", day=3, topic="pandas",
         front="Long table (date, ticker, close) to one column per ticker.",
         code='prices.pivot(index="date", columns="ticker",\n             values="close")',
         text="`pivot` fails on duplicate (date, ticker) pairs; `pivot_table(..., aggfunc='last')` aggregates them."),
    dict(id="iv-045", day=3, topic="quant",
         front="20-day rolling volatility, annualised, from daily returns ret.",
         code="ret.rolling(20).std() * np.sqrt(252)"),
    dict(id="iv-046", day=3, topic="stats",
         front="Conversion rate per device from daily rows (device, visits, conversions). What's the trap?",
         code='g = daily.groupby("device")[["conversions", "visits"]].sum()\n'
              'g["conversions"] / g["visits"]',
         text="Ratio of sums, not the mean of daily ratios: averaging ratios gives a quiet day as much weight as a busy one."),
    dict(id="iv-047", day=3, topic="python",
         front="Total quantity per ticker from a list of (ticker, qty) pairs, without pandas.",
         code="from collections import defaultdict\ntot = defaultdict(int)\nfor t, q in trades:\n    tot[t] += q"),
    dict(id="iv-048", day=3, topic="python",
         front="Sort a dict's items by value descending, ties by key ascending, and keep the top k.",
         code="sorted(tot.items(), key=lambda kv: (-kv[1], kv[0]))[:k]"),
    dict(id="iv-049", day=3, topic="python",
         front="The 3 most common items of a list xs, without pandas.",
         code="from collections import Counter\nCounter(xs).most_common(3)"),

    # ---------------------------------------------------------------- day 4
    dict(id="iv-050", day=4, topic="pandas",
         front="Set column b to 0 where a < 0 (pandas 3, copy-on-write).",
         code='df.loc[df["a"] < 0, "b"] = 0',
         text="`df[df['a'] < 0]['b'] = 0` (chained assignment) changes nothing in pandas 3."),
    dict(id="iv-051", day=4, topic="pandas",
         front="Keep the latest row per employee_id, by the updated timestamp.",
         code='raw.sort_values("updated")\\\n   .drop_duplicates("employee_id", keep="last")'),
    dict(id="iv-052", day=4, topic="pandas",
         front="Fill missing salaries with the median salary of the employee's department.",
         code='med = hr.groupby("department")["salary"].transform("median")\n'
              'hr["salary"].fillna(med)'),
    dict(id="iv-053", day=4, topic="pandas",
         front=".loc vs .iloc: when does the difference bite?",
         code='df.loc[df["a"] > 0, "b"]   # labels and masks\ndf.iloc[:5, 0]             # positions',
         text="After sorting or filtering, labels no longer match positions: `.iloc[0]` is the first row, `.loc[0]` is the row labelled 0."),
    dict(id="iv-054", day=4, topic="pandas",
         front="Three NaN traps: comparisons, means, groupby keys.",
         text="`x > 0` is False for NaN, so test with `.isna()`. pandas `.mean()` skips NaN, NumPy's doesn't (use `np.nanmean`). "
              "`groupby` drops NaN keys unless `dropna=False`."),
    dict(id="iv-055", day=4, topic="quant",
         front="A feature known yesterday and a label from tomorrow: which shifts?",
         code="feat = ret.shift(1)     # yesterday's value\nlabel = ret.shift(-1)   # tomorrow's: target only",
         text="A feature built with `shift(-1)` uses the future: lookahead."),
    dict(id="iv-056", day=4, topic="pandas",
         front="The top category by revenue in each region.",
         code='orders.groupby(["region", "category"])["revenue"]\\\n'
              '    .sum().unstack().idxmax(axis=1)'),
    dict(id="iv-057", day=4, topic="simulation",
         front="Bootstrap 95% confidence interval for the median of x.",
         code="res = rng.choice(x, size=(B, len(x)))\nmeds = np.median(res, axis=1)\nnp.percentile(meds, [2.5, 97.5])"),
    dict(id="iv-058", day=4, topic="quant",
         front="Maximum drawdown of a daily return Series r.",
         code="w = (1 + r).cumprod()\n(w / w.cummax() - 1).min()"),
    dict(id="iv-059", day=4, topic="interview",
         front="Your 30-second intro. Say it out loud.",
         text="Applied maths and statistics master's at IP Paris; now a research intern at SAMM (Paris 1) on whether diffusion "
              "models memorise their training data; an ICAIF paper on financial data. End with one sentence, in your own words, "
              "on why data science at HRT. Under 30 seconds."),
    dict(id="iv-060", day=4, topic="interview",
         front="Two questions for the interviewer at the end.",
         text="Pick ones you actually want answered, for example: what an intern's first weeks look like and on which data; "
              "how data scientists and researchers work together. Avoid anything the website already says."),
    dict(id="iv-061", day=4, topic="interview",
         front="Your code works with 5 minutes left. What do you do?",
         text="Run it on a tiny case you can check by hand, then an edge case (empty, NaN, ties). Say the cost "
              "(one pass over the data, the size of the simulation matrix) and what you'd improve."),

    # ---------------------------------------------------------------- day 5
    dict(id="iv-062", day=5, topic="interview",
         front="The pad opens. What do you say and run first?",
         code="import numpy as np, pandas as pd\nprint(pd.__version__)",
         text="Ask: \"Is it OK if I check the pandas docs for exact syntax?\" Then run the two lines."),
    dict(id="iv-063", day=5, topic="interview",
         front="Checklist at 15:30.",
         text="Zoom updated, whole-screen sharing tested. Everything else closed, Do Not Disturb on. Charger, water, "
              "paper and pen, quiet room. Join at 15:55: 10:00 New York = 16:00 Paris."),
    dict(id="iv-064", day=5, topic="interview",
         front="The interviewer says your result is wrong.",
         text="Don't defend it. Ask which input breaks it, or print an intermediate result to see where it goes wrong, "
              "and say what you're checking. Calm debugging scores points."),
    dict(id="iv-065", day=5, topic="interview",
         front="Right after the interview.",
         text="Within the hour, write down the questions, what you answered and what you'd change: gold for the next round. "
              "Then rest. The GRE restarts tomorrow."),
]
