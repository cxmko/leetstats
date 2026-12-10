# Build log

A running record of what has been built and validated, so work can resume
after an interruption. Newest entries at the bottom.

## 2026-10-26: runtime and vertical slice

- Runtime: Pyodide **314.0.7** (latest stable, 2026-09-14): Python 3.14.2,
  NumPy 2.4.6, pandas 3.0.2, scikit-learn 1.8.0, matplotlib 3.10.8,
  SciPy 1.18.0, statsmodels 0.14.6, LightGBM 4.6.0. Seaborn is not bundled:
  0.13.2 (latest on PyPI) is installed with micropip and works with pandas
  3.0.2 (histplot/boxplot/violinplot/scatterplot/heatmap/catplot/relplot/
  pairplot all smoke-tested inside Pyodide).
- file:// findings (Edge 156 / Chrome 155):
  - `importScripts()` fails inside a `blob:null` worker, and module workers
    from blob URLs never start.
  - Pyodide 314 refuses "classic" workers (it probes `importScripts`).
  - Fix: classic Blob worker, shadow `self.importScripts` with a throwing
    function, then `import()` `pyodide.mjs` dynamically. NumPy + pandas
    are ready about 3 s after boot on a warm cache.
- Pyodide-only finding: its matplotlib build emits a
  `MatplotlibDeprecationWarning` ("x parameter as float") while drawing text.
  The harness now renders plots outside the user-warning capture and ignores
  that message.
- Validation engines: CPython 3.14.2 venv pinned to the versions above
  (`requirements-validate.txt`), and Pyodide under Node 24
  (`tools/run_pyodide.mjs`). The final runs use the Pyodide engine.
- Vertical slice (np-010, pd-036, pl-001, sk-002, st-001, qt-002, ch-002,
  ch-003, bug-003): validated in both engines; browser check in Edge from
  file:// passed 33/34 (the failing check was a test-script bug). Problems
  from 4 sections solved, plot graded, Stop and the 10 s limit work,
  tracebacks show editor line numbers, review mode starts blank, progress
  survives a reload, playground namespace persists, flashcards work.

## 2026-10-26: sections

- numpy: 34 written, all validated (CPython + Pyodide). Fixes along the way:
  a missing flat-days test, a wrong solution that couldn't be distinguished
  by timing (replaced), and a spoiler-check false positive (module paths).
- pandas: 66 written, all validated. Findings: pandas 3 `str` dtype makes
  `.str.contains` return False on missing values without `na=False`
  (explanation updated; tests use object dtype); `select_dtypes(include=object)`
  warns on `str` columns (references use `dtype_exclude='number'`).
- plotting: 23 written, all validated. Harness changes: FacetGrid detection,
  canvas drawn only when tick labels are checked, expected plot structures
  precomputed at build time so Submit doesn't re-run the reference; ignore the
  seaborn 0.13.2 + matplotlib 3.10 `vert` PendingDeprecationWarning and
  Pyodide's `JsProxy.as_object_map` warning (raised by sklearn's KMeans).
- sklearn: 36 written, all validated in Pyodide (Submit <= 1.5 s); several
  CV-heavy problems use 3 folds to stay within the time budget.
- stats: 8, quant: 12, all validated in Pyodide. (CPython on this machine
  can't import statsmodels from the deep scratchpad venv: Windows MAX_PATH.)

- chains: 18 (4 chains), bugs: 12, all validated in Pyodide. Difficulties
  re-graded to 82 Easy / 102 Medium / 27 Hard (39/48/13%).
- Added pd-067 (describe) and pd-068 (as-of forward-fill alignment); hidden
  tests on sklearn's iris, digits and diabetes datasets.
- Flashcards: 62 predict-the-output snippets (outputs captured in Pyodide),
  50 extra recall cards. Playground: 8 prompts, all walkthroughs execute.
- Docs: 279 URLs checked (`build.py --check-links`); pandas 3 moved the
  groupby pages to `pandas.api.typing.*`, fixed.
- App fixes found by browser testing: review list excluded peeked/flagged
  problems that were never run; Python jobs now queue instead of failing
  while busy; dark-mode syntax colours; scroll to the solution on accept.

## 2026-10-26: final verification

- Full `build.py --all` inside Pyodide: 211/211 problems, 62/62 snippets,
  8/8 walkthroughs; slowest Submit 1.3 s.
- Browser (file://): `tools/browser_check.py` 34/34 in Edge and Chrome;
  `tools/browser_extras.py` 26/26 in Edge and Chrome.

| Section | Status |
|---|---|
| numpy | done (34) |
| pandas | done (68) |
| plotting | done (23) |
| sklearn | done (36) |
| stats | done (8) |
| quant | done (12) |
| chains | done (18) |
| bugs | done (12) |
| cards / playground | done (62 + 50 cards, 8 prompts) |

## 2026-10-26: renamed to LeetStats

- App renamed from "DS Drill" to **LeetStats**; logo from `logo/logo.png`.
  `logo/icon-light.png`, `icon-dark.png` (grey lightened for dark mode),
  `favicon.png` and `logo-512.png` (README) are generated from it and the
  icons are embedded in `index.html` as data URIs.
- The localStorage key stays `dsdrill.v1` so existing progress carries over;
  exports are now `leetstats-progress-YYYY-MM-DD.json` (old exports still import).
- Today now draws new problems from every selected section (1 per section by
  default, interleaved); section chips toggle sections.
- Full revalidation in Pyodide: 211/211 problems, 62/62 snippets, 8/8
  walkthroughs. Browser: 34/34 core and 26/26 extras in Edge; also checked
  over an http origin and with iPhone emulation.

## 2026-12-02: interview-prep problems and flashcard revamp

- 13 new problems, all validated in Pyodide 314.0.7 (reference passes twice,
  starters fail, every wrong solution caught):
  - Statistics, new tag `simulation`: st-009 mean vs median under a point
    mass, st-010 bias/variance/MSE of ddof=1 vs ddof=0, st-011 coverage of a
    nominal 95% interval on exponential data, st-012 uniform draws until the
    sum passes t. Property-based checks with Monte Carlo tolerances (exact
    values where known); alternative correct simulations (other draw orders,
    loops) passed on 12 seed offsets each with no false failures.
  - Quant research, new tag `data quality`: qt-013 OHLC sanity, qt-014 stale
    runs (gaps-and-islands per ticker), qt-015 one-day bad prints, qt-016
    split back-adjustment, qt-017 two-vendor reconciliation, qt-018 New York
    wall time to UTC across DST plus late ticks.
  - New section **Plain Python** (`py`): py-001 top-k with tie-break, py-002
    raw feed parsing with VWAP, py-003 running median with two heaps (timed
    test on 8,000 values).
- Time-zone support: `tzdata` added to problem needs / worker / validator
  (Pyodide has no zone database by default).
- Flashcards: every card now has a level (basics/core/advanced) and a topic;
  302 new cards (236 recall, 66 predict-the-output) on basic Python, NumPy,
  pandas, quant and stats syntax. The Flashcards page filters by type, level
  and section (with counts), shows new cards basics-first, keeps the
  new-per-day setting visible, and has a Browse mode (answers on click, no
  scheduling). Old single-`deck` settings migrate automatically.
  Every new recall answer was executed against fixtures; predict outputs
  come from the build as usual.
- Totals: 224 problems, 638 flashcards (224 from problems + 286 recall +
  128 predict).

## 2026-12-02: sync, phone layout, full revalidation

- Progress sync between devices through a private GitHub gist (menu > Sync,
  token with the `gist` scope pasted once per device). Each sync pulls, merges
  (newest activity wins per problem and card, counters take the max, local
  drafts kept) and pushes; it runs on load, ~15 s after a change, on tab
  switches and every 2 min while there are unsynced changes. Tested with two
  emulated devices (desktop + iPhone 13) against a mocked GitHub API: progress
  flowed both ways, merging twice is a no-op, the token never reaches the gist
  or exports. The app also requests persistent storage.
- Phone layout (<= 600 px): tabs on their own scrollable row (active tab
  scrolled into view), full-width deck filters, compact cards and browse list;
  no horizontal overflow at 390 px.
- Full revalidation in Pyodide 314.0.7: 224/224 problems pass; statements
  re-read against reference solutions, no inconsistencies found.

## 2026-12-03: interview deck

- New `content/interview.py` + Flashcards "interview" mode for the HRT phone
  screen (Mon 7 Dec, 16:00 Paris): 65 cards unlocked over 5 study days
  (16/14/19/12/4) that follow the study plan (simulation first, then core
  pandas, then dates/returns/plain Python, then traps and delivery, then the
  interview itself). Every unlocked card comes back each day; "Again" requeues
  it at the end of the session. State is stored in `S().cards` (`iv-` ids), so
  it syncs. Today shows an interview card with the cards left; the Flashcards
  badge counts them. Keys: Space, 1 = Again, 2 = Got it.
- Every card's code ran without errors or warnings on pandas 3.0.2 /
  NumPy 2.4.6 fixtures. Browser check (Chrome, desktop and 390 px phone, clock
  set to Thu/Sat/Sun/after): unlocking, requeue, done-for-today, reload
  persistence, browse, deck toggle, Today card; no page errors.
- Page rebuilt from validation results identical to the Pyodide ones (the
  CPython engine in this environment was used only to recheck the problems:
  224/224 pass, np-011's timed wrong solution is only slow enough in Pyodide).

## 2026-12-04: syntax deck in frequency order

- Flashcards type "Syntax": only the standalone recall cards (no cards made
  from problem solutions). `ESSENTIALS_ORDER` ranks the 80 NumPy + pandas
  basics by how often they're used (read_csv, head, shape, column selection,
  filters, new columns, groupby... down to read_excel); new cards and Browse
  follow that rank within a level. Browser-checked on a 390 px phone.

## 2026-12-04: syntax cards gap pass

- 222 new syntax cards (rx-287 to rx-508), filling gaps from essentials to
  advanced in every section: NumPy 42 (full/like, fancy indexing, argmin,
  any/all, distributions, multivariate normal, views vs copies, histogram/
  digitize/searchsorted, lstsq, norms, meshgrid, bincount, sliding windows,
  eigh, Cholesky), pandas 73 (sort by two keys, normalized counts, ~isin,
  shift/diff, named aggregation, pivot/pivot_table/melt/stack, crosstab,
  merge with left_on/right_on, anti-join, validate, cut/qcut, rank,
  cumcount, top-n per group, filter, str methods, to_numeric, dates, ewm,
  time windows, asfreq/reindex, get_dummies, explode, merge_asof, MultiIndex
  xs/IndexSlice, OHLC, grouped resample, winsorizing, nullable/ordered
  dtypes, pipe), plain Python 31, plotting 21, scikit-learn 22, statistics
  16, quant 17. Totals: 508 syntax cards (210 basics, 229 core,
  69 advanced).
- `ESSENTIALS_ORDER` now ranks every syntax card: NumPy + pandas by
  frequency of use (all levels), then Python, stats, quant, plotting,
  sklearn by topic.
- New `tools/check_cards.py`: runs every answer against fixtures with
  warnings as errors (pinned env): 507/508 clean, 1 skipped (read_excel).
  Fixed one card it caught (`df.round(2)` warns on date columns in pandas 3).

## 2026-12-04: section mix for flashcards, resizable problem view

- Flashcards: pick any set of sections, each with its own level (All, Basics,
  Core, Advanced), with live counts; "In order" (most-used first) or "Mixed"
  (each new card from a randomly picked section, equal chances, each section
  still essentials-first). Old single-section settings migrate.
- Problem view: drag the gutters between list / statement / editor and the
  Output bar between editor and output (double-click resets); minimize the
  list, the statement or the output, or maximize the output. Saved per device.
  Browser-checked at 1440 px and 390 px (CodeMirror refreshes on resize, no
  horizontal overflow).

## 2026-12-08: round-2 interview deck (Linux pipeline debugging)

- `content/interview.py` now holds the HRT round-2 deck: 68 cards (iv-066 to
  iv-133) over Tue 8 to Fri 11 Dec: ssh and moving around, inspecting CSVs and
  logs with cut/sort/uniq/awk/grep/sed, then scripts, redirects, cron,
  symlinks, git history and Python debugging, then the method and day-of
  checklist. The round-1 cards (iv-001 to iv-065) are retired; their review
  history stays in the store, unused.
- Every shell answer was run against fixtures in bash 5.2 + mawk 1.3.4 (the
  WSL Ubuntu defaults), the pandas ones in pandas 3.0.2. Code lines are at
  most 40 characters, which is what fits a 390 px phone without sideways
  scrolling (12.5 px monospace).
- Interview decks can set `lang` (`python` or `shell`, deck-wide or per card):
  shell answers use CodeMirror's shell mode, with colours for flags and `$(...)`
  in both themes. Markdown code fences now honour their language too.
- `when` may be a date only (`2026-12-11`) while the interview time isn't
  booked: the header shows the date without a time.

## 2026-12-10: interview deck days start at 4 a.m.

- Sessions after midnight were counted for the next day (new cards unlocked
  early, the evening's reviews looked done). A study day now runs 4 a.m. to
  4 a.m. (`IV_DAY_START_H`); state is review timestamps, so past reviews
  were re-sorted automatically, no migration.
- "Done for today" has a "Go through them again" button (session only).

