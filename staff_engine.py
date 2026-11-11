#!/usr/bin/env python3
"""Staff Performance Notes — 270 item #110.

Pure summary logic over the user's own notes. No rule is invented:
a note is one staff member + one date + a 1-5 rating + free text.
Summary per staff: note count, average rating (rounded to 2 dp),
latest note date, latest note text. Search filters staff name and
note text (case-insensitive substring). Ratings are the user's own
judgement, not a score produced by this tool.
"""
import datetime

MAX_NOTES = 500
MAX_TEXT = 1000
MAX_NAME = 100


def _parse_date(value, field):
    if not isinstance(value, str):
        raise ValueError("%s must be a YYYY-MM-DD date string" % field)
    try:
        return datetime.date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("%s must be a valid YYYY-MM-DD date" % field)


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    notes = payload.get("notes")
    if not isinstance(notes, list):
        raise ValueError("notes must be a list")
    if len(notes) > MAX_NOTES:
        raise ValueError("at most %d notes per summary" % MAX_NOTES)
    parsed = []
    for i, n in enumerate(notes):
        if not isinstance(n, dict):
            raise ValueError("notes[%d] must be an object" % i)
        staff = str(n.get("staff", "")).strip()
        if not staff:
            raise ValueError("notes[%d].staff is required" % i)
        if len(staff) > MAX_NAME:
            raise ValueError("notes[%d].staff is too long" % i)
        date = _parse_date(n.get("date"), "notes[%d].date" % i)
        rating = _num(n.get("rating"), "notes[%d].rating" % i,
                      minimum=1, maximum=5)
        if rating != int(rating):
            raise ValueError("notes[%d].rating must be a whole number 1-5" % i)
        text = str(n.get("note", "")).strip()
        if len(text) > MAX_TEXT:
            raise ValueError("notes[%d].note is too long" % i)
        parsed.append({"staff": staff, "date": date, "rating": int(rating),
                       "note": text})
    search = str(payload.get("search", "") or "").strip().lower()
    return {"notes": parsed, "search": search}


def build(inp):
    notes = inp["notes"]
    search = inp["search"]
    if search:
        shown = [n for n in notes
                 if search in n["staff"].lower()
                 or search in n["note"].lower()]
    else:
        shown = list(notes)
    per_staff = {}
    for n in notes:
        s = per_staff.setdefault(n["staff"], {"ratings": [], "latest": None})
        s["ratings"].append(n["rating"])
        if s["latest"] is None or n["date"] >= s["latest"]["date"]:
            s["latest"] = n
    summary = []
    for staff in sorted(per_staff):
        s = per_staff[staff]
        ratings = s["ratings"]
        summary.append({
            "staff": staff,
            "note_count": len(ratings),
            "avg_rating": round(sum(ratings) / len(ratings), 2),
            "latest_date": s["latest"]["date"].isoformat(),
            "latest_note": s["latest"]["note"],
            "latest_rating": s["latest"]["rating"],
        })
    overall = (round(sum(n["rating"] for n in notes) / len(notes), 2)
               if notes else None)
    return {
        "title": "Staff performance notes — %d note(s), %d staff"
                 % (len(notes), len(summary)),
        "inputs": {
            "note_count": len(notes),
            "search": inp["search"],
        },
        "summary": summary,
        "overall_avg_rating": overall,
        "notes": [{"staff": n["staff"], "date": n["date"].isoformat(),
                   "rating": n["rating"], "note": n["note"]}
                  for n in sorted(shown, key=lambda x: x["date"],
                                  reverse=True)],
        "breakdown": [
            "%s: %d note(s), avg rating %s"
            % (s["staff"], s["note_count"], s["avg_rating"])
            for s in summary
        ] or ["No notes yet."],
        "footnotes": [
            "Ratings are your own judgement (1-5); this tool only "
            "averages and lists them — it does not score staff.",
            "Notes are stored only on this machine (data/items.json).",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        if result["overall_avg_rating"] is not None:
            lines.append("**Overall average rating:** %s"
                         % result["overall_avg_rating"])
        lines.append("")
        lines.append("## Per-staff summary")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for n in result["notes"]:
            lines.append("- %s (%s, %d/5): %s"
                         % (n["staff"], n["date"], n["rating"], n["note"]))
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        if result["overall_avg_rating"] is not None:
            lines.append("Overall average rating: %s"
                         % result["overall_avg_rating"])
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for n in result["notes"]:
            lines.append("- %s (%s, %d/5): %s"
                         % (n["staff"], n["date"], n["rating"], n["note"]))
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
