"""Run an offline lesson without installing packages or reading credentials."""
import argparse
import importlib
from pathlib import Path
import sys
import tempfile


def main():
    ap = argparse.ArgumentParser(description="Claude Code Harness · 17 个离线实验")
    ap.add_argument("chapter", nargs="?", default="all", help="例如 09、s09 或 all")
    tag = ap.parse_args().chapter
    if tag != "all":
        number = tag.removeprefix("s")
        if not number.isdecimal() or not 1 <= int(number) <= 17:
            ap.error("有效范围是 01 至 17")
        tag = f"s{int(number):02d}"
    root = Path(__file__).resolve().parent
    for folder in sorted(root.glob("s[01][0-9]_*")):
        if tag != "all" and not folder.name.startswith(tag + "_"):
            continue
        module = importlib.import_module(folder.name + ".code")
        print(f"\n—— {folder.name[:3]} · {module.__doc__.split(' · ', 1)[-1]} ——")
        if folder.name.startswith("s16"):
            with tempfile.TemporaryDirectory() as folder:
                module.demo("demo", folder)
                module.demo("resume", folder)
        else:
            module.demo()


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
