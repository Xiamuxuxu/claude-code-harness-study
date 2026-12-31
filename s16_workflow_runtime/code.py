"""16 · 按阶段、输入和逻辑版本复用已完成步骤。"""
from contextlib import closing
from pathlib import Path
import json
import sqlite3
import sys


class Ledger:
    def __init__(self, file):
        self.file = file
        self.executed = 0
        self.log = []
        with closing(sqlite3.connect(file)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS steps (key TEXT PRIMARY KEY, output TEXT)")

    def step(self, name, version, inputs, calculate):
        key = json.dumps([name, version, inputs], ensure_ascii=False, sort_keys=True,
                         allow_nan=False)
        with closing(sqlite3.connect(self.file)) as db, db:
            found = db.execute("SELECT output FROM steps WHERE key=?", (key,)).fetchone()
            if found is not None:
                self.log.append((name, "cached"))
                return json.loads(found[0])
            output = calculate(inputs)
            encoded = json.dumps(output, ensure_ascii=False, allow_nan=False)
            db.execute("INSERT INTO steps VALUES (?,?)", (key, encoded))
            self.executed += 1
            self.log.append((name, "computed"))
            return json.loads(encoded)


def review(book, lines):
    items = book.step("清理", 1, lines, lambda xs: [x.strip() for x in xs if x.strip()])
    unique = book.step("去重", 1, items, lambda xs: list(dict.fromkeys(xs)))
    return book.step("统计", 1, unique, lambda xs: {"条目": xs, "数量": len(xs)})


def demo(mode="demo", directory=None):
    folder = Path(directory) if directory is not None else Path(__file__).parent / ".runtime"
    if mode not in {"demo", "resume"}:
        raise ValueError("请选择 demo 或 resume")
    folder.mkdir(exist_ok=True)
    path = folder / "journal.db"
    if mode == "resume" and not path.is_file():
        raise FileNotFoundError("请先运行 demo")
    book = Ledger(path)
    print(review(book, [" 格式", "数字", "格式", " "]))
    for name, status in book.log:
        print(name, "status=" + status)
    print("本次新计算", book.executed)


if __name__ == "__main__":
    demo(*sys.argv[1:])
