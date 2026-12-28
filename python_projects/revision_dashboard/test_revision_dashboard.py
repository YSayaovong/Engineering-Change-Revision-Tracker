import sys, tempfile, unittest
from pathlib import Path
from contextlib import closing
sys.path.insert(0, str(Path(__file__).resolve().parent))
SAMPLES = Path(__file__).resolve().parent / "sample_data"

import revision_dashboard as revisions

class RevisionTests(unittest.TestCase):
    def test_revision_lifecycle(self):
            with tempfile.TemporaryDirectory() as d, closing(revisions.tracker.connect(Path(d) / "changes.sqlite")) as db:
                ident = revisions.tracker.create(db, "P-1234", "A", "B", "Mounting hole", "designer")
                with self.assertRaises(ValueError): revisions.tracker.transition(db, ident, "APPROVED", "reviewer")
                for state in ("SUBMITTED", "IN_REVIEW", "APPROVED", "RELEASED"):
                    revisions.tracker.transition(db, ident, state, "demo")
                self.assertEqual(revisions.status_counts(db)["RELEASED"], 1)
                self.assertEqual(len(revisions.history(db, ident)), 5)
                self.assertEqual(revisions.list_changes(db, "mounting", "RELEASED")[0]["id"], ident)

if __name__ == "__main__":
    unittest.main()
