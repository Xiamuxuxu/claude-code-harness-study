"""05 · 用一个游标保证同一时刻只有一步处于进行中。"""
class Checklist:
    def __init__(self, labels):
        self.labels = tuple(labels)
        if not self.labels or len(set(self.labels)) != len(self.labels):
            raise ValueError("至少给出一步，各步名称不能重复")
        self.cursor = 0

    @property
    def active(self):
        return self.labels[self.cursor] if self.cursor < len(self.labels) else None

    def finish(self, label):
        if self.active is None or self.active != label:
            raise ValueError("只能完成当前一步")
        self.cursor += 1

    def view(self):
        marks = ["已完成", "进行中", "待办"]
        return {label: marks[0 if i < self.cursor else 1 if i == self.cursor else 2]
                for i, label in enumerate(self.labels)}


def demo():
    plan = Checklist(["读三份记录", "合并意见", "核对数字"])
    print(plan.view())
    while plan.active is not None:
        plan.finish(plan.active)
        print(plan.view())


if __name__ == "__main__":
    demo()
