"""06 | Extend the existing revision tracker with filter, summary and CSV reporting."""
import argparse
import sys
import sqlite3
from contextlib import closing
from pathlib import Path
from table_io import write_csv

# When installed in the original revision repository, reuse its existing engine.
# The independent workbench ships a snapshot of that same engine alongside this file.
original_src = Path(__file__).resolve().parents[2] / "src"
if (original_src / "tracker.py").is_file():
    sys.path.insert(0, str(original_src))
import tracker

DEFAULT_DB = Path.home() / ".engineering_tools" / "changes.sqlite"
FIELDS = ("id", "part_number", "from_rev", "to_rev", "description", "status")


def list_changes(db, query="", status="ALL"):
    if status != "ALL" and status not in tracker.ALLOWED:
        raise ValueError("Unknown change status.")
    rows = [dict(row) for row in db.execute("SELECT * FROM changes ORDER BY id DESC")]
    return [r for r in rows if (status == "ALL" or r["status"] == status)
            and query.casefold() in (r["part_number"] + " " + r["description"]).casefold()]


def status_counts(db):
    counts = {state: 0 for state in tracker.ALLOWED}
    for row in db.execute("SELECT status, COUNT(*) AS total FROM changes GROUP BY status"):
        counts[row["status"]] = row["total"]
    return counts


def history(db, change_id):
    if db.execute("SELECT 1 FROM changes WHERE id=?", (change_id,)).fetchone() is None:
        raise ValueError("Change request not found.")
    return [dict(row) for row in db.execute("SELECT * FROM history WHERE change_id=? ORDER BY id", (change_id,))]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    s = p.add_subparsers(dest="action", required=True)
    c = s.add_parser("create")
    for field in ("part", "from_rev", "to_rev", "description", "actor"):
        c.add_argument(field)
    t = s.add_parser("transition"); t.add_argument("id", type=int); t.add_argument("status", choices=tracker.ALLOWED); t.add_argument("actor")
    l = s.add_parser("list"); l.add_argument("--query", default=""); l.add_argument("--status", choices=("ALL", *tracker.ALLOWED), default="ALL"); l.add_argument("--output", type=Path)
    h = s.add_parser("history"); h.add_argument("id", type=int)
    s.add_parser("summary")
    args = p.parse_args()
    try:
        with closing(tracker.connect(args.db)) as db:
            if args.action == "create":
                print(f"Draft #{tracker.create(db, args.part, args.from_rev, args.to_rev, args.description, args.actor)}")
            elif args.action == "transition":
                tracker.transition(db, args.id, args.status, args.actor); print("Transition recorded.")
            elif args.action == "history":
                for row in history(db, args.id): print(row)
            elif args.action == "summary":
                print(status_counts(db))
            else:
                rows = list_changes(db, args.query, args.status)
                for row in rows: print(row)
                if args.output: write_csv(args.output, FIELDS, rows)
    except (ValueError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
