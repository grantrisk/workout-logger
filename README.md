# Workout Logger

A deliberately tiny, single-file workout logger. Claude plans the session and hands over
a link; the phone shows it, runs rest timers, and records what was done; the results
get pasted back into chat.

- **Site:** `index.html` — static, no framework, no build. Hosted on GitHub Pages.
- **Workout in the URL:** JSON → raw DEFLATE → base64url in `#z=…`. Fallback `#j=` with
  URI-encoded JSON, or paste a link/JSON into the box on the start page.
- **Phone storage:** only the current session, in `localStorage`, keyed by a hash of the
  workout. Opening a different workout replaces it (with a warning if results weren't copied).
- **Results:** plain Markdown with targets inline, copied to the clipboard.

## Layout

```
index.html                         the whole site
examples/push-a.json               sample workout (supersets, drops, per-set arrays, timed)
skill/workout-planner/             Claude skill: plans sessions, saves results to Drive
  SKILL.md
  scripts/encode.py                validate a workout and print its #z= link
  references/schema.md             workout JSON schema + results format
  references/exercises.md          canonical exercise names (generated from the old export)
  references/training-program-template.md
tools/import_csv.py                one-time import of the old app's CSV → out/Workouts/*.md
```

## Use

Make a link for a workout file:

```bash
python3 skill/workout-planner/scripts/encode.py examples/push-a.json
```

Run locally (any static server; `CompressionStream` needs a secure context, which
`localhost` is):

```bash
python3 -m http.server 8000
```

Import the old history (writes to `out/`, which is git-ignored because it's personal data —
upload `out/Workouts/` to the Drive `Workouts/` folder):

```bash
python3 tools/import_csv.py ~/Downloads/WorkoutExport.csv
```

## Deploy

Push to a public GitHub repo named `workout-logger`, then Settings → Pages → deploy from
`main` / root. The site is served at `https://grantrisk.github.io/workout-logger/`.

## Skill install

Zip `skill/workout-planner/` and upload it in Claude (Settings → Capabilities → Skills),
or copy it to `~/.claude/skills/` for Claude Code.

## Open question

History storage assumes the Claude mobile app's Drive connector can **create** a plain
`.md` file in `Workouts/`. If it can't, fall back to a private `training-log` GitHub repo
used through Claude Code (the skill describes both).
