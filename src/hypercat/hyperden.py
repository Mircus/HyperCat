"""HyperDen preview: append-only validated snapshots and indexed face queries."""
import sqlite3
from .hyperdata import Hyperdata


class HyperDen:
    """Use as a context manager. A revision ID is local to this SQLite file."""
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS snapshots(
          rev INTEGER PRIMARY KEY, label TEXT NOT NULL, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS faces(
          rev INTEGER REFERENCES snapshots(rev), arrow TEXT, cell TEXT, face TEXT,
          PRIMARY KEY(rev, arrow, cell));
        CREATE INDEX IF NOT EXISTS by_face ON faces(rev, arrow, face, cell);
        """)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.db.close()

    def save(self, data, label):
        body = data.to_json()
        snapshot = Hyperdata.from_json(body)
        with self.db:
            rev = self.db.execute(
                "INSERT INTO snapshots(label,body) VALUES (?,?)", (label, body)
            ).lastrowid
            self.db.executemany("INSERT INTO faces VALUES (?,?,?,?)",
                                ((rev, a, c, f) for (a, c), f
                                 in snapshot.restrictions.items()))
        return rev

    def revisions(self):
        return list(self.db.execute("SELECT rev,label FROM snapshots ORDER BY rev"))

    def load(self, rev):
        row = self.db.execute("SELECT body FROM snapshots WHERE rev=?", (rev,)).fetchone()
        if row is None:
            raise KeyError(rev)
        return Hyperdata.from_json(row[0])

    def comparisons(self, rev, source, target):
        """Specialized lookup for the standard globe_shapes 2-cell convention."""
        if not self.db.execute("SELECT 1 FROM snapshots WHERE rev=?", (rev,)).fetchone():
            raise KeyError(rev)
        rows = self.db.execute("""
            SELECT s.cell FROM faces AS s JOIN faces AS t
              ON t.rev=s.rev AND t.cell=s.cell
            WHERE s.rev=? AND s.arrow='s:1:2' AND s.face=?
              AND t.arrow='t:1:2' AND t.face=? ORDER BY s.cell
        """, (rev, source, target))
        return [c for (c,) in rows]
