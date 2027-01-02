<div align="center">

<img src="assets/logo.svg" width="88" alt="Agent Loop Lab">

# Agent Loop Lab · 17 Claude Code Harness Experiments

[中文](README.md) · [Offline reader](https://github.com/Xiamuxuxu/agent-loop-lab/releases/latest/download/SparkLens.html) · [Python launcher](run.py)

</div>

How can I tell whether an agent actually did the work? These 17 teaching experiments follow a task from the first decision to the final check. Each chapter has an executable example, a diagram and one condition to change. The numbering describes this course and does not claim to map internal source files.

[![Recalling a study preference across sessions](assets/reader.png)](https://github.com/Xiamuxuxu/agent-loop-lab/releases/latest/download/SparkLens.html)

The Chinese reader includes 17 step-by-step scenarios, 17 questions, 26 diagrams and the Python source. Download and open the HTML file locally. Reading and practice require no connection or account.

| Module | Chapter | Entry point |
|---|---|---|
| s01 | [Agent Loop](s01_agent_loop/) | [`run_turns`](s01_agent_loop/code.py#L12) |
| s02 | [Tool Use](s02_tool_use/) | [`Toolbox`](s02_tool_use/code.py#L5) |
| s03 | [Permissions](s03_permission/) | [`verdict`](s03_permission/code.py#L11) |
| s04 | [Hooks](s04_hooks/) | [`around`](s04_hooks/code.py#L6) |
| s05 | [TodoWrite](s05_todo_write/) | [`Checklist`](s05_todo_write/code.py#L2) |
| s06 | [Subagents](s06_subagent/) | [`delegate`](s06_subagent/code.py#L11) |
| s07 | [Skill Loading](s07_skill_loading/) | [`Handbooks`](s07_skill_loading/code.py#L2) |
| s08 | [Context Compaction](s08_context_compact/) | [`fit_window`](s08_context_compact/code.py#L14) |
| s09 | [Memory](s09_memory/) | [`recall`](s09_memory/code.py#L26) |
| s10 | [Task System](s10_task_system/) | [`take`](s10_task_system/code.py#L23) |
| s11 | [Background Tasks](s11_background_tasks/) | [`start`](s11_background_tasks/code.py#L11) |
| s12 | [Cron Scheduler](s12_cron_scheduler/) | [`tick`](s12_cron_scheduler/code.py#L11) |
| s13 | [Agent Teams](s13_agent_teams/) | [`integrate`](s13_agent_teams/code.py#L27) |
| s14 | [MCP Tools](s14_mcp_plugin/) | [`discover`](s14_mcp_plugin/code.py#L20) |
| s15 | [Integrated Harness](s15_integrated_harness/) | [`compose`](s15_integrated_harness/code.py#L40) |
| s16 | [Workflow Runtime](s16_workflow_runtime/) | [`step`](s16_workflow_runtime/code.py#L17) |
| s17 | [Goal Loop](s17_goal_loop/) | [`reach`](s17_goal_loop/code.py#L16) |

## Run the experiments

Use Python 3.10 or newer. The offline labs and tests use only the standard library.

```sh
python3 run.py s09
python3 run.py all
python3 -m unittest discover -s tests
```

The examples use synthetic data. The tests exercise actual queues, persistence and verification. Delegation uses a local function, team roles run in threads and the MCP example handles messages in memory.

Only the optional `python3 s15_integrated_harness/code.py --live` command calls a model. It uses `ANTHROPIC_API_KEY` and `MODEL_ID` from your environment and may incur API charges. Its single read tool has access to one in-memory example report.

To rebuild the HTML reader, install `reader/requirements.txt` in a virtual environment, then run `python reader/build.py`.

[Xiamuxuxu](https://github.com/Xiamuxuxu) · [MIT License](LICENSE)
