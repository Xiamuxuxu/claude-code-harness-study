"""Offline exercises, including the error paths shown in the lessons."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from s01_agent_loop.code import Request, count_docs, run_turns
from s02_tool_use.code import Toolbox, reader
from s03_permission.code import Intent, guarded, verdict
from s04_hooks.code import Envelope, clip
from s05_todo_write.code import Checklist
from s06_subagent.code import Finding, delegate, formats
from s07_skill_loading.code import Handbooks
from s08_context_compact.code import Turn, fit_window
from s09_memory.code import Notebook
from s10_task_system.code import Board
from s11_background_tasks.code import Outbox
from s12_cron_scheduler.code import Daily
from s13_agent_teams.code import Mailroom, Update, integrate
from s14_mcp_plugin.code import ToolBridge, service
from s15_integrated_harness.code import compose, live_decision
from s16_workflow_runtime.code import Ledger, review
from s17_goal_loop.code import checks, inspect_goal, reach


class Experiments(unittest.TestCase):
    def setUp(self):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.file = Path(home.name) / "tmp.db"

    def test_no_request_no_side_effect(self):
        self.assertEqual(run_turns("", lambda *_: "done", self.fail), ("done", []))

    def test_count_follows_tool_result(self):
        for n in range(5):
            with self.subTest(n=n):
                answer, receipts = run_turns("?", count_docs, lambda *a, **k: ["x"]*n)
                self.assertIn(f"共 {n} 份", answer)
                self.assertEqual(len(receipts), 1)

    def test_endless_calls(self):
        with self.assertRaises(RuntimeError):
            run_turns("", lambda *_: Request("next", {}), str, budget=2)

    def test_tool_registration(self):
        tools = Toolbox()
        tools.add("read", reader({"p": "第一行\n第二行"}))
        self.assertEqual(tools.invoke("read", path="p", limit=1), "第一行")
        with self.assertRaises(ValueError):
            tools.add("read", str)
        with self.assertRaises(TypeError):
            tools.invoke("read", bad=1)
        with self.assertRaises(LookupError):
            tools.invoke("undeclared")

    def test_tool_limits(self):
        for value in [True, 0, -1, "2", 51, None]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                reader({"d": "first"})("d", value)

    def test_three_permissions(self):
        item = Intent("change", "a")
        self.assertEqual(verdict(item, {}, {item}), "ask")
        self.assertEqual(verdict(item, {}, {item}, {item}), "allow")
        self.assertEqual(verdict(Intent("change", "b"), {}, {item}, {item}), "deny")

    def test_refusal_never_runs_action(self):
        action = Intent("delete", "a")
        with self.assertRaises(PermissionError):
            guarded(action, self.fail, readable={"a"}, reviewable={action}, confirm=lambda _: False)

    def test_interception(self):
        hooks = Envelope()
        hooks.before.append(lambda name: int(name))
        with self.assertRaises(ValueError):
            hooks.around("blocked", self.fail)
        hooks.after.append(clip(2))
        self.assertEqual(hooks.around("1", lambda: "三四五"), "三四…")

    def test_order(self):
        todo = Checklist(["a", "b"])
        with self.assertRaises(ValueError):
            todo.finish("b")
        for name in ("a", "b"):
            self.assertEqual(list(todo.view().values()).count("进行中"), 1)
            todo.finish(name)
        self.assertIsNone(todo.active)

    def test_evidence_scope(self):
        docs = {"guide": "支持 CSV", "draft": "支持 PDF"}
        result = delegate("格式", docs, ["guide"], formats)
        self.assertEqual(result.summary, "CSV")
        with self.assertRaises(ValueError):
            delegate("格式", docs, ["guide"], lambda *_: Finding("猜测", ("draft",)))

    def test_lazy_loading(self):
        count = []
        shelf = Handbooks()
        shelf.register("style", "写作", lambda: count.append(1) or "简短")
        self.assertEqual(shelf.index(), {"style": "写作"})
        self.assertFalse(count)
        for reload in [False, False, True]:
            self.assertEqual(shelf.open("style", refresh=reload), "简短")
        self.assertEqual(len(count), 2)

    def test_topic_and_time(self):
        one = Notebook(self.file)
        self.assertFalse(one.remember("课", "次数", "1", consent=False))
        one.remember("课", "节奏", "慢", consent=True)
        one.remember("课", "节奏", "快", consent=True)
        one.remember("课", "示例", "2", consent=True, until_day=3)
        two = Notebook(self.file)
        self.assertEqual(two.recall("课", 2), {"节奏": "快", "示例": "2"})
        self.assertEqual(two.recall("课", 3), {"节奏": "快"})
        self.assertFalse(two.recall("另一个主题", 2))
        self.assertEqual(two.forget("课", "节奏"), 1)
        self.assertFalse(one.recall("课", 3))

    def test_compaction_preserves_whole_turns(self):
        history = [Turn(str(i), str(i)*3) for i in range(12)]
        for n in range(22, 106):
            with self.subTest(budget=n):
                context, archive = fit_window("要求", history, n)
                self.assertLessEqual(len(context), n)
                self.assertTrue(context.startswith("要求\n"))
                self.assertTrue(context.endswith(history[-1].text()))
                for turn in history[len(archive):]:
                    self.assertIn(turn.text(), context)
        with self.assertRaises(ValueError):
            fit_window("要求", history, 3)

    def test_only_one_owner(self):
        b = Board(self.file)
        b.add("前置")
        b.add("后续", "前置")
        self.assertFalse(b.take("后续", "编辑"))
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(lambda r: b.take("前置", r), ["甲组", "乙组", "丙组"]))
        self.assertEqual(sum(results), 1)
        self.assertFalse(b.finish("前置", "路过"))
        self.assertTrue(b.finish("前置", ["甲组", "乙组", "丙组"][results.index(True)]))
        self.assertTrue(Board(self.file).take("后续", "编辑"))

    def test_background_states(self):
        gate = Event()
        with ThreadPoolExecutor(max_workers=1) as pool:
            tray = Outbox(pool)
            job = tray.start(gate.wait, 3)
            self.assertEqual(tray.check(job), ("running", None))
            bad = tray.start(int, "x")
            gate.set()
        self.assertEqual(tray.check(job), ("ready", True))
        self.assertEqual(tray.check(bad)[0], "failed")

    def test_clock_and_retry(self):
        daily = Daily(time(9), "摘要")
        for day, hour, expected in [(1,8,False), (1,10,True), (1,11,False), (2,9,True)]:
            self.assertEqual(daily.tick(datetime(2026,1,day,hour)), expected)
        with self.assertRaises(TypeError):
            daily.deliver(lambda: None)
        self.assertEqual(len(daily.waiting), 2)
        self.assertTrue(daily.deliver(lambda *_: None))
        self.assertEqual(len(daily.waiting), 1)

    def test_two_reports(self):
        self.assertTrue(integrate("id")[1])
        self.assertFalse(integrate("id ")[1])
        with self.assertRaises(KeyError):
            Mailroom(["a"]).send("a", Update("b", "", ""))

    def test_discover_before_calls(self):
        box = ToolBridge(service, ["version"])
        with self.assertRaises(PermissionError):
            box.call("version")
        self.assertEqual(box.discover(), ["version"])
        self.assertIn("API v2.1.0", box.call("version"))
        with self.assertRaises(PermissionError):
            box.call("publish")

    def test_wrong_response_id(self):
        with self.assertRaises(ValueError):
            ToolBridge(lambda p: {**service(p), "id": 0}, []).discover()

    def test_integrated_receipts(self):
        ideal = compose()
        self.assertEqual(ideal["missing"], ())
        self.assertEqual(compose(lambda *_: ideal["report"])["missing"], ("先读取资料",))
        with self.assertRaises(PermissionError):
            compose(lambda *_: Request("read_file", {"path": "other.md"}))

    def test_messages_with_injected_transport(self):
        def stub(history):
            if len(history) == 1:
                return {"stop_reason": "tool_use", "content": [
                    {"type": "tool_use", "id": "call1", "name": "read_file",
                     "input": {"path": "weekly.md"}}]}
            receipt = history[-1]["content"][0]
            self.assertEqual(receipt["tool_use_id"], "call1")
            text = "周报摘要\n" + receipt["content"].splitlines()[0]
            return {"stop_reason": "end_turn", "content": [{"type": "text", "text": text}]}
        self.assertEqual(compose(live_decision(stub))["missing"], ())

    def test_bad_model_input(self):
        for bad in ([], [{"type": "tool_use", "name": "write", "input": {}}]):
            with self.assertRaises((PermissionError, ValueError)):
                compose(live_decision(lambda h: {"stop_reason": "tool_use", "content": bad}))

    def test_reuse_by_inputs(self):
        for values, expected in [(["a","b"],3), (["a","b"],0), (["a","b","b"],2)]:
            ledger = Ledger(self.file)
            self.assertEqual(review(ledger, values)["数量"], 2)
            self.assertEqual(ledger.executed, expected)

    def test_failed_operation_not_cached(self):
        ledger = Ledger(self.file)
        with self.assertRaises(ValueError):
            ledger.step("parse", 1, "x", int)
        self.assertEqual(ledger.step("parse", 1, "x", str), "x")
        self.assertEqual(ledger.step("parse", 2, "x", str.upper), "X")

    def test_goal_requires_proof(self):
        for result in [False, None, 1, "true", "false"]:
            self.assertEqual(inspect_goal(["a"], {"a": result}), ("a",))
        result = reach(["有题目", "有答案"], lambda gaps: {"text": "练习"}, checks, attempts=2)
        self.assertEqual(result.missing, ("有答案",))
        self.assertFalse(result.passed)
        self.assertEqual(result.attempts, 2)
