"""01 · 决策函数可以换，工具结果一定要回到下一轮。"""
from dataclasses import dataclass
from fnmatch import fnmatchcase


@dataclass(frozen=True)
class Request:
    tool: str
    args: dict


def run_turns(question, decide, invoke, budget=4):
    """每次只处理一个请求，返回最终文字和完整的证据列表。"""
    receipts = []
    for _ in range(budget):
        proposal = decide(question, tuple(receipts))
        if isinstance(proposal, str):
            return proposal, receipts
        if not isinstance(proposal, Request):
            raise TypeError("决策必须给出工具请求或最终文字")
        outcome = invoke(proposal.tool, **proposal.args)
        receipts.append((proposal, outcome))
    raise RuntimeError("决策次数用完，任务尚未完成")


def count_docs(question, receipts):
    if not receipts:
        return Request("list_docs", {"pattern": "*.md"})
    items = receipts[-1][1]
    return f"共 {len(items)} 份，文件名为 " + "、".join(items)


def demo():
    files = ("README.md", "NOTES.md", "demo.py")
    def lookup(name, pattern):
        if name != "list_docs":
            raise KeyError(name)
        return [p for p in files if fnmatchcase(p, pattern)]
    answer, evidence = run_turns("有几份文档？", count_docs, lookup)
    print("收到工具结果", evidence[0][1])
    print(answer)


if __name__ == "__main__":
    demo()
