# Staff Performance Notes

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Per-staff notes with date, a 1–5 rating and free text; summary per staff (note count, average rating, latest note) plus search/filter across staff names and note text.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded. Notes live in the browser until you save a summary (saved locally under `data/items.json`).

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- A note is one staff member + one date + a whole-number rating 1–5 + text.
- Per-staff summary: note count, average rating (rounded to 2 dp), latest note date/text.
- Overall average = mean of all ratings entered.
- Search is a case-insensitive substring match on staff name and note text; it filters the listed notes but never changes the per-staff summary.
- Ratings are the user's own judgement — this tool only averages and lists them; it does not score staff and no rating rule is invented.