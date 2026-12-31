"""11 · 接受任务、等待结果、交付成果是三个时点。"""
from concurrent.futures import ThreadPoolExecutor
from threading import Event


class Outbox:
    def __init__(self, executor):
        self.executor = executor
        self.jobs = {}

    def start(self, work, *args):
        ticket = len(self.jobs) + 1
        self.jobs[ticket] = self.executor.submit(work, *args)
        return ticket

    def check(self, ticket):
        pending = self.jobs[ticket]
        if not pending.done():
            return "running", None
        if pending.cancelled():
            return "cancelled", None
        try:
            return "ready", pending.result()
        except Exception as error:
            return "failed", str(error)


def demo():
    gate = Event()
    def prepare():
        if not gate.wait(5):
            raise TimeoutError("未收到排版确认")
        return "练习册\n1. 填空题\n2. 选择题"
    with ThreadPoolExecutor(max_workers=1) as executor:
        tray = Outbox(executor)
        ticket = tray.start(prepare)
        print("后台编号", ticket, tray.check(ticket))
        print("主会话写好了标题")
        gate.set()
    print("最终回执", tray.check(ticket))


if __name__ == "__main__":
    demo()
