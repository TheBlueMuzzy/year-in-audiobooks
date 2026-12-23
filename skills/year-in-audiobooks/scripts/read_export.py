#!/usr/bin/env python3
"""Turn an app's own export into listens.csv and a per-book draft.

  read_export.py EXPORT [EXPORT ...] --out DIR [--tz America/New_York]

Accepts a .zip, .json or .csv from Google Takeout, Amazon's data request (Audible), Libby or Goodreads.
Writes  DIR/listens.csv  when,title,minutes,source   (one row per logged listen)
        DIR/draft.csv    title,author,first,last,listens,hours_heard,longest_gap_days,stars,source
Files it can't recognise are listed with their columns, so they can be mapped by hand.
Standard library only. Nothing is uploaded, and zips are read without being unpacked.
"""
import argparse, csv, io, json, re, sys, zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LIMIT = 300_000_000
listens, extra, unknown = [], {}, []


def files(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for i in z.infolist():
                if i.filename.lower().endswith((".json", ".csv")) and i.file_size < LIMIT:
                    yield i.filename, z.read(i).decode("utf-8-sig", "replace")
    else:
        yield Path(path).name, Path(path).read_text(encoding="utf-8-sig", errors="replace")


def local(t, tz):
    return t.astimezone(tz).replace(tzinfo=None) if t.tzinfo else t


def when(v):
    v = v.strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(v)
    except ValueError:
        pass
    for f in ("%m/%d/%Y %H:%M:%S", "%m/%d/%Y %H:%M", "%m/%d/%y %H:%M", "%B %d, %Y %H:%M", "%m/%d/%Y", "%Y/%m/%d", "%d-%b-%Y"):
        try:
            return datetime.strptime(v, f)
        except ValueError:
            pass
    return None


def note(title, src, **k):
    if title:
        extra.setdefault((title, src), {}).update({a: b for a, b in k.items() if b})


def takeout(name, data, tz):
    n = other = 0
    for r in data:
        if not isinstance(r, dict) or "Books" not in " ".join([str(r.get("header", ""))] + [str(p) for p in r.get("products", [])]):
            continue
        m = re.match(r"Listened to (.+)", str(r.get("title", "")), re.S)
        t = when(str(r.get("time", "")))
        if m and t:
            listens.append((local(t, tz), m.group(1).strip(), "", "google")); n += 1
        else:
            other += 1
    print(f"{name}: {n} audiobook listens, {other} other Play Books entries skipped")
    return n + other > 0


def libby(name, data):
    n = 0
    for r in data.get("timeline", []):
        if (r.get("cover") or {}).get("format") not in (None, "audiobook"):
            continue
        title = r.get("title"); title = title.get("text") if isinstance(title, dict) else title
        try:
            t = datetime.fromtimestamp(int(r["timestamp"]) / 1000, timezone.utc).date().isoformat()
        except (KeyError, ValueError, TypeError):
            continue
        n += 1
        act = str(r.get("activity", "")).lower()
        note(title, "libby", author=r.get("author"), **({"first": t} if act == "borrowed" else {"last": t} if act == "returned" else {}))
    print(f"{name}: {n} Libby events. These are borrow and return dates, not listening dates")
    return True


def table(name, text, tz):
    R = csv.DictReader(io.StringIO(text))
    cols = R.fieldnames or []
    low = {re.sub(r"[^a-z]", "", c.lower()): c for c in cols}

    def find(*words):
        return next((c for k, c in low.items() if all(w in k for w in words)), None)

    if "exclusiveshelf" in low and "myrating" in low:
        n = 0
        for r in R:
            d = when(r.get(low.get("dateread", ""), "") or "")
            note(r[low["title"]], "goodreads", author=r.get(low.get("author", ""), ""), last=d.date().isoformat() if d else "",
                 stars=(r[low["myrating"]] or "0").strip("0") or "", format=r.get(low.get("binding", ""), "")); n += 1
        print(f"{name}: {n} Goodreads books. It mixes print and audio, so ask which were audiobooks")
        return
    if "activity" in low and "timestamp" in low and "title" in low:
        n = 0
        for r in R:
            t = when(r[low["timestamp"]] or "")
            act = (r[low["activity"]] or "").lower()
            if t:
                note(r[low["title"]], "libby", author=r.get(low.get("author", ""), ""),
                     **({"first": t.date().isoformat()} if "borrow" in act else {"last": t.date().isoformat()} if "return" in act else {})); n += 1
        print(f"{name}: {n} Libby events. These are borrow and return dates, not listening dates")
        return
    start, dur = find("start", "date") or find("start", "time"), find("duration", "milli")
    title = find("product", "name") or find("title") or find("book", "name") or find("asin")
    if start and dur and title:
        n = 0
        for r in R:
            t = when(r[start] or "")
            try:
                mins = float(r[dur] or 0) / 60000
            except ValueError:
                continue
            if t and mins >= 1 and r[title]:
                listens.append((local(t, tz), r[title].strip(), round(mins, 1), "audible")); n += 1
        print(f"{name}: {n} Audible sessions of a minute or more, read from columns {start}, {dur}, {title}")
        return
    unknown.append((name, cols))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("exports", nargs="+"); p.add_argument("--out", required=True); p.add_argument("--tz", default="UTC")
a = p.parse_args()
tz = ZoneInfo(a.tz)
for e in a.exports:
    for name, text in files(e):
        if name.lower().endswith(".json"):
            try:
                d = json.loads(text)
            except ValueError:
                unknown.append((name, ["not valid JSON"])); continue
            if isinstance(d, dict) and "timeline" in d:
                libby(name, d)
            elif not (isinstance(d, list) and takeout(name, d, tz)):
                unknown.append((name, sorted(d)[:12] if isinstance(d, dict) else [f"list of {len(d)}"] if isinstance(d, list) else []))
        elif name.lower().endswith(".csv"):
            table(name, text, tz)
        else:
            unknown.append((name, ["not a .zip, .json or .csv"]))

out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
listens = sorted(set(listens), key=lambda x: (x[0], x[1]))
with open(out / "listens.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["when", "title", "minutes", "source"])
    w.writerows([(t.date().isoformat() if s == "audible" and not (t.hour or t.minute or t.second) else t.isoformat(timespec="minutes"), n, m, s) for t, n, m, s in listens])
by = defaultdict(list)
for t, n, m, s in listens:
    by[(n, s)].append((t, m))
with open(out / "draft.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["title", "author", "first", "last", "listens", "hours_heard", "longest_gap_days", "stars", "source"])
    for (n, s) in sorted(set(by) | set(extra), key=lambda k: (by[k][-1][0].date().isoformat() if by.get(k) else extra.get(k, {}).get("last", ""), k[0])):
        L, x = by.get((n, s), []), extra.get((n, s), {})
        d = sorted({t.date() for t, _ in L})
        w.writerow([n, x.get("author", ""), d[0] if d else x.get("first", ""), d[-1] if d else x.get("last", ""), len(L) or "",
                    round(sum(m or 0 for _, m in L) / 60, 1) or "", max((q - p).days for p, q in zip(d, d[1:])) if len(d) > 1 else "", x.get("stars", ""), s])
print(f"Wrote {out}/listens.csv ({len(listens)} rows) and {out}/draft.csv ({len(set(by) | set(extra))} titles)")
if unknown:
    print("Not recognised:")
    for n, c in unknown[:40]:
        print(f"  {n}: {', '.join(map(str, c))[:200]}")
if not listens and not extra:
    sys.exit("Nothing usable found. See references/getting-your-data.md")
