<div align="center">

<img src="assets/logo.svg" width="88" alt="光谱">

# 光谱（Spectrum）· 智能体工具调用实验

[下载离线学习页](https://github.com/Xiamuxuxu/spectrum-agent-lab/releases/latest/download/SparkLens.html)　·　[17 章目录](#17-章目录)　·　[运行实验](#运行实验)　·　[English](README.en.md)

</div>

**模型已经说“做完了”，我怎么知道它真的做了？** 从一个查文件的例子开始，我把提出动作、执行工具、保存记录和验证结果分开来看。每一章都可以改一个条件，再对照程序实际给出的结果。

这是我对 Claude Code 工作机制的教学拆解。编号用于安排学习顺序，s15 把前面学过的机制接到同一次任务里。所有实验均为教学实现，不代表官方内部结构。

[![第九章，按主题取回学习偏好](assets/reader.png)](https://github.com/Xiamuxuxu/spectrum-agent-lab/releases/latest/download/SparkLens.html)

**不写代码也可以学。** 下载[离线讲义](https://github.com/Xiamuxuxu/spectrum-agent-lab/releases/latest/download/SparkLens.html)（下载文件仍用旧名 `SparkLens.html`），在浏览器中打开。任选一章，先点四个步骤看情景演示，再做一道自测。切到「完整讲义」可以看原理图和动手实验，选择「Python 源码」能直接定位关键实现。阅读器内含 17 个演示、17 道自测和 26 张原理图，离线可用。答对的章节会在浏览器允许时保存在本地。

## 我最想弄明白的四个问题

- **压缩了对话，为什么还要记忆？**　对照 [s08](s08_context_compact/) 和 [s09](s09_memory/)。今天只讲一个例句，和以后每次只讲一个例句，保存方式不同。
- **子 Agent 和后台任务是不是一回事？**　[s06](s06_subagent/) 决定谁负责调查，[s11](s11_background_tasks/) 决定要不要等结果。
- **做了一半，明天能接着做吗？**　[s10](s10_task_system/) 记录谁在做什么，[s16](s16_workflow_runtime/) 保存哪些步骤的结果能复用。
- **模型停了，如何验收？**　从 [s01](s01_agent_loop/) 的循环结束条件，走到 [s17](s17_goal_loop/) 的证据检查。

## 17 章目录

### 执行与权限

| 讲义 | 从一个问题开始 | Python 实验 |
|---|---|---|
| [s01 Agent 主循环](s01_agent_loop/) | 模型能写出命令，为什么还要一个循环？ | [`run_turns`](s01_agent_loop/code.py#L12) |
| [s02 工具系统](s02_tool_use/) | 一个工具和一个普通接口有什么区别？ | [`Toolbox`](s02_tool_use/code.py#L5) |
| [s03 权限系统](s03_permission/) | 我只让它看一眼，它能顺手删掉文件吗？ | [`verdict`](s03_permission/code.py#L11) |
| [s04 钩子系统](s04_hooks/) | 怎么保证每次调用都留下一条记录？ | [`around`](s04_hooks/code.py#L6) |

### 规划与上下文

| 讲义 | 从一个问题开始 | Python 实验 |
|---|---|---|
| [s05 任务规划](s05_todo_write/) | 为什么要让用户看见当前进行到哪一步？ | [`Checklist`](s05_todo_write/code.py#L2) |
| [s06 子 Agent](s06_subagent/) | 叫一个子 Agent 来查资料，主会话还要读完所有资料吗？ | [`delegate`](s06_subagent/code.py#L11) |
| [s07 技能加载](s07_skill_loading/) | 每轮都带上所有操作手册，会浪费多少上下文？ | [`Handbooks`](s07_skill_loading/code.py#L2) |
| [s08 上下文压缩](s08_context_compact/) | 多次压缩之后，怎么避免把硬性要求弄丢？ | [`fit_window`](s08_context_compact/code.py#L14) |
| [s09 记忆系统](s09_memory/) | 已经有上下文压缩，为什么还要记忆？ | [`recall`](s09_memory/code.py#L26) |

### 任务与协作

| 讲义 | 从一个问题开始 | Python 实验 |
|---|---|---|
| [s10 任务系统](s10_task_system/) | 为什么一项任务写在待办里，却没人能领？ | [`take`](s10_task_system/code.py#L23) |
| [s11 后台任务](s11_background_tasks/) | 后台任务一定要大模型参与吗？ | [`start`](s11_background_tasks/code.py#L11) |
| [s12 定时调度](s12_cron_scheduler/) | 保存一条每天九点的规则，到点就会自己执行吗？ | [`tick`](s12_cron_scheduler/code.py#L11) |
| [s13 Agent 团队](s13_agent_teams/) | 几个 Agent 一起做事，怎么发现它们对同一个词理解不一致？ | [`integrate`](s13_agent_teams/code.py#L27) |
| [s14 MCP 插件](s14_mcp_plugin/) | 工具、API 和 MCP，分别管哪一件事？ | [`discover`](s14_mcp_plugin/code.py#L20) |

### 集成与验收

| 讲义 | 从一个问题开始 | Python 实验 |
|---|---|---|
| [s15 集成 Harness](s15_integrated_harness/) | 把模块接起来之后，哪一步最容易被忽略？ | [`compose`](s15_integrated_harness/code.py#L40) |
| [s16 工作流运行时](s16_workflow_runtime/) | 一个流程中断了，从头来会不会把工作做两次？ | [`step`](s16_workflow_runtime/code.py#L17) |
| [s17 目标闭环](s17_goal_loop/) | 模型说完成了，谁负责检查真的做完了？ | [`reach`](s17_goal_loop/code.py#L16) |

## 运行实验

用 Python 3.10 或更新版本在仓库根目录运行。离线实验只用标准库，无需安装依赖、设置密钥或启动服务器。

```sh
python3 run.py s09
python3 run.py all
python3 -m unittest discover -s tests
```

**看一次真正的恢复。** 直接运行下方两条命令，s16 把步骤结果保存在 `s16_workflow_runtime/.runtime/`。第一次在空目录中运行会计算三次，第二次输出三条 `status=cached`，新计算为零。`run.py s16` 则在临时目录里连续演示这两次运行。

```sh
python3 s16_workflow_runtime/code.py demo
python3 s16_workflow_runtime/code.py resume
```

**分清演示与真实执行。** 阅读器按预设情景展示步骤。Python 实验使用合成资料，实际运行文件匹配、线程队列、数据库读写和验收逻辑。s06 用本地函数演示委派，s13 用线程演示协作，s14 用内存消息演示 MCP 工具发现与调用。

**可选联网实验。** 只有 `python3 s15_integrated_harness/code.py --live` 会请求真实模型，可能产生费用。先在本机环境中设置 `ANTHROPIC_API_KEY` 和 `MODEL_ID`。程序仅向模型提供内置练习内容及其工具结果，读取工具只能访问内存里的练习周报。请不要把密钥写入仓库。

## 构建单文件阅读器

下列依赖仅用于把讲义和代码排版成可离线打开的 HTML。生成的文件为 `光谱.html`。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r reader/requirements.txt
python reader/build.py
```

[Xiamuxuxu](https://github.com/Xiamuxuxu) · [MIT License](LICENSE)
