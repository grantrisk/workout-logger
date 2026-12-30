# Workout JSON schema

The logger reads one JSON object. Keep it compact: omit any field you don't need.

```jsonc
{
  "title": "Push A",          // shown at the top and in the results
  "date": "2026-11-22",       // optional; results fall back to the day it was done
  "unit": "lb",               // appended to numeric loads ("185" -> "185 lb")
  "est": 55,                  // optional estimated minutes
  "note": "Free text shown under the title",
  "blocks": [ /* Block */ ]
}
```

## Block

A block is one exercise (straight sets) or several (superset / circuit).
Each set of a multi-exercise block is a **round**: every exercise once, in order.

| Field | Type | Meaning |
|---|---|---|
| `sets` | int | Sets (or rounds). Default 1. |
| `rest` | int seconds | Rest after each set/round, and before the next block. 0 or omitted = no timer. |
| `restBetween` | int seconds | Multi-exercise only: rest between exercises within a round. |
| `note` | string | Shown under the block heading. |
| `title` | string | Optional heading (defaults to Superset/Circuit for multi-exercise blocks). |
| `ex` | Exercise[] | One or more exercises. |

## Exercise

| Field | Type | Meaning |
|---|---|---|
| `name` | string | Use a name from `exercises.md`. |
| `reps` \| `secs` \| `dist` | number or string, or per-set array | **Exactly one.** Strings allow ranges: `"6-8"`, `"AMRAP"`, `"1 mi"`. |
| `aim` | number, or per-set array | The reps (or secs/dist) you recommend within a range, e.g. `[10,10,8]` for `"8-12"`. Prefilled in the logger. |
| `load` | number or string, or per-set array | Free text: `185`, `"BW"`, `"BW+25"`, `"red band"`. Numbers get `unit` appended. |
| `rpe` | number, or per-set array | Target RPE, shown as `@8`. |
| `warmup` | int | Number of untargeted warmup rows shown before the working sets. |
| `drops` | int, or per-set array | Drop sets after each working set (`[0,0,2]` = two drops after set 3 only). |
| `dropLoad` | number/string, or array | Load for each successive drop (`[40,30]`). |
| `dropRest` | int seconds | Pause between a set and its drops. |
| `tempo` | string | Display only, e.g. `"3-1-1-0"`. |
| `note` | string | Coaching cue or last-session context. |
| `alt` | string | Alternative exercise; the logger shows a swap button and records the swap. |
| `side` | string | e.g. `"each"`: appended to targets ("10 × 25 lb each"). |
| `plates` | `"barbell"` \| `"machine"` \| `"machine2"` \| `false` | Adds a **plates** button that opens the plate calculator at the set's load. Detected from the name: barbell lifts (anything with "Barbell", Back/Front Squat, Deadlift, Romanian/Sumo Deadlift, Good Morning, Upright Row, Hip Thrust) and cable lifts (anything with "Cable" or "Pulldown", as `"machine2"`). Set it only to override that or for other machines: `"machine"` = plate-loaded machine with one loading post (plates summed), `"machine2"` = two independent arms (plates split), `false` = hide the button. |
| `bar` | number | Barbell only: bar weight when it isn't the standard one (e.g. `35`, trap bar `60`). Omit to use the calculator's saved bar. |

Per-set arrays must have one entry per set (the encoder checks this).

## Logger behavior worth knowing

- Recommended values are pre-filled: load, target RPE, and exact numeric targets. Ticking a
  set means "hit the target"; Grant edits whatever differed.
- A range (`"6-8"`) is pre-filled from `aim`, or from a note containing "Aim 8,8,7" with one
  number per set. With neither, reps stay blank for him to type.
- A logged RPE equal to the target may just be the untouched default.
- Rest timers start automatically when a set is ticked, using `restBetween`,
  `dropRest`, or `rest` as appropriate. A `secs` exercise gets a ▶ work timer.
- The **plates** button uses the load typed in that row (or the target load) and opens
  https://gym-plate-calculator.vercel.app with the weight, unit, lift type and bar.
- Only one session is stored on the phone. Opening a new link replaces it
  (with a warning if results weren't copied).

## Results text (what Grant pastes back)

```
# Push A
Date: 2026-11-22 · Unit: lb · Duration: 52 min

Format: done (target). Lines marked skipped were not done.

## A · Barbell Bench Press
- Warmup: 10 × 95 lb, 5 × 135 lb, 3 × 155 lb
- 1: 8 × 185 lb @7 (6-8 × 185 lb @8)
- 2: 8 × 185 lb @8 (6-8 × 185 lb @8)
- 3: 7 × 185 lb @9 (6-8 × 185 lb @8)

## B2 · Lat Pulldown (swapped from Pull Up)
- 1: skipped (8 × BW)

## Notes
Left shoulder a bit tight on set 3.
```

`@n` after the done value is the RPE he logged; the parenthesis is the target.
