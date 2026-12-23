#!/usr/bin/env python3
"""Turn a book list into year-in-review facts, then into a page.

  recap.py facts --books books.csv --year 2026 [--listens listens.csv] [--ratings ratings.csv] [--compare-previous] [--show-spend] [--asof YYYY-MM-DD] --out facts.json
  recap.py page  --facts facts.json --words words.json [--owned owned.txt] --out recap.html

Standard library only. Column meanings: references/data-format.md
"""
import argparse, csv, json, re, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = ["a", "b", "c"]  # colors for the three biggest series; everything else is "o"


def die(problems):
    print("Fix these first:", file=sys.stderr)
    for p in problems:
        print("  - " + p, file=sys.stderr)
    sys.exit(1)


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def key(title):
    t = re.sub(r"\(.*?\)", "", title.lower().replace("&", "and"))
    t = re.sub(r"^(the|a|an)\s+", "", t.strip())
    return re.sub(r"[^\w]+", "", t) or re.sub(r"\s+", "", title.lower())


def in_list(title, titles):
    """Same title, or the same title with a subtitle on one side only."""
    full = {key(t) for t in titles}
    if key(title) in full:
        return True
    if ":" in title:
        return key(title.split(":")[0]) in full
    return key(title) in {key(t.split(":")[0]) for t in titles if ":" in t}


def num(v, what, where, bad, lo, hi):
    if not v:
        return None
    try:
        n = float(v)
    except ValueError:
        bad.append(f"{where}: {what} '{v}' is not a number")
        return None
    if not lo <= n <= hi:
        bad.append(f"{where}: {what} {v} is outside {lo} to {hi}")
        return None
    return n


def day(v, what, where, bad):
    if not v:
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        bad.append(f"{where}: {what} '{v}' must look like 2026-01-31")
        return None


def load_books(path):
    bad, warn, out, seen = [], [], [], set()
    data = rows(path)
    if not data:
        die([f"{path} has no rows"])
    missing = {"title", "hours", "finish", "status"} - set(data[0])
    if missing:
        die([f"{path} is missing columns: {', '.join(sorted(missing))}"])
    for i, r in enumerate(data, 2):
        w = f"row {i} ({r['title'] or 'no title'})"
        if not r["title"]:
            bad.append(f"row {i}: no title")
            continue
        st = r["status"].lower().replace(" ", "_")
        if st not in ("finished", "dropped", "in_progress"):
            bad.append(f"{w}: status must be finished, dropped or in_progress, not '{r['status']}'")
        b = dict(title=r["title"], short=r.get("short") or r["title"], author=r.get("author", ""),
                 narrator=r.get("narrator", ""), series=r.get("series", ""), status=st,
                 hours=num(r["hours"], "hours", w, bad, 0.05, 250),
                 start=day(r.get("start", ""), "start", w, bad), finish=day(r["finish"], "finish", w, bad),
                 stars=num(r.get("stars", ""), "stars", w, bad, 0.5, 5),
                 published=num(r.get("published", ""), "published", w, bad, -1000, 2200),
                 price=num(r.get("price", ""), "price", w, bad, 0, 1000))
        if b["start"] and b["finish"] and b["start"] > b["finish"]:
            bad.append(f"{w}: starts {b['start']} after it finishes {b['finish']}")
        if st == "finished" and b["hours"] is None and b["finish"]:
            bad.append(f"{w}: finished books need a runtime in hours")
        if st == "finished" and not b["finish"]:
            warn.append(f"{w}: finished but no finish date, so it is left out")
        k = (key(b["title"]), b["finish"])
        if k in seen:
            bad.append(f"{w}: listed twice with the same finish date")
        seen.add(k)
        out.append(b)
    if bad:
        die(bad)
    return out, warn


def load_listens(path, year):
    """One row per check-in: 'when' is local time, a date alone is fine."""
    days, hours, bad = set(), Counter(), []
    for i, r in enumerate(rows(path), 2):
        w = r.get("when", "").replace("Z", "")
        try:
            t = datetime.fromisoformat(w)
        except ValueError:
            bad.append(f"listens row {i}: '{w}' must look like 2026-01-31 or 2026-01-31T20:15")
            continue
        if t.year == year:
            days.add(t.date())
            if len(w) > 10:
                hours[t.hour] += 1
    if bad:
        die(bad[:10])
    return sorted(days), [hours[h] for h in range(24)]


def streak(days):
    best = cur = (days[0], days[0])
    for d in days[1:]:
        cur = (cur[0], d) if d - cur[1] == timedelta(1) else (d, d)
        if cur[1] - cur[0] > best[1] - best[0]:
            best = cur
    return best


def iso(d):
    return d.isoformat() if d else None


def facts(a):
    books, warn = load_books(a.books)
    y = a.year
    asof = date.fromisoformat(a.asof) if a.asof else date.today()
    asof = min(asof, date(y, 12, 31))
    fin = sorted((b for b in books if b["status"] == "finished" and b["finish"] and b["finish"].year == y), key=lambda b: b["finish"])
    if not fin:
        die([f"no books with status finished and a finish date in {y}"])
    late = [b["title"] for b in fin if b["finish"] > asof]
    if late:
        die([f"finish date is after {asof}: {t}" for t in late])
    total = sum(b["hours"] for b in fin)

    by_series = defaultdict(float)
    for b in fin:
        if b["series"]:
            by_series[b["series"]] += b["hours"]
    counts = Counter(b["series"] for b in fin if b["series"])
    top = [s for s in sorted(by_series, key=by_series.get, reverse=True) if counts[s] > 1][:3]
    grp = {s: GROUPS[i] for i, s in enumerate(top)}

    def pub(b):
        n = (b["finish"] - b["start"]).days + 1 if b["start"] and b["finish"] else None
        return dict(title=b["title"], short=b["short"], series=b["series"], group=grp.get(b["series"], "o"),
                    hours=b["hours"], start=iso(b["start"]), finish=iso(b["finish"]), days=n,
                    pace=round(b["hours"] / n, 2) if n and b["hours"] else None, stars=b["stars"])

    F = dict(year=y, asof=iso(asof), warnings=warn, count=len(fin), hours=round(total, 1),
             nonstop_days=round(total / 24, 1), average=round(total / len(fin), 1),
             groups=[dict(key=grp[s], name=s, books=counts[s], hours=round(by_series[s], 1)) for s in top],
             finished=[pub(b) for b in fin],
             dropped=[pub(b) for b in books if b["status"] == "dropped" and (b["finish"] or b["start"] or date(1, 1, 1)).year == y],
             in_progress=[pub(b) for b in books if b["status"] == "in_progress"])

    if a.compare_previous:
        p = [b for b in books if b["status"] == "finished" and b["finish"] and b["finish"].year == y - 1]
        if p:
            F["previous"] = dict(count=len(p), hours=round(sum(b["hours"] or 0 for b in p), 1))
    if a.show_spend:
        paid = [b["price"] for b in fin if b["price"] is not None]
        if len(paid) == len(fin):
            F["spend"] = dict(total=round(sum(paid), 2), per_hour=round(sum(paid) / total, 2))
        else:
            warn.append(f"spend left out: {len(fin) - len(paid)} finished books have no price")

    nar = defaultdict(lambda: [0.0, 0, set(), set()])
    for b in fin:
        if b["narrator"]:
            n = nar[b["narrator"]]
            n[0] += b["hours"]; n[1] += 1; n[2].add(b["series"] or b["title"]); n[3].add(grp.get(b["series"], "o"))
    F["narrators"] = [dict(name=k, hours=round(v[0], 1), books=v[1], what=sorted(v[2])[0] if len(v[2]) == 1 else "",
                           group=next(iter(v[3])) if len(v[3]) == 1 else "o", share=round(100 * v[0] / total))
                      for k, v in sorted(nar.items(), key=lambda kv: -kv[1][0])][:5]

    span = defaultdict(set)
    for b in fin:
        if b["series"] in grp and b["start"]:
            span[b["series"]] |= {b["start"] + timedelta(i) for i in range((b["finish"] - b["start"]).days + 1)}
    pairs = [(len(span[s] & span[t]), s, t) for i, s in enumerate(top) for t in top[i + 1:]]
    if pairs and max(pairs)[0] >= 14:
        n, s, t = max(pairs)
        F["overlap"] = dict(days=n, series=[s, t])

    if a.listens:
        days, hrs = load_listens(a.listens, y)
        days = [d for d in days if d <= asof]
        if days:
            s = streak(days)
            F["listening"] = dict(days=len(days), dates=[iso(d) for d in days], elapsed=(asof - date(y, 1, 1)).days + 1,
                                  streak=dict(days=(s[1] - s[0]).days + 1, start=iso(s[0]), end=iso(s[1])))
        if sum(hrs) >= 50:
            F["clock"] = hrs

    stars = {key(b["title"]): (b["title"], b["series"], b["author"], b["stars"]) for b in books if b["stars"]}
    if a.ratings:
        bad = []
        for i, r in enumerate(rows(a.ratings), 2):
            n = num(r.get("stars", ""), "stars", f"ratings row {i}", bad, 0.5, 5)
            if n and r.get("title"):
                stars[key(r["title"])] = (r["title"], r.get("series", ""), r.get("author", ""), n)
        if bad:
            die(bad)
    if stars:
        ser = defaultdict(list)
        for t, s, _, n in stars.values():
            if s:
                ser[s].append(n)
        F["ratings"] = dict(count=len(stars), titles=[v[0] for v in stars.values()], spread={str(n): sum(1 for v in stars.values() if int(v[3] + .5) == n) for n in range(5, 0, -1)},
                            perfect_series=sorted(([s, len(v)] for s, v in ser.items() if len(v) > 1 and min(v) == 5), key=lambda x: -x[1]),
                            loved=[v[0] for v in stars.values() if v[3] == 5], disliked=[v[0] for v in stars.values() if v[3] <= 2])
        bus = [b for b in fin if b["stars"] and b["stars"] <= 2]
        if bus:
            F["struggle"] = dict(hours=round(sum(b["hours"] for b in bus), 1), books=[b["title"] for b in bus])
        F["loved_hours"] = round(sum(b["hours"] for b in fin if (b["stars"] or 0) >= 4), 1)

    timed = [b for b in F["finished"] if b["pace"]]
    dated = [b for b in fin if b["published"]]
    F["award_ideas"] = dict(longest=max(F["finished"], key=lambda b: b["hours"])["title"], shortest=min(F["finished"], key=lambda b: b["hours"])["title"],
                            fastest=max(timed, key=lambda b: b["pace"])["title"] if timed else None,
                            most_days=max(timed, key=lambda b: b["days"])["title"] if timed else None,
                            oldest=min(dated, key=lambda b: b["published"])["title"] if dated else None)
    in_series = sum(b["hours"] for b in fin if counts[b["series"]] > 1 and b["series"])
    S = [["Series loyalty", round(100 * in_series / total), "of hours went to series with two or more books this year"],
         ["Focus", max((n["share"] for n in F["narrators"]), default=0), "of hours came from one narrator"]]
    if "listening" in F:
        S.insert(1, ["Consistency", round(100 * F["listening"]["days"] / F["listening"]["elapsed"]), "of days had a logged listen"])
    if "clock" in F:
        S.append(["Night vision", round(100 * (sum(F["clock"][20:]) + sum(F["clock"][:5])) / sum(F["clock"])), "of check-ins fell between 8 pm and 5 am"])
    F["stats"] = [s for s in S if s[1]]
    Path(a.out).write_text(json.dumps(F, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{F['count']} finished in {y}, {F['hours']} hours. Wrote {a.out}")
    for w in warn:
        print("Note: " + w)


NEED = dict(awards=("book", "line"), taste=("head", "text"), picks=("title", "by", "why"), quests=("series", "done", "started", "total", "note"))
CARDS = {"cover", "hours", "calendar", "narrators", "timeline", "clock", "pace", "awards", "class", "struggle", "stars", "taste", "quests", "picks", "end"}


def page(a):
    F = json.loads(Path(a.facts).read_text(encoding="utf-8"))
    W = json.loads(Path(a.words).read_text(encoding="utf-8")) if a.words else {}
    bad = []
    for k, fields in NEED.items():
        for i, item in enumerate(W.get(k, []), 1):
            for f in fields:
                if f not in item:
                    bad.append(f"words: {k} item {i} has no '{f}'")
    for k in ("headlines", "notes"):
        for c in set(W.get(k, {})) - CARDS:
            bad.append(f"words: {k} has unknown card '{c}'. Cards: {', '.join(sorted(CARDS))}")
    mine = {b["title"] for g in ("finished", "dropped", "in_progress") for b in F[g]}
    known = mine | set(F.get("ratings", {}).get("titles", []))
    if a.owned:
        known |= {t.strip() for t in Path(a.owned).read_text(encoding="utf-8").splitlines() if t.strip()}
    elif W.get("picks"):
        print("Note: no --owned list, so picks were only checked against this year's books and rated books")
    for p in W.get("picks", []):
        if in_list(p.get("title", ""), known):
            bad.append(f"pick '{p['title']}' is already in their library, history or wishlist")
    for x in W.get("awards", []):
        if not in_list(x.get("book", ""), mine):
            bad.append(f"award for '{x.get('book')}', which is not in this year's books")
    for q in W.get("quests", []):
        if all(f in q for f in NEED["quests"]) and q["done"] + q["started"] > q["total"]:
            bad.append(f"quest '{q['series']}' has more books done and started than its total")
    if bad:
        die(bad)
    F.pop("award_ideas", None)
    F.pop("warnings", None)
    F.get("ratings", {}).pop("titles", None)
    data = json.dumps(dict(f=F, w=W), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = (HERE.parent / "assets" / "template.html").read_text(encoding="utf-8")
    if html.count("/*DATA*/null") != 1:
        die(["template.html has lost its data slot"])
    title = f"{F['year']} in audiobooks"
    Path(a.out).write_text(html.replace("{{TITLE}}", title).replace("/*DATA*/null", data), encoding="utf-8")
    print(f"Wrote {a.out}")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
q = sub.add_parser("facts"); q.set_defaults(go=facts)
q.add_argument("--books", required=True); q.add_argument("--year", type=int, required=True); q.add_argument("--out", required=True)
q.add_argument("--listens"); q.add_argument("--ratings"); q.add_argument("--asof")
q.add_argument("--compare-previous", action="store_true"); q.add_argument("--show-spend", action="store_true")
q = sub.add_parser("page"); q.set_defaults(go=page)
q.add_argument("--facts", required=True); q.add_argument("--words"); q.add_argument("--owned"); q.add_argument("--out", required=True)
a = p.parse_args()
a.go(a)
