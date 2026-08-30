# 当前活动任务 (TASK.md)

## Current Task & Objective (任务名称与核心目标)
* **任务名称**：落实阶段工程标准命名规范 `S{x}_{阶段项目名称}` 并完成 S1 重构
* **核心目标**：按照用户明确要求，禁止使用 `src_S1` 形式，将阶段工程全面统一为 `S{x}_{阶段项目名称}`（如 `S1_minimal_core/`），主线统一为 `S/`，并在 PCMP 协议、ADR (DEC-004) 及全套文档中固化此命名规则。

---

## Why & Scope (必要性与范围)

### Why (必要性)
增强分阶段工程的语义直观性与可读性，使阶段目标一目了然。

### Scope Included (包含范围)
1. 将 `src_S1/` 重命名为 `S1_minimal_core/`；
2. 将 `docs/S1/` 重命名为 `docs/S1_minimal_core/`；
3. 将 `src_S/` 重命名为 `S/`；
4. 更新 `PROJECT_CONTEXT_ZH.md`、`PROJECT_CONTEXT.md`、`ai/DECISIONS.md` (DEC-004)、`docs/roadmap_s1_sx.md` 及全套 S1 阶段文档；
5. 运行 `pytest S1_minimal_core/tests` 验证重命名后测试 100% 通过。

---

## Acceptance Criteria (验收标准)
- [x] 1. `src_S1/` 目录已成功重构为 `S1_minimal_core/`；
- [x] 2. `docs/S1_minimal_core/` 文档路径已对齐；
- [x] 3. `S/` 主线目录已规范命名；
- [x] 4. DEC-004 登记完成，PCMP 协议明确禁止使用 `src_S1` 格式；
- [x] 5. `pytest S1_minimal_core/tests` **10/10 测试通过**。

---

## Current Progress & Blocker (当前进度与阻塞项)
* **当前进度**：100% 完成
* **阻塞项**：无

---

## Immediate Next Action (下一步即时动作)
* 待人类发出指令开启 Phase S2 (`S2_environments`)。
