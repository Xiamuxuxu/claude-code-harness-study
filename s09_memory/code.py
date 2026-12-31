"""09 · 用本地数据库模拟两个会话按主题交接学习偏好。"""
from contextlib import closing
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory


class Notebook:
    def __init__(self, file):
        self.file = file
        with closing(sqlite3.connect(file)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS preferences (
                topic TEXT, item TEXT, note TEXT, until_day INTEGER,
                PRIMARY KEY (topic, item))""")

    def remember(self, topic, item, note, *, consent, until_day=None):
        if consent is not True:
            return False
        if not all(value.strip() for value in (topic, item, note)):
            raise ValueError("主题、偏好和内容都要有值")
        with closing(sqlite3.connect(self.file)) as db, db:
            db.execute("INSERT OR REPLACE INTO preferences VALUES (?,?,?,?)",
                       (topic, item, note, until_day))
        return True

    def recall(self, topic, day, limit=3):
        if not 1 <= limit <= 10:
            raise ValueError("一次只取 1 至 10 条")
        with closing(sqlite3.connect(self.file)) as db:
            rows = db.execute("""SELECT item,note FROM preferences
                WHERE topic=? AND (until_day IS NULL OR until_day>?)
                ORDER BY rowid DESC LIMIT ?""", (topic, day, limit))
            return dict(rows)

    def forget(self, topic, item):
        with closing(sqlite3.connect(self.file)) as db, db:
            cur = db.execute("DELETE FROM preferences WHERE topic=? AND item=?", (topic, item))
            return cur.rowcount


def demo():
    with TemporaryDirectory() as root:
        path = Path(root) / "study.db"
        first = Notebook(path)
        first.remember("英语", "节奏", "每次一个例句", consent=True)
        first.remember("英语", "时间", "只有五分钟", consent=True, until_day=2)
        print("第一天", first.recall("英语", 1))
        second = Notebook(path)
        print("第二天新会话", second.recall("英语", 2))
        print("切换话题", second.recall("摄影", 2))


if __name__ == "__main__":
    demo()
