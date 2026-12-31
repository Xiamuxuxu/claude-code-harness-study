"""13 · 角色通过独立信箱交接结果，汇总时检查来源。"""
from dataclasses import dataclass
from queue import Queue
from concurrent.futures import ThreadPoolExecutor


@dataclass(frozen=True)
class Update:
    role: str
    subject: str
    body: str


class Mailroom:
    def __init__(self, roles):
        self.inboxes = {role: Queue() for role in roles}

    def send(self, recipient, message):
        if message.role not in self.inboxes:
            raise KeyError(message.role)
        self.inboxes[recipient].put(message)

    def receive(self, role, timeout=3):
        return self.inboxes[role].get(timeout=timeout)


def integrate(field):
    post = Mailroom(["接口", "页面", "验收"])

    def api():
        spec = Update("接口", "搜索字段", field)
        post.send("页面", spec)
        post.send("验收", spec)

    def screen():
        spec = post.receive("页面")
        post.send("验收", Update("页面", spec.subject, spec.body.strip()))

    with ThreadPoolExecutor(max_workers=2) as pool:
        workers = [pool.submit(fn) for fn in (screen, api)]
        for future in workers:
            future.result()
    reports = [post.receive("验收") for _ in workers]
    fields = {item.role: item.body for item in reports}
    return fields, bool(field.strip()) and fields["接口"] == fields["页面"]


def demo():
    for field in ["keyword", "keyword "]:
        print("收到两份结果，一致性检查", integrate(field))


if __name__ == "__main__":
    demo()
