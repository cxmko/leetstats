"""Interview deck: flashcards for one dated interview, unlocked day by day.

The Flashcards page has an "Interview" mode. Each day it shows every card
whose `day` has been reached (cumulative: earlier cards come back every
day). "Again" brings a card back later in the same session; "Got it" marks it
done for that calendar day. Review state lives in the normal card store
(`S().cards[id]`), so it syncs like the other cards.

Fields
  INTERVIEW: key, title, when (ISO datetime, or a plain YYYY-MM-DD date when the time
        isn't known), days (one entry per study day, in order; day 1 = days[0]),
        lang (default code language of the cards: "python" or "shell").
  card: id ("iv-NNN", permanent, never reused), day (1-based index into days), topic,
        front (the question), code (optional, shown as code) and/or text (optional
        markdown), lang (optional, overrides INTERVIEW["lang"]). At least one of code/text.
Keep code lines at 40 characters or fewer: that is what fits a 390 px phone without scrolling.

History: iv-001..iv-065 were the HRT phone-screen deck (Dec 3-7, 2026).
"""

INTERVIEW = dict(
    key="hrt-r2-2026-12",
    title="HRT round 2: Linux debugging",
    when="2026-12-11",     # Fri 11 Dec; the time is set when the slot is booked
    lang="shell",
    days=[
        dict(date="2026-12-08", label="Tue 8", focus="ssh and moving around"),
        dict(date="2026-12-09", label="Wed 9", focus="Inspecting data in the shell"),
        dict(date="2026-12-10", label="Thu 10", focus="Scripts, cron and debugging"),
        dict(date="2026-12-11", label="Fri 11", focus="Interview day"),
    ],
)

CARDS = [
    # ------------------------------------------------------------ day 1: ssh and moving around
    dict(id="iv-066", day=1, topic="ssh",
         front="Connect to 34.12.8.9 as user cameron.",
         code=r"ssh cameron@34.12.8.9",
         text="First time: answer `yes` to the fingerprint question. The password stays invisible while you "
              "type: normal."),
    dict(id="iv-067", day=1, topic="ssh",
         front="Same host, but on port 2222 and with the key file hrt_key.",
         code="ssh -p 2222 -i ~/.ssh/hrt_key \\\n    cameron@34.12.8.9",
         text="A `\\` at the end of a line continues the command on the next one. Key rejected as "
              "'unprotected' or 'bad permissions'? `chmod 600 ~/.ssh/hrt_key`."),
    dict(id="iv-068", day=1, topic="shell",
         front="Leave the server; stop a running command; clear what you typed on the line.",
         code=r"exit        # or Ctrl+D",
         text="**Ctrl+C** stops the running command. **Ctrl+U** clears the line. **q** quits `less`/`man`."),
    dict(id="iv-069", day=1, topic="navigation",
         front="Where am I, and what's here, hidden files included, newest first?",
         code="pwd\nls -la\nls -lt"),
    dict(id="iv-070", day=1, topic="navigation",
         front="Go to your home folder, back to the previous folder, and up one level.",
         code="cd ~\ncd -\ncd .."),
    dict(id="iv-071", day=1, topic="navigation",
         front="Absolute vs relative path. What do ~, . and .. mean?",
         text="Absolute starts at `/` (`/home/alice/eod/run.sh`); relative starts where you are "
              "(`bin/run.sh`). `~` = your home, `.` = here, `..` = the parent folder. Scripts run by cron "
              "should not rely on relative paths."),
    dict(id="iv-072", day=1, topic="reading files",
         front="Read a long log page by page, jump to 'ERROR', then quit.",
         code="less app.log",
         text="Inside less: `/ERROR` then `n` for the next match, `G` end, `g` start, `q` quit. "
              "`less -S` stops long lines from wrapping (good for CSVs)."),
    dict(id="iv-073", day=1, topic="reading files",
         front="First 20 lines; last 50 lines; follow a log as it grows.",
         code="head -n 20 f.csv\ntail -n 50 app.log\ntail -f app.log    # Ctrl+C to stop"),
    dict(id="iv-074", day=1, topic="finding files",
         front="Find every .py file below the current folder.",
         code=r'find . -name "*.py"',
         text="Searching from `/`? Add `2>/dev/null` to hide the 'Permission denied' noise."),
    dict(id="iv-075", day=1, topic="finding files",
         front="Files changed in the last hour; files bigger than 1 MB; the size of each folder here.",
         code="find . -mmin -60\nfind . -size +1M\ndu -sh *"),
    dict(id="iv-076", day=1, topic="searching",
         front="Every line containing 'price' in all files below here, with file names and line numbers.",
         code=r'grep -rn "price" .'),
    dict(id="iv-077", day=1, topic="searching",
         front="grep flags: ignore case, invert, count, file names only, whole word, 3 lines of context.",
         code="grep -i    # ignore case\ngrep -v    # lines NOT matching\ngrep -c    # count matching lines\n"
              "grep -l    # file names only\ngrep -w    # whole word\ngrep -C3   # 3 lines around each match"),
    dict(id="iv-078", day=1, topic="help",
         front="Find sort's flag for numeric order without leaving the terminal.",
         code="man sort        # then /numeric, n, q\nsort --help | grep -i numeric",
         text="The internet is allowed in the interview too: explainshell.com explains a whole command line."),
    dict(id="iv-079", day=1, topic="shell",
         front="Reuse an earlier command; search your history; complete a long file name.",
         text="**Up arrow** for the previous commands; **Ctrl+R** then type part of it; **Tab** completes "
              "names (Tab twice lists the options); `history | tail -20`."),
    dict(id="iv-080", day=1, topic="permissions",
         front="Read -rwxr-x--- , then make run.sh executable.",
         code="ls -l run.sh\nchmod +x run.sh",
         text="Owner `rwx`, group `r-x`, others nothing. 'Permission denied' when running a script = "
              "no execute bit (or run it as `bash run.sh`)."),
    dict(id="iv-081", day=1, topic="terminal",
         front="Copy and paste in Windows Terminal; make the text bigger for screen sharing.",
         text="**Ctrl+Shift+C** / **Ctrl+Shift+V** (or right-click to paste). **Ctrl+=** bigger, "
              "**Ctrl+-** smaller. In PuTTY: selecting copies, right-click pastes."),

    # ------------------------------------------------------------ day 2: inspecting data in the shell
    dict(id="iv-082", day=2, topic="counting",
         front="Count the lines of a CSV, and its data rows (no header).",
         code="wc -l f.csv\ntail -n +2 f.csv | wc -l",
         text="`wc -l` counts newline characters: a last line without one isn't counted."),
    dict(id="iv-083", day=2, topic="csv",
         front="Show the CSV header as a numbered list of columns.",
         code=r"head -1 f.csv | tr ',' '\n' | cat -n"),
    dict(id="iv-084", day=2, topic="csv",
         front="Only column 3 of a CSV.",
         code="cut -d, -f3 f.csv",
         text="Fields count from 1."),
    dict(id="iv-085", day=2, topic="counting",
         front="How often does each value of column 3 occur, most frequent first?",
         code="cut -d, -f3 f.csv |\n  sort | uniq -c | sort -rn",
         text="A `|` at the end of a line lets the pipe continue on the next one."),
    dict(id="iv-086", day=2, topic="counting",
         front="Why does uniq need sort before it?",
         text="`uniq` only merges **adjacent** identical lines. Unsorted input gives repeated counts. "
              "`sort -u` = sorted unique lines in one step."),
    dict(id="iv-087", day=2, topic="sorting",
         front="Sort a CSV by column 5 as numbers, largest first.",
         code="sort -t, -k5,5 -nr f.csv",
         text="Without `-n` it's text order ('97' after '168'). `-k5,5` = the key starts AND ends at "
              "field 5; `-k5` would run to the end of the line. The header gets sorted in too: "
              "`tail -n +2` first."),
    dict(id="iv-088", day=2, topic="awk",
         front="Rows whose column 3 is MSFT.",
         code=r"""awk -F, '$3 == "MSFT"' f.csv"""),
    dict(id="iv-089", day=2, topic="awk",
         front="Sum column 6, skipping the header.",
         code="awk -F, 'NR > 1 {s += $6}\n         END {print s}' f.csv",
         text="Decimals: `printf \"%.2f\\n\", s` in the END block. Plain `print` keeps 6 significant "
              "digits, so 1234567.89 prints as 1.23457e+06."),
    dict(id="iv-090", day=2, topic="awk",
         front="Sum column 6 for each value of column 3.",
         code="awk -F, 'NR > 1 {v[$3] += $6}\n  END {for (k in v) print k, v[k]}' \\\n  f.csv | sort"),
    dict(id="iv-091", day=2, topic="awk",
         front="Use the shell variable $T inside an awk filter.",
         code=r"""awk -F, -v t="$T" '$3 == t' f.csv""",
         text="awk can't see shell variables: pass them with `-v name=value`."),
    dict(id="iv-092", day=2, topic="csv",
         front="Merge several CSVs into one, without any of their header lines.",
         code="awk 'FNR > 1' data/*.csv > all.csv",
         text="`FNR` restarts at 1 in each file; `NR` counts across all files. "
              "`cat data/*.csv` would keep every header. Keep just one: "
              "`awk 'NR == 1 || FNR > 1' data/*.csv`."),
    dict(id="iv-093", day=2, topic="awk",
         front="Rows whose 5th field is empty; how many fields each line has.",
         code="""awk -F, '$5 == ""' f.csv\nawk -F, '{print NF}' f.csv |\n  sort | uniq -c"""),
    dict(id="iv-094", day=2, topic="counting",
         front="Values of column 1 that appear more than once.",
         code="cut -d, -f1 f.csv | sort | uniq -d"),
    dict(id="iv-095", day=2, topic="searching",
         front="grep AA also matches AAPL and AAL. Match the ticker exactly.",
         code="""grep -w AA f.csv\nawk -F, '$3 == "AA"' f.csv""",
         text="Comparing the exact field (awk) is the robust version."),
    dict(id="iv-130", day=2, topic="cleaning keys",
         front="Some tickers have a trailing space ('MSFT ') or the wrong case ('msft'). Spot them, then normalise.",
         code="cut -d, -f3 f.csv | sort | uniq -c |\n  cat -A\n"
              "awk -F, -v OFS=, 'NR > 1 {\n"
              "  gsub(/ +$/, \"\", $3); $3 = toupper($3)\n"
              "} 1' f.csv",
         text="`cat -A` marks each line end with `$`, so `MSFT $` shows the space. `-v OFS=,` keeps the "
              "commas when awk rebuilds the line; the final `1` prints every line. pandas: "
              "`s.str.strip().str.upper()`."),
    dict(id="iv-096", day=2, topic="line endings",
         front="Spot Windows (CRLF) line endings, then remove them.",
         code=r"""cat -A f.csv | head -3  # ^M$ = CRLF
grep -c $'\r' f.csv
tr -d '\r' < f.csv > clean.csv""",
         text="Symptoms: `$'\\r': command not found` in scripts, or the last field never matching. "
              "In place: `sed -i 's/\\r$//' f`."),
    dict(id="iv-129", day=2, topic="encoding",
         front="The first column name never matches, or Python raises UnicodeDecodeError. Check the encoding.",
         code="file f.csv             # BOM? ISO-8859?\n"
              "head -1 f.csv | cat -A # M-oM-;M-? = BOM\n"
              "iconv -f latin1 -t utf-8 f.csv > f8.csv",
         text="A BOM is 3 invisible bytes glued to the first header name. pandas: "
              "`encoding=\"utf-8-sig\"` drops it, `encoding=\"latin-1\"` reads old Windows exports."),
    dict(id="iv-097", day=2, topic="comparing",
         front="Compare two files; then the lines that are only in the first.",
         code="diff a.csv b.csv\ncomm -23 <(sort a.csv) <(sort b.csv)",
         text="`comm` needs sorted inputs: `-23` hides lines only in b and lines in both."),
    dict(id="iv-098", day=2, topic="sed",
         front="Print lines 10 to 20; replace a word everywhere in a file.",
         code="sed -n '10,20p' f\nsed -i.bak 's/old/new/g' f",
         text="`-i.bak` edits in place and keeps a backup `f.bak`."),
    dict(id="iv-099", day=2, topic="compressed",
         front="Look inside a .gz file without unpacking it.",
         code="zcat trades.csv.gz | head\nzgrep ERROR app.log.gz"),
    dict(id="iv-100", day=2, topic="csv",
         front="""Why does cut -d, break on this line: 7,"NYSE Arca, Inc.",101.5""",
         text="cut, awk and sort split on **every** comma, even inside quotes, so the columns shift. "
              "For quoted CSVs use Python (`csv` module, pandas)."),
    dict(id="iv-128", day=2, topic="awk",
         front="Add each trade's sector (sec.csv: ticker,sector) with awk.",
         code="awk -F, 'NR == FNR {s[$1] = $2; next}\n"
              "         {print $0 \",\" s[$3]}' \\\n"
              "  sec.csv trades.csv",
         text="`NR == FNR` is only true while awk reads the FIRST file: store the lookup, `next` skips "
              "to the next line. A key that's missing (or differs by a space or case) gives an empty "
              "field, silently."),

    # ------------------------------------------------------------ day 3: scripts, cron, debugging
    dict(id="iv-101", day=3, topic="redirects",
         front="The difference between |, > and >>.",
         code="cmd | grep x     # feed the next command\ncmd > out.txt    # write (overwrite)\ncmd >> out.txt   # append",
         text="A `>>` in a daily job means every rerun adds another copy."),
    dict(id="iv-102", day=3, topic="redirects",
         front="Errors to their own file; everything to one log; hide errors.",
         code="cmd > out.txt 2> err.txt\ncmd > all.log 2>&1\ncmd 2>/dev/null",
         text="stdout = 1, stderr = 2. `2>&1` must come after the `>`."),
    dict(id="iv-103", day=3, topic="scripts",
         front="Did the last command succeed?",
         code="echo $?    # 0 = success, else failure",
         text="After a pipe, `$?` is the LAST command's status only: `echo \"${PIPESTATUS[@]}\"` "
              "shows each one."),
    dict(id="iv-104", day=3, topic="scripts",
         front="Make a bash script stop at the first error.",
         code="set -euo pipefail",
         text="`-e` stop on a failing command; `-u` an unset variable is an error; `pipefail` a pipe "
              "fails if any part fails. Without it a script crashes halfway and still prints 'Done'."),
    dict(id="iv-105", day=3, topic="scripts",
         front="Watch every line of a script as it runs.",
         code="bash -x run.sh 20261203",
         text="Or `set -x` / `set +x` around one section inside the script."),
    dict(id="iv-106", day=3, topic="scripts",
         front="Set DATE, use it safely, and build a file name from it.",
         code='DATE=20261203    # no spaces around =\necho "$DATE"\nOUT="out/report_${DATE}.txt"',
         text="Always double-quote variables: an unquoted name containing a space becomes two words."),
    dict(id="iv-107", day=3, topic="scripts",
         front="First 4 characters of DATE; a default when $1 is empty; today's date as YYYYMMDD.",
         code='${DATE:0:4}\n${1:-20261203}\n$(date +%Y%m%d)'),
    dict(id="iv-131", day=3, topic="dates",
         front="The day before 20261207 and its weekday. Why can a Monday run break?",
         code='date -d "20261207 -1 day" +%Y%m%d\ndate -d 20261206 +%A    # Sunday',
         text="The first prints 20261206, a Sunday. 'Yesterday' on a Monday has no market data, so an "
              "empty or stale file. The previous business day is Friday (and holidays exist too)."),
    dict(id="iv-108", day=3, topic="scripts",
         front="Loop over the CSV files and print each one's number of data rows.",
         code='for f in data/*.csv; do\n    echo "$f $(tail -n +2 "$f" | wc -l)"\ndone',
         text="Never `for f in $(ls)`: names with spaces break apart."),
    dict(id="iv-109", day=3, topic="scripts",
         front="Running a script vs sourcing it: what's the difference?",
         text="`./run.sh` starts a new process (needs `chmod +x` and a `#!/bin/bash` first line); its "
              "variables vanish when it ends. `source env.sh` runs the file in **your** shell, so its "
              "exports stay."),
    dict(id="iv-110", day=3, topic="environment",
         front="See a variable, export one, list the matching ones, and find which python3 runs.",
         code='echo "$DATA_DIR"\nexport DATA_DIR=/srv/data\nenv | grep DATA\nwhich python3'),
    dict(id="iv-111", day=3, topic="cron",
         front="Read: 15 22 * * 1-5 /home/u/job.sh >> /home/u/job.log 2>&1",
         text="At **22:15, Monday to Friday**, run job.sh and append all its output to job.log. Fields: "
              "minute, hour, day of month, month, day of week. `crontab -l` lists a user's jobs."),
    dict(id="iv-112", day=3, topic="cron",
         front="A job works by hand but fails under cron. The usual reasons?",
         text="Cron has almost no environment (nothing from your .bashrc), `PATH=/usr/bin:/bin`, starts "
              "in `$HOME` so relative paths break, and output is lost unless redirected. Fix in the "
              "script: `cd \"$(dirname \"$0\")\"`, absolute paths, set the variables it needs."),
    dict(id="iv-113", day=3, topic="symlinks",
         front="Where does data/latest point? Repoint it to 2026-12-04.",
         code="ls -l data/\nreadlink -f data/latest\nln -sfn 2026-12-04 data/latest",
         text="Plain `ln -s` onto an existing link to a folder creates the new link **inside** that "
              "folder, with no error. `-f` replaces, `-n` doesn't follow the old link."),
    dict(id="iv-114", day=3, topic="symlinks",
         front="Hard link vs symbolic link?",
         text="Symlink: a small file holding a **path** (breaks if the target moves, can point to folders "
              "and across disks). Hard link: another **name for the same data** (same inode, files only, "
              "same filesystem); the data lives until the last name is deleted."),
    dict(id="iv-115", day=3, topic="git",
         front="'It worked yesterday.' What changed in the repo?",
         code="git log --oneline -5\ngit show HASH --stat\ngit log -p -- bin/run.sh\ngit diff",
         text="Read the history before the code: the bug is often in the most recent commit. "
              "`git blame f` shows who changed each line, and when."),
    dict(id="iv-116", day=3, topic="processes",
         front="Find and stop a stuck Python process; check free disk space.",
         code="ps aux | grep python\nkill 12345\ndf -h\ndu -sh *"),
    dict(id="iv-117", day=3, topic="editing",
         front="Edit a file on the server, safely.",
         code="cp run.sh run.sh.bak\nnano run.sh  # Ctrl+O save, Ctrl+X quit\nvim run.sh   # i, Esc, :wq or :q!\ndiff run.sh.bak run.sh",
         text="vim survival: `i` to type, **Esc**, `:wq` save and quit, `:q!` quit without saving, "
              "`/word` search, `u` undo."),
    dict(id="iv-118", day=3, topic="python",
         front="Debug a Python step of the pipeline on the server.",
         code="python3 -i step.py in.csv\npython3 -m pdb step.py in.csv",
         text="`-i` runs it, then leaves you at a Python prompt with its variables. Read a traceback "
              "from the **bottom**: the error, then where. Then trace the bad value "
              "upstream. `breakpoint()` pauses inside the code; pdb: `n`, `s`, `c`, `p x`, `q`."),
    dict(id="iv-132", day=3, topic="python", lang="python",
         front="The total is too small and there's no error. Why?",
         code='for row in rows:\n    try:\n        total += float(row["amount"])\n    except ValueError:\n        continue',
         text="Rows that don't parse ('n/a', '', '1,200.50') are skipped silently. Count or print what "
              "gets skipped, then fix the parsing: a pipeline should fail loudly, not drop data."),
    dict(id="iv-119", day=3, topic="pandas", lang="python",
         front="pandas: three checks that catch most data bugs.",
         code='len(df), df.isna().sum()\ndf.merge(ref, on="k",\n         validate="many_to_one")\ndf.groupby("k", dropna=False).size()',
         text="Row counts before and after every merge; NaN counts; and remember `groupby` drops NaN keys."),
    dict(id="iv-120", day=3, topic="time zones", lang="python",
         front="UTC timestamps to the New York trading date (pandas).",
         code='tz = "America/New_York"\nutc = ts.dt.tz_localize("UTC")\nny = utc.dt.tz_convert(tz)\nny.dt.date',
         text="Fills after 19:00 New York are already the next day in UTC (winter): `.dt.date` on UTC "
              "puts them on the wrong day."),
    dict(id="iv-121", day=3, topic="method",
         front="The debugging method, in 6 steps.",
         text="1. **Clarify**: symptom, since when, how it runs, what correct looks like.\n"
              "2. **Reproduce** it the way ops runs it.\n"
              "3. **Map** the steps and the files between them.\n"
              "4. **Bisect**: check data between steps (`wc -l`, `head`) to find the FIRST wrong one.\n"
              "5. **Hypothesis + tiny test**, then fix: backup, one change at a time.\n"
              "6. **Verify**: rerun end to end, compare with the expectation, run it twice."),

    # ------------------------------------------------------------ day 4: interview day
    dict(id="iv-122", day=4, topic="interview",
         front="The first five minutes: what do you ask before typing?",
         text="What's wrong, and since when? How is it run (by hand, cron) and where are the logs? Is "
              "there a reference to compare with? Can I edit files, is it a git repo, which tools are "
              "there (python3, pandas)? Then say your plan."),
    dict(id="iv-133", day=4, topic="interview",
         front="One hour. How do you spend it?",
         text="- **0-5 min**: hello, connect, listen to the task.\n"
              "- **5-10**: clarify, reproduce, read the entry script.\n"
              "- **10-45**: find and fix, one bug at a time. There may be several: after about 10 minutes "
              "stuck on one, say what you suspect, then ask for a nudge or move on.\n"
              "- **45-55**: rerun end to end, check the output, summarise each bug.\n"
              "- **55-60**: your questions for them."),
    dict(id="iv-123", day=4, topic="interview",
         front="Before you change a file on their server...",
         text="Say what you'll change and why, `cp f f.bak`, change **one** thing, rerun, check. "
              "Never hand-edit the data to make the output right: fix the code."),
    dict(id="iv-124", day=4, topic="interview",
         front="Name ten classic pipeline bugs, fast.",
         text="`>>` appending on reruns; headers kept when concatenating; text sort instead of `-n`; "
              "`grep` substring matches; unquoted variables / `$(ls)` with spaces; no `set -e`; stale "
              "file or symlink; CRLF line endings; cron environment; a missing value read as 0; "
              "logic applied across groups; time zones; cents vs dollars; merges multiplying rows."),
    dict(id="iv-125", day=4, topic="interview",
         front="You fixed something. How do you prove it?",
         text="Rerun the whole pipeline from scratch, compare with the reference, run it twice "
              "(same result?), try another day's input, and say what check or alert would catch it "
              "next time (row counts between steps, `set -euo pipefail`, `validate=`)."),
    dict(id="iv-126", day=4, topic="interview",
         front="Checklist, 30 minutes before.",
         text="Zoom tested, **entire screen** share, video on, one monitor. Windows Terminal with an Ubuntu "
              "tab, font enlarged (Ctrl+=). A browser tab for docs. Notifications off. Phone hotspot "
              "ready. Water."),
    dict(id="iv-127", day=4, topic="interview",
         front="You've been stuck for two minutes. Now what?",
         text="Say where you are, then go back to the data: count rows, look at five lines, compare two "
              "steps, re-read the spec out loud. Ask a clarifying question if the expected output is "
              "ambiguous. Silence is the only real mistake."),
]
