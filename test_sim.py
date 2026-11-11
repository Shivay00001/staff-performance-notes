#!/usr/bin/env python3
"""Sim tests for staff-performance-notes (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import staff_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def sample():
    return {"notes": [
        {"staff": "Ramesh", "date": "2026-11-01", "rating": 4,
         "note": "Good with customers"},
        {"staff": "Ramesh", "date": "2026-11-05", "rating": 5,
         "note": "Closed big sale"},
        {"staff": "Sita", "date": "2026-11-02", "rating": 3,
         "note": "Needs training"},
    ], "search": ""}


def main():
    r = staff_engine.build(staff_engine.parse_inputs(sample()))
    check("Ramesh count 2", [s for s in r["summary"]
                             if s["staff"] == "Ramesh"][0]["note_count"] == 2)
    check("Ramesh avg 4.5", [s for s in r["summary"]
                             if s["staff"] == "Ramesh"][0]["avg_rating"] == 4.5,
          str(r["summary"]))
    check("Sita avg 3", [s for s in r["summary"]
                         if s["staff"] == "Sita"][0]["avg_rating"] == 3)
    check("overall avg 4.0", r["overall_avg_rating"] == 4.0,
          str(r["overall_avg_rating"]))
    check("latest Ramesh note", [s for s in r["summary"]
                                 if s["staff"] == "Ramesh"][0]["latest_note"]
          == "Closed big sale")
    # search filters notes
    p = sample()
    p["search"] = "training"
    r = staff_engine.build(staff_engine.parse_inputs(p))
    check("search training 1 note", len(r["notes"]) == 1
          and r["notes"][0]["staff"] == "Sita", str(r["notes"]))
    check("search keeps full summary", len(r["summary"]) == 2)
    p = sample()
    p["search"] = "RAMESH"
    r = staff_engine.build(staff_engine.parse_inputs(p))
    check("search case-insensitive", len(r["notes"]) == 2)
    # empty notes
    r = staff_engine.build(staff_engine.parse_inputs(
        {"notes": [], "search": ""}))
    check("empty: no summary", r["summary"] == [] and
          r["overall_avg_rating"] is None)
    # validation
    for bad, why in [
            ({"notes": [{"staff": "A", "date": "2026-11-01", "rating": 6,
                         "note": "x"}]}, "rating 6"),
            ({"notes": [{"staff": "A", "date": "2026-11-01", "rating": 0,
                         "note": "x"}]}, "rating 0"),
            ({"notes": [{"staff": "A", "date": "2026-11-01", "rating": 4.5,
                         "note": "x"}]}, "rating 4.5"),
            ({"notes": [{"staff": "", "date": "2026-11-01", "rating": 4,
                         "note": "x"}]}, "empty staff"),
            ({"notes": [{"staff": "A", "date": "01-11-2026", "rating": 4,
                         "note": "x"}]}, "bad date"),
            ({"notes": "nope"}, "notes not list"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            staff_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = staff_engine.build(staff_engine.parse_inputs(sample()))
    md = staff_engine.export_text(r, "md")
    check("export md has Ramesh", "Ramesh" in md and "4.5" in md, md[:200])
    txt = staff_engine.export_text(r, "txt")
    check("export txt has Sita", "Sita" in txt)
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
