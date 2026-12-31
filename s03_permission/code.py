"""03 · 将用户同意的动作和目标放在一个授权单元里。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Intent:
    action: str
    target: str


def verdict(intent, readable, reviewable, granted=()):
    if intent.action == "read" and intent.target in readable:
        return "allow"
    if intent not in reviewable:
        return "deny"
    return "allow" if intent in granted else "ask"


def guarded(intent, method, *, readable, reviewable, confirm):
    status = verdict(intent, readable, reviewable)
    if status == "ask" and confirm(intent) is True:
        status = "allow"
    if status != "allow":
        raise PermissionError(f"未放行 {intent.action} {intent.target}")
    return method(intent.target)


def demo():
    files = {"notes.md": "保留的笔记"}
    request = Intent("delete", "notes.md")
    try:
        guarded(request, files.pop, readable=files, reviewable={request},
                confirm=lambda action: False)
    except PermissionError as exc:
        print(exc)
    print("原件还在", files)


if __name__ == "__main__":
    demo()
