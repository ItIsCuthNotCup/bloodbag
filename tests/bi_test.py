"""Compares `bi` with slow and simple Python code on random tables, and gives it damaged files.

    python3 tests/bi_test.py [path of bi] [rounds]

It needs only Python. Exit code 0: every answer is the same.
"""
import collections, csv, datetime, io, json, math, os, random, re, statistics, subprocess, sys, tempfile

BI = sys.argv[1] if len(sys.argv) > 1 else "bi"
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 40
WORK = tempfile.mkdtemp(prefix="bi-test-")
WORDS = ["love it", "need this", "wow", "so good", "où acheter ça", "ÉTÉ", "I'll buy", "I’ll buy", "needy", "🔥", "wow🔥", "¿dónde?", "買いたい need", "link\nplease", 'say "hi"', "a,b", ""]
bad = 0


def run(*args, stdin=None):
    p = subprocess.run([BI, *args], capture_output=True, input=stdin, timeout=60, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout, p.stderr


def rows_of(text):
    return [r for r in csv.reader(io.StringIO(text, newline="")) if r]


def same(name, got, want, more=""):
    global bad
    if got != want:
        bad += 1
        print(f"DIFFERENT {name} {more}\n   bi     {str(got)[:400]}\n   python {str(want)[:400]}")


def close(name, got, want, more=""):
    ok = len(got) == len(want)
    for a, b in zip(got, want):
        for x, y in zip(a, b):
            if isinstance(y, float):
                ok &= x != "" and abs(float(x) - y) <= (0.051 if abs(y) >= 1000 else 0.0051 if abs(y) >= 100 else 6e-5)
            else:
                ok &= x == ("" if y is None else str(y))
        ok &= len(a) == len(b)
    if not ok:
        same(name, got, want, more)


def number(s):
    s = s.strip()
    m = re.fullmatch(r"([-+]?)\$?((?:\d{1,3}(?:,\d{3})+|\d+)?(?:\.\d*)?(?:[eE][-+]?\d+)?)%?", s)
    if not m or not re.search(r"\d", m[2]):
        return None
    return float(m[1] + m[2].replace(",", ""))


def table(r, n):
    names = ["id", "platform", "sentiment", "likes", "views", "published", "text"]
    out = []
    for i in range(n):
        likes = r.choice(["", str(r.randint(0, 900)), f"{r.randint(1000, 2000000):,}", str(r.randint(0, 9000)), "0"])
        views = r.choice(["", "0", str(r.randint(1, 10**7)), f"{r.uniform(0, 5000):.3f}"])
        day = datetime.date(2025, 1, 1) + datetime.timedelta(r.randint(0, 700))
        when = r.choice([day.isoformat(), day.isoformat() + " 10:20:30", f"{day.month}/{day.day}/{day.year}", ""])
        out.append([f"id{r.randint(0, n * 2)}", r.choice(["TikTok", "tiktok", "Instagram", "YouTube ", ""]), r.choice(["positive", "Positive", "negative", "neutral", ""]), likes, views, when, " ".join(r.choice(WORDS) for _ in range(r.randint(0, 4)))])
    return names, out


def save(name, names, rows, r=None):
    path = os.path.join(WORK, name)
    ends = r.choice(["\n", "\r\n"]) if r else "\n"
    quoting = r.choice([csv.QUOTE_MINIMAL, csv.QUOTE_ALL]) if r else csv.QUOTE_MINIMAL
    with open(path, "w", newline="", encoding=r.choice(["utf-8", "utf-8-sig"]) if r else "utf-8") as f:
        w = csv.writer(f, lineterminator=ends, quoting=quoting)
        w.writerow(names)
        w.writerows(rows)
        if r and r.random() < 0.3:
            f.write(ends)  # an empty line at the end
    return path


def day_of(s):
    s = s.strip()
    if re.match(r"\d{4}-\d\d-\d\d", s):
        return datetime.date.fromisoformat(s[:10])
    m = re.match(r"(\d+)/(\d+)/(\d+)", s)
    return datetime.date(int(m[3]), int(m[1]), int(m[2])) if m else None


def middle(v, p):
    v = sorted(v)
    at = (len(v) - 1) * p
    i = int(at)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (at - i)


def one_round(seed, big):
    r = random.Random(seed)
    names, t = table(r, 30000 if big else r.randint(0, 60))
    a = save("a.csv", names, t, r)
    col = {n: i for i, n in enumerate(names)}
    get = lambda x, n: x[col[n]]
    tag = f"(seed {seed})"

    # group, with every sort of number, and conditions
    use = [x for x in t if get(x, "platform").strip().lower() != "instagram" and (number(get(x, "likes")) or 0) >= 5]
    groups = collections.defaultdict(list)
    for x in use:
        d = day_of(get(x, "published"))
        v = number(get(x, "views"))
        band = "" if v is None else "under 100" if v < 100 else "100 to under 5000" if v < 5000 else "5000+"
        groups[(get(x, "platform").strip().lower(), d.isoformat()[:7] if d else "", band)].append(x)
    want = []
    for k, g in groups.items():
        likes = [n for x in g if (n := number(get(x, "likes"))) is not None]
        words = [get(x, "sentiment") for x in g if get(x, "sentiment")]
        down = [x for x in g if (number(get(x, "views")) or 0) > 0]
        want.append([*k, len(g), len(g) * 100 / len(use), sum(likes), statistics.fmean(likes), middle(likes, 0.5), middle(likes, 0.9), min(likes), max(likes), len(words), len(set(words)),
                     sum(w.strip().lower() == "positive" for w in words) * 100 / len(words) if words else None,
                     sum(number(get(x, "likes")) or 0 for x in down) * 100 / sum(number(get(x, "views")) for x in down) if down else None])
    code, out, err = run("group", a, "--by", "fold:platform,month:published,band:views:100/5000", "--where", "platform!=instagram", "--where", "likes>=5", "--show",
                         "n,share,sum:likes,mean:likes,median:likes,p90:likes,min:likes,max:likes,filled:sentiment,distinct:sentiment,rate:sentiment=positive,ratio:likes/views")
    got = rows_of(out)[1:]
    for w in want:
        w[4] = round(w[4], 2) if w[4] >= 1 else w[4]
        for i in (13, 14):
            if w[i] is not None:
                w[i] = float(w[i])
    want = [[*w[:3], str(w[3]), *(None if v is None else float(v) for v in w[4:11]), str(w[11]), str(w[12]), w[13], w[14]] for w in want]
    key = lambda x: tuple(x[:3])
    got, want = sorted(got, key=key), sorted(want, key=key)
    loose = [[*w[:4], None, *w[5:13], None, None] for w in want]
    close("group", [[*g[:4], "", *g[5:13], "", ""] for g in got], loose, tag)
    for g, w in zip(got, want):  # shares and rates have fewer digits
        for i in (4, 13, 14):
            if (w[i] is None) != (g[i] == "") or w[i] is not None and abs(float(g[i]) - w[i]) > max(0.0051, abs(w[i]) * 0.006):
                same("group, share or rate", g, w, tag)
                break

    # the same table, wide, sorted and with a total
    long = rows_of(run("group", a, "--by", "month:published,fold:sentiment", "--show", "sum:likes")[1])[1:]
    wide = rows_of(run("group", a, "--by", "month:published,fold:sentiment", "--show", "sum:likes", "--wide")[1])
    same("wide", sorted([x[0], "" if c == "(blank)" else c, v] for x in wide[1:] for c, v in zip(wide[0][1:], x[1:]) if v), sorted(x for x in long if x[2]), tag)
    both = rows_of(run("group", a, "--by", "month:published", "--show", "sum:likes,n", "--sort", "sum:likes", "--total")[1])[1:]
    likes = [n for x in t if (n := number(get(x, "likes"))) is not None]
    same("total", (both[-1][0], float(both[-1][1] or 0), both[-1][2]), ("TOTAL", sum(likes), str(len(t))), tag)
    order = [float(x[1]) if x[1] else -1.0 for x in both[:-1]]
    same("sort", order, sorted(order, reverse=True), tag)

    # stack: other orders of columns, and columns that are not in each file
    parts, want = [], []
    for i in range(3):
        some = names if r.random() < 0.4 else r.sample(names, r.randint(2, len(names)))
        piece = r.sample(t, r.randint(0, len(t))) if not big else t
        piece = [x for x in piece if any(get(x, c) != "" for c in some)]
        parts.append(save(f"part{i}.csv", some, [[get(x, c) for c in some] for x in piece], r))
        want += [{**{c: get(x, c) for c in some}, "file": f"part{i}.csv"} for x in piece]
    got = rows_of(run("stack", *parts)[1])
    same("stack", [{k: v for k, v in zip(got[0], x) if v} for x in got[1:]], [{k: v for k, v in x.items() if v} for x in want], tag)

    # filter, with chosen columns
    code, out, err = run("filter", a, "--where", "text~need", "--where", "published>=2025-06-15", "--where", "sentiment!=", "--take", "id,text,likes")
    want = [[get(x, "id"), get(x, "text"), get(x, "likes")] for x in t if "need" in get(x, "text").lower() and (d := day_of(get(x, "published"))) and d >= datetime.date(2025, 6, 15) and get(x, "sentiment").strip()]
    same("filter", rows_of(out)[1:], want, tag)
    code, out, err = run("filter", a, "--where", "likes<700", "--where", "platform=TIKTOK", "--where", "text!~wow")
    want = [x for x in t if (n := number(get(x, "likes"))) is not None and n < 700 and get(x, "platform").strip().lower() == "tiktok" and "wow" not in get(x, "text").lower()]
    same("filter, whole rows", rows_of(out)[1:], want, tag)

    # top
    code, out, err = run("top", a, "--by", "views", "--n", "3", "--per", "platform", "--take", "id,views")
    per = collections.defaultdict(list)
    for x in t:
        if get(x, "views").strip():
            per[get(x, "platform").strip().lower()].append(x)
    want = [[get(x, "id"), get(x, "views")] for k in sorted(per, key=lambda s: s.encode()) for x in sorted(per[k], key=lambda x: -number(get(x, "views")))[:3]]
    same("top", rows_of(out)[1:], want, tag)

    # latest and join
    code, out, err = run("latest", a, "--key", "id", "--by", "views")
    best = {}
    for i, x in enumerate(t):
        v = number(get(x, "views"))
        v = -1 if v is None else v
        if get(x, "id") not in best or v >= best[get(x, "id")][0]:
            best[get(x, "id")] = (v, i)
    keep = [t[i] for _, i in sorted(best.values(), key=lambda p: p[1])]
    same("latest", rows_of(out)[1:], keep, tag)
    b = save("b.csv", names, keep, r)
    code, out, err = run("join", a, b, "--on", "id", "--take", "sentiment,text")
    index = {get(x, "id"): x for x in keep}
    same("join", rows_of(out), [names + ["sentiment_2", "text_2"]] * bool(1) + [x + [get(index[get(x, "id")], "sentiment"), get(index[get(x, "id")], "text")] for x in t], tag)
    code, out, err = run("join", b, a, "--on", "id")
    repeats = len(t) != len({get(x, "id") for x in t})
    same("join stops when the key is not unique", (code, out == ""), (3, True) if repeats else (0, False), tag)

    # compare
    new, added, removed, changed = [], 0, 0, 0
    for x in keep:
        k = r.random()
        if k < 0.1:
            removed += 1
            continue
        y = list(x)
        if k < 0.3:
            y[col["text"]] += "!"
            changed += 1
        elif k < 0.4 and number(y[col["views"]]) is not None:
            y[col["views"]] += ".0" if "." not in y[col["views"]] else "0"  # the same number, written in another way
        new.append(y)
    for i in range(r.randint(0, 5)):
        new.append([f"new{i}", *["x"] * 6])
        added += 1
    c = save("c.csv", names, r.sample(new, len(new)), r)
    code, out, err = run("compare", b, c, "--key", "id", "--show", "0")
    n = {x[0]: x[1] for x in rows_of(out)}
    same("compare", (n.get("added"), n.get("removed"), n.get("changed"), n.get("the same")), tuple(str(v) for v in (added, removed, changed, len(keep) - removed - changed)), tag)

    # match
    phrases = ["need", "love it", "I'll buy", "🔥", "wow", "été", "où acheter", "買いたい", "good need"]
    with open(os.path.join(WORK, "p.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(phrases) + "\n")
    code, out, err = run("match", a, "--column", "text", "--phrases", os.path.join(WORK, "p.txt"))
    letter = "[^\\W_\u3000-\u9fff\u2000-\u2bff\U00010000-\U0010ffff\ufe00-\ufe0f]"
    rx = [(f"(?<!{letter})" if re.match(letter, p.lower()) else "") + re.escape(p.lower()) + (f"(?!{letter})" if re.match(letter, p[-1]) else "") for p in phrases]
    want = [sum(bool(re.search(q, get(x, "text").lower().replace("’", "'"))) for q in rx) for x in t]
    same("match", [int(x[-2]) for x in rows_of(out)[1:]], want, tag)

    # check
    code, out, err = run("check", a, "--key", "id")
    n = {x[0]: x for x in rows_of(out)}
    same("check", (n["rows"][1], n["rows that repeat a id"][1], n["rows that are the same as another row"][1]), (str(len(t)), str(len(t) - len({get(x, "id") for x in t})), str(len(t) - len({tuple(x) for x in t}))), tag)
    if t:
        for c in names:
            v = [get(x, c) for x in t]
            same("check " + c, (n[c][1], n[c][2], n[c][3]), (str(sum(x != "" for x in v)), str(sum(x == "" for x in v)), str(len({x for x in v if x != ""}))), tag)

    # tabs, semicolons and UTF-16 give the same answer as the normal CSV
    base = run("group", a, "--by", "platform,sentiment", "--show", "n,sum:views")[1]
    for sep, code in (("\t", "utf-8"), (";", "utf-8"), ("\t", "utf-16")):
        with open(os.path.join(WORK, "d.csv"), "w", newline="", encoding=code) as f:
            w = csv.writer(f, delimiter=sep, lineterminator="\r\n")
            w.writerow(names)
            w.writerows(t)
        same(f"separator {sep!r} {code}", run("group", os.path.join(WORK, "d.csv"), "--by", "platform,sentiment", "--show", "n,sum:views")[1], base, tag)

    # connector results: a Sheet, a list of objects, Snowflake
    with open(os.path.join(WORK, "s.json"), "w", encoding="utf-8") as f:
        json.dump({"range": "A1", "values": [names] + [x[: max([i + 1 for i, v in enumerate(x) if v != ""], default=0)] for x in t]}, f)
    same("pull a Sheet", rows_of(run("pull", os.path.join(WORK, "s.json"))[1]), [names] + [x for x in t if any(x)], tag)
    with open(os.path.join(WORK, "o.json"), "w", encoding="utf-8") as f:
        json.dump([{k: v for k, v in zip(names, x) if v != "" or k == "id"} for x in t], f, ensure_ascii=r.random() < 0.5)
    got = rows_of(run("pull", os.path.join(WORK, "o.json"))[1])
    if t:
        same("pull objects", [dict(zip(got[0], x)) for x in got[1:]], [{k: get(x, k) for k in got[0]} for x in t], tag)
    for cut in (0, 1):
        with open(os.path.join(WORK, "w.json"), "w", encoding="utf-8") as f:
            json.dump({"result_set": {"resultSetMetaData": {"numRows": len(t) + cut, "rowType": [{"name": k, "type": "text"} for k in names]}, "data": [[v or None for v in x] for x in t]}}, f)
        code, out, err = run("pull", os.path.join(WORK, "w.json"))
        same("pull from Snowflake", (code, rows_of(out)), (3, []) if cut else (0, [names] + t), tag)


def damaged(seed):
    """Wrong files must give a message, not a crash, and the same answer each time."""
    r = random.Random(seed)
    names, t = table(r, r.choice([0, 3, 40, 20000 if seed % 10 == 0 else 5]))
    with open(save("x.csv", names, t, r), "rb") as f:
        data = bytearray(f.read())
    for _ in range(r.randint(1, 6)):
        k = r.randint(0, 4)
        at = r.randrange(len(data) + 1)
        if k == 0:
            data[at:at] = r.choice([b'"', b'""', b",", b"\n", b"\r", b"\x00", b"\xff", b"\xf0\x9f", b'"\n"'])
        elif k == 1:
            del data[at : at + r.randint(1, 30)]
        elif k == 2 and data:
            data[r.randrange(len(data))] = r.randrange(256)
        elif k == 3:
            data = data[:at]
    path = os.path.join(WORK, "y.csv")
    with open(path, "wb") as f:
        f.write(data)
    for args in (["check", path], ["group", path, "--by", "platform", "--show", "n,median:likes"], ["filter", path, "--where", "likes>3"], ["top", path, "--by", "views"], ["latest", path, "--key", "id", "--by", "views"],
                 ["join", path, path, "--on", "id", "--first"], ["compare", path, path, "--key", "id"], ["match", path, "--column", "text", "--phrases", path], ["pull", path]):
        code, out, err = run(*args)
        if code not in (0, 1, 3):
            same("damaged file: " + args[0], code, "0, 1 or 3", f"(seed {seed}) {err[-300:]}")
        if code and not err.strip():
            same("damaged file, no message: " + args[0], code, "a message", f"(seed {seed})")


for i in range(ROUNDS):
    one_round(i, big=i % 20 == 7)
for i in range(ROUNDS * 3):
    damaged(i)
print(f"{ROUNDS} random tables and {ROUNDS * 3} damaged files: {bad} differences")
sys.exit(bad > 0)
