"""10 · 用前置任务与负责人约束不同执行者怎样接力。"""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3


class Board:
    def __init__(self, file):
        self.file = file
        with closing(sqlite3.connect(file)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                label TEXT PRIMARY KEY, needs TEXT, owner TEXT, done INTEGER DEFAULT 0)""")

    def add(self, label, needs=None):
        with closing(sqlite3.connect(self.file)) as db, db:
            if needs is not None and not db.execute(
                "SELECT 1 FROM jobs WHERE label=?", (needs,)
            ).fetchone():
                raise ValueError("请先建立前置任务")
            db.execute("INSERT INTO jobs(label, needs) VALUES (?,?)", (label, needs))

    def take(self, label, role):
        if not role:
            raise ValueError("缺少负责人")
        with closing(sqlite3.connect(self.file)) as db, db:
            updated = db.execute("""UPDATE jobs SET owner=?
                WHERE label=? AND owner IS NULL AND done=0 AND
                (needs IS NULL OR needs IN (SELECT label FROM jobs WHERE done=1))""",
                (role, label))
            return updated.rowcount == 1

    def finish(self, label, role):
        with closing(sqlite3.connect(self.file)) as db, db:
            updated = db.execute("UPDATE jobs SET done=1 WHERE label=? AND owner=? AND done=0",
                                 (label, role))
            return updated.rowcount == 1


def demo():
    with TemporaryDirectory() as folder:
        file = Path(folder) / "board.db"
        board = Board(file)
        board.add("校对")
        board.add("导出", needs="校对")
        print("可提前导出吗", board.take("导出", "排版"))
        if board.take("校对", "编辑"):
            board.finish("校对", "编辑")
        print("重开后可以导出吗", Board(file).take("导出", "排版"))


if __name__ == "__main__":
    demo()
