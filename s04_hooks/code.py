"""04 · 在动作外面统一处理检查、记录、展示。"""
class Envelope:
    def __init__(self):
        self.before, self.after = [], []

    def around(self, name, operation):
        for check in self.before:
            check(name)  # 抛出异常就中止，不触碰工具
        value = operation()
        for transform in self.after:
            value = transform(name, value)
        return value


def clip(size):
    if size < 1:
        raise ValueError("需要正数上限")

    def shorten(name, text):
        return text if len(text) <= size else text[:size] + "…"
    return shorten


def demo():
    events = []
    events_and_limits = Envelope()
    events_and_limits.before.append(events.append)
    events_and_limits.after.append(clip(7))
    result = events_and_limits.around("read_file", lambda: "今天先练习一个例句，再做听力。")
    print("调用记录", events)
    print("显示内容", result)


if __name__ == "__main__":
    demo()
