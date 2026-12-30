# taiqi-harness

基于 Git 的多 Agent 协同控制面：一张地图、单一事实来源、规则优先级、取代链、漂移检查，以及文件型任务/评审/教训队列。

[English](./README.md)

## 为什么做这个
- 不同厂商、不同会话的 Agent 不共享记忆，散落在对话里的规矩很快就会漂移。
- 规矩复制到多个目录后各自修改，最终会让 Agent 执行互相矛盾的指令。
- 在单个项目里踩坑得到的通用教训容易滞留在原地，无法回流到其他项目。
- 没有轻量化路由队列时，昂贵的推理模型会被日常杂活消耗掉额度。

## 核心概念
- **地图（`MAP.md`）**：顶层入口，只放指向，串起规则、知识库、项目表和人类拍板边界。
- **登记表（`registry/registry.tsv`）**：所有地图和项目的结构化底表，与 `MAP.md` 自动交叉校验。
- **入场牌（`registry/entry-card-template.md`）**：放在每个项目 `AGENTS.md` 头部，包含 `parent`（指回上级控制面）与 `inbox`（异步单投递入口）。
- **规则优先级**：冲突时按严格顺序裁决：`constitution > call rules > corpus rules`（宪法 > 调用规则 > 语料规则）。
- **取代链与时效**：规矩改版不删原文。旧条目标删除线并注明 `expired, superseded by: <新条目>, <日期>`，AI 只认未过期条目。
- **四类队列单型（`queue/`）**：一单一个 Markdown 文件投进 `queue/open/`：
  - `cheap`：异步杂活，派给低价执行席位。
  - `arch-review`：跨会话方案互审，批复写回 `deliver_to`。
  - `lesson-candidate`：可能跨项目复用的教训候选，等待分流与晋升。
  - `decide`：需统筹方或人类负责人拍板的事项。
- **脚本优先监控**：日常检查由确定性脚本（`tools/dirctl.py`、`tools/queue_watch.py`）完成，只在退出码触发时唤醒 LLM。

## 架构图

```mermaid
flowchart LR
    P["项目 AGENTS.md\n(parent + inbox)"] --> M["MAP.md / AGENTS.md\n(控制面)"]
    M --> R["rules/\n(规则单一正本)"]
    P --> Q["queue/open/\n(cheap | arch-review |\nlesson-candidate | decide)"]
    Q --> W["tools/queue_watch.py\n+ tools/dirctl.py"]
    W -->|"exit 10 / 1\n(唤醒)"| O["统筹方\n(派单 + 亲验)"]
    O -->|"核验实物后"| D["queue/done/"]
```

## 30 秒快速开始
需要 Python 3.9+（纯标准库，零第三方依赖）。

```bash
git clone <your-repo-url> taiqi-harness
cd taiqi-harness
python tools/dirctl.py check
python tools/queue_watch.py scan --strict
python -m unittest discover -s tests -v
```

投递一张异步任务单：

```bash
cp queue/TEMPLATE.md queue/open/20261230-demo-game-check-assets.md
# 填写 frontmatter 与 Acceptance criteria 后重新扫描：
python tools/queue_watch.py scan --strict
```

## 定时任务示例（有事才唤醒 LLM）
退出码 `0` 表示空闲不唤醒；`10` 表示有新单/待验收/超时单；`1` 表示格式错误或检查失败。

```cron
*/15 * * * * cd /path/to/taiqi-harness && git pull --ff-only -q && python3 tools/queue_watch.py scan --strict --json
```

## 设计原则
1. **Markdown 是真相**：TSV 底表、索引和缓存都是可校验、可重建的派生物。
2. **零运行依赖**：`dirctl.py` 与 `queue_watch.py` 仅使用 Python 标准库。
3. **人类守住高价值边界**：方向、登录、实名、付款、发布、删除、不可逆操作必须由人类拍板。
4. **证据闭环**：执行方自报“完成”不算闭环，统筹方亲验实物证据后才移入 `queue/done/`。

## 当前状态
v0.1.0 初始版本，欢迎提 Issue、建议和 PR。

## 许可证
采用 [Apache License 2.0](./LICENSE) 许可。
