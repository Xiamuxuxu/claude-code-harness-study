"""15 · 一个任务经过决策、授权、调用、记录和独立检查。"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import sys

if __package__ in ("", None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from s01_agent_loop.code import Request, run_turns
from s02_tool_use.code import Toolbox, reader
from s03_permission.code import Intent, guarded
from s04_hooks.code import Envelope
from s05_todo_write.code import Checklist
from s07_skill_loading.code import Handbooks
from s08_context_compact.code import Turn, fit_window
from s09_memory.code import Notebook
from s17_goal_loop.code import inspect_goal


def scripted(question, receipts):
    if not receipts:
        return Request("read_file", {"path": "weekly.md"})
    return "周报摘要\n" + receipts[-1][1].splitlines()[0]


def prepare():
    """只使用随课程提供的合成资料。"""
    shelf = Handbooks()
    shelf.register("weekly", "整理周报", lambda: "在第一行写周报摘要，第二行保留原始数字。")
    with TemporaryDirectory() as directory:
        notes = Notebook(Path(directory) / "demo.db")
        notes.remember("周报", "篇幅", "最多两行", consent=True)
        preference = notes.recall("周报", day=1)["篇幅"]
    rule = shelf.open("weekly") + preference
    return fit_window(rule, [Turn("读哪个文件？", "weekly.md")], 120)[0]


def compose(decide=scripted):
    docs = {"weekly.md": "完成 8 次访谈\n已核对原始记录"}
    steps = Checklist(["准备", "整理", "验收"])
    box, hooks, log = Toolbox(), Envelope(), []
    box.add("read_file", reader(docs))
    hooks.before.append(log.append)
    request = prepare()
    steps.finish("准备")

    def invoke(tool, path):
        if tool != "read_file":
            raise PermissionError("只允许读取练习周报")
        def read(target):
            return hooks.around(tool, lambda: box.invoke(tool, path=target))
        return guarded(Intent("read", path), read, readable=docs,
                       reviewable=(), confirm=lambda _: False)

    report, evidence = run_turns(request, decide, invoke)
    steps.finish("整理")
    lines = report.strip().splitlines()
    checks = {
        "先读取资料": bool(evidence),
        "标题": bool(lines) and lines[0] == "周报摘要",
        "篇幅": len(lines) == 2,
        "数字与原文一致": len(lines) == 2 and lines[1] == docs["weekly.md"].splitlines()[0],
    }
    gaps = inspect_goal(checks.keys(), checks)
    if not gaps:
        steps.finish("验收")
    return {"report": report, "missing": gaps, "calls": log, "steps": steps.view()}


def live_decision(post):
    """为单工具场景构造消息。只发固定练习题和周报，无任意路径读取能力。"""
    history = []
    pending = []

    def choose(question, receipts):
        if not history:
            history.append({"role": "user", "content": question + " 请先读文件，再按要求原样抄第一条。"})
        elif pending:
            history.append({"role": "user", "content": [{
                "type": "tool_result", "tool_use_id": pending.pop(), "content": receipts[-1][1],
            }]})
        response = post(history)
        blocks = response["content"]
        history.append({"role": "assistant", "content": blocks})
        calls = [part for part in blocks if part["type"] == "tool_use"]
        if not calls and response.get("stop_reason") == "end_turn":
            return "\n".join(b["text"] for b in blocks if b["type"] == "text")
        if len(calls) != 1 or response.get("stop_reason") != "tool_use":
            raise ValueError("本练习每轮只接受一次完整调用")
        call = calls[0]
        if call["name"] != "read_file" or call["input"] != {"path": "weekly.md"}:
            raise PermissionError("工具请求超出本次练习范围")
        pending.append(call["id"])
        return Request(call["name"], call["input"])
    return choose


def messages_api(history):
    import urllib.request
    key, model = os.getenv("ANTHROPIC_API_KEY"), os.getenv("MODEL_ID")
    if not key or not model:
        raise SystemExit("仅联网模式需要设置 ANTHROPIC_API_KEY 和 MODEL_ID。")
    spec = {"type": "object", "properties": {"path": {"type": "string", "enum": ["weekly.md"]}},
            "required": ["path"], "additionalProperties": False}
    payload = {
        "model": model, "max_tokens": 350, "messages": history,
        "tools": [{"name": "read_file", "description": "读取课程内置周报", "input_schema": spec}],
    }
    req = urllib.request.Request("https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode(),
        headers={"content-type": "application/json", "x-api-key": key,
                 "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=35) as res:
        return json.load(res)


def demo(live=False):
    selected = live_decision(messages_api) if live else scripted
    print(json.dumps(compose(selected), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--live"]):
        raise SystemExit("可选参数 --live 会发起计费调用。默认运行离线练习。")
    demo(live=bool(sys.argv[1:]))
