import os
import tempfile
import unittest

from kadaivoice import config
from kadaivoice.db.connection import get_conn
from kadaivoice.db.schema import init_db
from kadaivoice.db.seed import seed_demo


class DBTestCase(unittest.TestCase):
    """Each test gets a fresh temporary SQLite file."""
    seeded = True

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self._old = config.DB_PATH
        config.DB_PATH = os.path.join(self._dir.name, "test.db")
        init_db()
        if self.seeded:
            with get_conn() as conn:
                seed_demo(conn)

    def tearDown(self):
        config.DB_PATH = self._old
        self._dir.cleanup()

    def product(self, name):
        with get_conn() as c:
            return dict(c.execute("SELECT * FROM products WHERE name = ?", (name,)).fetchone())

    def customer(self, name):
        with get_conn() as c:
            return dict(c.execute("SELECT * FROM customers WHERE name = ?", (name,)).fetchone())
