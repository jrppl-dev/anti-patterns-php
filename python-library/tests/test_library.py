import contextlib
import io
import os
import tempfile
import unittest

import main
from library import manager


class LibraryTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        os.environ["LIBRARY_DB"] = os.path.join(self.dir.name, "test.db")

    def tearDown(self):
        manager.db.close()
        self.dir.cleanup()

    def run_app(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main.main(list(args))
        return code, out.getvalue().strip()

    def test_borrow_and_return(self):
        self.run_app("add-book", "Dune", "Frank Herbert", "scifi")
        self.run_app("add-member", "Ana", "ana@example.com", "student")
        code, out = self.run_app("borrow", "1", "1")
        self.assertEqual(code, 0)
        self.assertIn("Borrowed, loan 1", out)
        self.assertEqual(self.run_app("return", "1"), (0, "Returned"))

    def test_book_can_not_be_borrowed_twice(self):
        self.run_app("add-book", "Dune", "Frank Herbert", "scifi")
        self.run_app("add-member", "Ana", "ana@example.com", "student")
        self.run_app("borrow", "1", "1")
        self.assertEqual(self.run_app("borrow", "1", "1"), (1, "Book not available"))

    def test_late_book_has_a_fine(self):
        self.run_app("add-book", "Dune", "Frank Herbert", "scifi")
        self.run_app("add-member", "Ana", "ana@example.com", "student")
        self.run_app("borrow", "1", "1")
        manager.db.execute("update loans set due = '2020-01-01'")
        manager.db.commit()
        self.assertEqual(self.run_app("return", "1"), (0, "Returned, fine: 10"))

    def test_search(self):
        self.run_app("add-book", "Dune", "Frank Herbert", "scifi")
        self.assertEqual(self.run_app("search", "dun"), (0, "1 Dune - Frank Herbert"))

    def test_report(self):
        self.run_app("add-book", "Dune", "Frank Herbert", "scifi")
        self.run_app("add-member", "Ana", "ana@example.com", "student")
        self.run_app("borrow", "1", "1")
        self.assertEqual(self.run_app("report", "popular"), (0, "Dune: 1"))
        self.assertEqual(self.run_app("report", "popular", "csv"), (0, "book,loans\nDune,1"))


if __name__ == "__main__":
    unittest.main()
