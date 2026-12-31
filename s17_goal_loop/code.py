"""17 · 用外部验收结果决定是否继续，给返工设置明确上限。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Outcome:
    passed: bool
    missing: tuple[str, ...]
    attempts: int


def inspect_goal(required, evidence):
    return tuple(name for name in required if evidence.get(name) is not True)


def reach(required, revise, verify, attempts=3):
    required = tuple(dict.fromkeys(required))
    if not required or attempts < 1:
        raise ValueError("必须有验收项和正数轮次")
    gaps = required
    for number in range(1, attempts + 1):
        candidate = revise(gaps)
        gaps = inspect_goal(required, verify(candidate))
        if not gaps:
            return Outcome(True, (), number)
    return Outcome(False, gaps, attempts)


def checks(report):
    return {"文件名": report.get("name") == "练习册.txt",
            "有题目": bool(report.get("text", "").strip()),
            "有答案": "答案" in report.get("text", "")}


def demo():
    draft = {}
    def edit(gaps):
        print("待解决", *gaps)
        if not draft:
            draft.update(name="练习册.txt", text="1 + 2 = ?")
        elif "有答案" in gaps:
            draft["text"] += "\n答案 3"
        return draft.copy()
    print(reach(["文件名", "有题目", "有答案"], edit, checks))


if __name__ == "__main__":
    demo()
