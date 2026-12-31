"""06 · 子会话收到选定材料，只向主会话交回带出处的结论。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    summary: str
    references: tuple[str, ...]


def delegate(question, sources, allowed, worker):
    brief = tuple((key, sources[key]) for key in allowed)
    result = worker(question, brief)
    if not isinstance(result, Finding) or not result.references:
        raise ValueError("缺少可检查的出处")
    if not set(result.references) <= {name for name, _ in brief}:
        raise ValueError("引用了没有分发的资料")
    return result


def formats(question, brief):
    seen = [(name, line.removeprefix("支持 ")) for name, text in brief
            for line in text.splitlines() if line.startswith("支持 ")]
    return Finding("、".join(dict.fromkeys(fmt for _, fmt in seen)),
                   tuple(dict.fromkeys(name for name, _ in seen)))


def demo():
    documents = {"手册": "导入\n支持 CSV\n支持 TXT", "私有草稿": "不参与本次调查"}
    result = delegate("已支持哪些格式？", documents, ["手册"], formats)
    print("调查结论", result.summary)
    print("证据位置", result.references)


if __name__ == "__main__":
    demo()
