# 当前活动任务 (TASK.md)

## Current Task & Objective (任务名称与核心目标)
* **任务名称**：补充原项目 mini-swe-agent 的详细设计说明书
* **核心目标**：在 `docs/mini-swe-agent/` 输出涵盖架构哲学、包分层设计、双模动作解析、异常状态机、进程治理与 SWE-bench 评测体系的详细设计说明书 [detailed_design.md](file:///c:/Night/github.com/Inverstar/swe-agent-learn/docs/mini-swe-agent/detailed_design.md)。

---

## Why & Scope (必要性与范围)

### Why (必要性)
为深度解构原项目 `mini-swe-agent` 提供全方位的底层技术规格说明，与自研分阶段工程（S1~Sx）形成精准映射对照。

### Scope Included (包含范围)
1. 编写 [docs/mini-swe-agent/detailed_design.md](file:///c:/Night/github.com/Inverstar/swe-agent-learn/docs/mini-swe-agent/detailed_design.md)；
2. 梳理双模动作提取、多源上下文递归合并、Docker 动态执行与 SWE-bench 批量并发评测架构；
3. 修正 `.gitignore` 规则以确保 `docs/mini-swe-agent/` 被正常版本控制。

---

## Acceptance Criteria (验收标准)
- [x] 1. `docs/mini-swe-agent/detailed_design.md` 编写完成，内容覆盖 7 大核心章节；
- [x] 2. 文档中的 Mermaid 图表语法合规无误；
- [x] 3. `mini-swe-agent/` 目录 100% 保持只读（0 文件被修改）。

---

## Current Progress & Blocker (当前进度与阻塞项)
* **当前进度**：100% 完成
* **阻塞项**：无

---

## Immediate Next Action (下一步即时动作)
* 待人类发出指令开启 Phase S2 (`S2_environments`)。
