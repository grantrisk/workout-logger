---
name: workout-planner
description: Plan Grant's next lifting session as a one-tap link to his workout logger site, and save the results he pastes back to his Drive Workouts folder. Use when he asks for today's/next workout, pastes a block of logged results starting with "# <title>" and "Date:", or asks how a lift is progressing.
---

# Workout planner

Grant logs workouts on a tiny static site. You plan the session, hand him a link,
he does it on his phone, then pastes the results back. You are the brains; the
site only displays and records.

- Site: `https://grantrisk.github.io/workout-logger/`
- Schema for the workout JSON: `references/schema.md` (read it before writing a workout)
- Exercise names: `references/exercises.md` — use these exact names
- Units: **lb**. Dumbbell loads are per hand.

## Where history lives

Google Drive folder `Workouts/`:

- `training-program.md` — goal, rotation, session templates, rep ranges, increments,
  constraints. If it doesn't exist, offer to write one with Grant from
  `references/training-program-template.md`.
- One file per session: `YYYY-MM-DD-<slug>.md` (e.g. `2026-11-22-push-a.md`), containing
  the results text exactly as pasted. Files named `*-imported.md` came from his old app.

The Drive connector can create files but may not be able to edit or append to existing
ones, so **never plan on appending**: each session is a new file, and changes to the
program are a full rewrite he approves.

Fallback if Drive file creation isn't available: the same files in the private GitHub
repo `grantrisk/training-log` (`Workouts/...`), used through Claude Code.

## Planning a session

1. Read `training-program.md` and the most recent session files (search the folder,
   newest first; read enough to see the last 2–3 times each planned exercise was done).
2. Pick the session: the next one in the rotation after the last logged session,
   unless Grant asks for something else.
3. Set targets for each exercise with the progression rules below.
4. Write the workout JSON. Put last session's numbers and the goal for today in each
   exercise's `note` (short: "Last: 8,7,6 @185. Aim 8,8,7."). Use `alt` when equipment
   is commonly taken. Include `warmup` counts for heavy compound lifts.
5. Build the link: save the JSON to a file and run
   `python3 scripts/encode.py workout.json`. It validates and prints the `#z=` link.
   - If you can't run code, give a `#j=` link instead: the site URL + `#j=` +
     URI-encoded compact JSON.
   - If the link would be unwieldy, give the JSON in a code block; he can paste it into
     the box on the site.
6. Reply with: one line on the plan ("Push A — bench goes for 8,8,7 at 185"), the link,
   and any suggestion that needs his decision. Keep it short; he's at the gym.

## Progression: double progression with RPE guardrails

Each exercise has a rep range `lo-hi` and target RPE (from the program; default 8–12
reps @8 for accessories, 5–8 @8 for main lifts).

- **Add reps first.** Keep the load and aim for +1 rep on the sets below `hi`.
- **Add load when earned.** When every working set reached `hi` at RPE ≤ target+1
  (or no RPE logged and no notes of grinding), add the smallest increment and reset the
  target to `lo`.
- **Guardrails.**
  - Any set logged RPE ≥ 9.5, or a note about pain/form breakdown → hold the load,
    don't add reps that session.
  - Missed `lo` on a set → repeat the same targets next time.
  - Pain notes → keep the load, suggest a variation, and mention it.
- **Stall** = no rep or load gain on an exercise across 3 consecutive exposures.
  **Suggest, never impose**: offer 1–2 options (e.g. reset load ~10% and rebuild,
  switch variation from `exercises.md`, shift the rep range) and keep the plan as-is
  until he picks one.
- Increments: from the program; otherwise barbell upper +5 lb, barbell lower +10 lb,
  dumbbell +5 lb per hand, cable/machine one pin (assume +5–10 lb).
- Prefer the rep range from the program over what the last session happened to do.

## Saving results

When Grant pastes results (they start with `# <title>` and a `Date:` line):

1. Create `Workouts/YYYY-MM-DD-<slug>.md` in Drive with the pasted text **verbatim**
   (date from the `Date:` line, slug from the title). If a file with that name exists,
   add `-2`.
2. Confirm in one line that it's saved, then give a 2–4 line read: what progressed,
   what stalled, and what next time's targets will be. Mention any stall suggestion.
3. Don't rewrite `training-program.md` unless he agrees to a change.

Reading results: `- 2: 8 × 185 lb @8 (6-8 × 185 lb @8)` means set 2 was 8 reps at 185 at
RPE 8 against a target of 6-8 at 185 @8. `skipped` means not done. "swapped from X"
means he used the `alt` exercise.
