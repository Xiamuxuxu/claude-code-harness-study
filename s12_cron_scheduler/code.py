"""12 · 只处理每日固定时间，演示一条调度规则和重复轮询。"""
from datetime import datetime, time


class Daily:
    def __init__(self, at, message):
        self.at, self.message = at, message
        self.last_date = None
        self.waiting = []

    def tick(self, now):
        today = now.date()
        if self.last_date is not None and today <= self.last_date:
            return False
        if now.time() < self.at:
            return False
        self.waiting.append((today.isoformat(), self.message))
        self.last_date = today
        return True

    def deliver(self, operation):
        if not self.waiting:
            return False
        day, message = self.waiting[0]
        operation(day, message)  # 出错时保留队首，便于重试
        self.waiting.pop(0)
        return True


def demo():
    job = Daily(time(9), "整理昨日反馈")
    for stamp in ("08:59", "09:00", "09:01"):
        now = datetime.fromisoformat("2026-06-10T" + stamp)
        print(stamp, "新增任务" if job.tick(now) else "无新增任务")
    job.deliver(lambda day, msg: print("执行", day, msg))


if __name__ == "__main__":
    demo()
