"""08 · 固定要求和最近一次问答留原文，按完整轮次裁剪。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Turn:
    question: str
    answer: str

    def text(self):
        return f"问 {self.question}\n答 {self.answer}"


def fit_window(rule, history, limit):
    if not rule.strip():
        raise ValueError("需要保留用户要求")
    parts = [rule]
    kept = 0
    for pair in reversed(history):
        candidate = [rule, pair.text(), *parts[1:]]
        if len("\n".join(candidate)) > limit:
            break
        parts = candidate
        kept += 1
    if len(rule) > limit or (history and not kept):
        raise ValueError("窗口容不下要求和最近问答")
    skipped = len(history) - kept
    if skipped:
        note = f"另存 {skipped} 轮"
        if len("\n".join(parts)) + len(note) + 1 <= limit:
            parts.insert(1, note)
    return "\n".join(parts), list(history[:skipped])


def demo():
    conversation = [Turn("复习过去式", "上次的长练习" * 30), Turn("今天学哪个词？", "review")]
    context, archive = fit_window("只讲一个例句", conversation, 50)
    print(context)
    print("移入临时存档的轮数", len(archive))


if __name__ == "__main__":
    demo()
