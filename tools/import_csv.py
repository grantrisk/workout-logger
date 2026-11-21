#!/usr/bin/env python3
"""One-time import of the old app's WorkoutExport.csv.

Writes one Markdown file per session to out/Workouts/ (same shape as the
logger's results text, ready to upload to the Drive Workouts/ folder) and
regenerates skill/workout-planner/references/exercises.md from the CSV's
exercise names.

The CSV stores weight in kg; output is lb. Dumbbell weights are per hand
(the CSV's "multiplier" column is only a volume multiplier and is ignored).

Usage: python3 tools/import_csv.py ~/Downloads/WorkoutExport.csv
"""
import collections
import csv
import datetime as dt
import pathlib
import re
import sys

KG_TO_LB = 2.2046226218
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "Workouts"
EXERCISES = ROOT / "skill" / "workout-planner" / "references" / "exercises.md"


def lb(kg):
    v = round(float(kg) * KG_TO_LB * 2) / 2  # nearest 0.5 lb
    return int(v) if v == int(v) else v


def mmss(secs):
    secs = int(round(secs))
    return f"{secs // 60}:{secs % 60:02d}"


def fmt_set(row):
    reps = int(row["Reps"].strip() or 0)
    kg = float(row["Weight(kg)"] or 0)
    secs = float(row["Duration(s)"] or 0)
    meters = float(row["Distance(m)"] or 0)
    if meters > 0:
        s = f"{meters / 1609.344:.2f} mi"
        return s + (f" in {mmss(secs)}" if secs else "")
    if secs > 0 and reps == 0:
        return f"{int(round(secs))}s" + (f" × {lb(kg)} lb" if kg else "")
    load = f"{lb(kg)} lb" if kg > 0 else "BW"
    return f"{reps} × {load}"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    sessions = collections.OrderedDict()
    for r in rows:
        sessions.setdefault(r["Date"], []).append(r)

    OUT.mkdir(parents=True, exist_ok=True)
    used = collections.Counter()
    for stamp, srows in sorted(sessions.items()):
        when = dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S %z").astimezone()  # local time
        date = when.date().isoformat()
        by_ex = collections.OrderedDict()
        for r in srows:
            by_ex.setdefault(r["Exercise"], []).append(r)
        title = " / ".join(list(by_ex)[:2]) + (" …" if len(by_ex) > 2 else "")
        lines = [f"# Imported: {title}", f"Date: {date} · Unit: lb · Source: old app export", ""]
        for ei, (name, exrows) in enumerate(by_ex.items(), 1):
            lines.append(f"## {ei} · {name}")
            warm = [fmt_set(r) for r in exrows if r["isWarmup"].strip() == "true"]
            work = [fmt_set(r) for r in exrows if r["isWarmup"].strip() != "true"]
            if warm:
                lines.append(f"- Warmup: {', '.join(warm)}")
            for i, s in enumerate(work, 1):
                lines.append(f"- {i}: {s}")
            lines.append("")
        used[date] += 1
        suffix = f"-{used[date]}" if used[date] > 1 else ""
        (OUT / f"{date}-imported{suffix}.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    counts = collections.Counter(r["Exercise"] for r in rows)
    last = {}
    for r in rows:
        d = dt.datetime.strptime(r["Date"], "%Y-%m-%d %H:%M:%S %z").astimezone().date().isoformat()
        last[r["Exercise"]] = max(last.get(r["Exercise"], d), d)
    ex_lines = [
        "# Canonical exercise names",
        "",
        "Use these exact names in workouts so history lines up. Add new names only when",
        "an exercise is genuinely new, and keep the same naming style.",
        "",
        "| Exercise | Logged sets | Last done |",
        "|---|---|---|",
    ]
    for name, n in counts.most_common():
        ex_lines.append(f"| {name} | {n} | {last[name]} |")
    EXERCISES.write_text("\n".join(ex_lines) + "\n", encoding="utf-8")
    print(f"{len(sessions)} sessions -> {OUT}")
    print(f"{len(counts)} exercises -> {EXERCISES}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(pathlib.Path(sys.argv[1]).expanduser())
