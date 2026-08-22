# 从数学语义到 Engine Gen-1：演进导航图

- **文档编号：** FS-MSC-GEN1-000
- **版本：** 1.0-public-review
- **状态：** Research Navigation / NON_NORMATIVE / PUBLIC_REVIEW
- **作者：** 高桂兰
- 创建时间：2026-08-23 04:42
- 最后更新时间：2026-08-23 05:05
- 时区：北京时间（UTC+8）
- **公开审阅稿整理日期：** 2026-08-23
- **历史档案锚点：** QPP Wiki `7a58ccec57e37ed88150384ebf5e9fec56c5a607`
- **Engine Wiki 证据锚点：** `a4886355d4fef18c502c0e7ccf71a12b9b8c9296`
- **实现证据锚点：** Full Spectrum Engine `v1.5.0`
- **固定提交：** `ab9939b2aaf2a921b6ae6e7a6af5d34cd07af424`

> 本文只提供阅读路线和证据分层，不证明历史数学主张，不替代 Engine 代码、测试、Release note，也不把规划、对话或架构图升级为当前能力。

---

## 0. 一页结论

Full Spectrum 从数学材料走到 Engine Gen-1，并不是一条“公式直接变成代码”的直线，而是三条记录在固定版本处汇合：

```text
历史数学与 RG 材料
  提供问题、对象和候选解释
              ↓
QPP 知识地图、差距分析、需求与路线图
  负责拆层、筛选、否定和确定工程优先级
              ↓
Engine v0.3.0-alpha → v1.5.0
  从可运行骨架逐步收敛为可测试、可审计、可回放的有限工程表面
              ↓
v1.5.0 固定代码与测试
  裁定 IMPLEMENTED / VERIFIED / PARTIAL / NOT_IMPLEMENTED
```

因此，本文采用一个不可倒置的证据顺序：

```text
固定 Tag / commit
  > 代码、Schema、测试
  > Release evidence
  > 架构决议、规划与评审
  > 历史理论材料与 AI 对话
```

历史材料可以回答“这个想法从哪里来”，不能单独回答“现在是否实现”。

---

## 1. 按问题进入

| 你想回答的问题 | 首选入口 | 不应得出的结论 |
|---|---|---|
| 数学对象最早如何形成 | RG v0.1-v0.9 两轮迭代 | 原文写有代码或“完成”就等于当前实现 |
| 连续场、RG、路径积分为何出现 | RG v1.0-v2.6/v∞ 历史理论线 | Engine 已是连续场求解器或预测系统 |
| 为什么没有照搬全部理论 | QPP 13、14、15 | 未被选入 Gen-1 就等于理论被否定 |
| Engine、Protocol、Knowledge、Observer 如何分工 | QPP 18、23 | 架构设计等于跨仓库能力全部完成 |
| Engine 从哪里开始、各阶段增加了什么 | Engine Wiki v0.3-v1.5 逐版记录 | Wiki 中的计划状态等于后来自动完成 |
| Engine 为什么按该顺序推进 | QPP 22、25、Engine 总蓝图 | 路线图中的 MUST 等于已经实现 |
| `v1.5.0` 到底实现了什么 | 配套编译规范附录 B、固定代码和测试 | Pre-release 等于生产完备 |
| 哪些内容明确没有实现 | 配套编译规范 5.10、10.4、附录 B | 历史中存在概念就等于运行时存在对象 |

配套正文：[数学语义到 Engine Gen-1 的编译说明](mathematical-semantics-to-engine-gen1-compilation.zh-CN.md)

---

## 2. 演进主线

### 2.1 第一轮 v0.1-v0.4：从度量到可证伪和干预

这一阶段依次提出 FSHI、文明状态与动力学、Python 仿真、L0 最小证伪、漂移、归因、干预、干预治理、相空间与现实校准。它形成了后续 Gen-1 中 `CivilizationState`、FSHI、离散变化、drift 和有限约束的历史语义来源。

边界是：早期文本中的公式、示例代码和“可运行”表述只能证明当时的探索，不证明它们以相同形式进入了 Engine `v1.5.0`。

### 2.2 第一轮 v0.5-v0.9/FSF：从状态变化到治理系统自身

这一阶段把讨论扩展到相域、控制、目标治理、元治理、治理系统存在论和统一形式系统 FSF。它使问题从“系统如何变化”转向“谁定义目标、规则如何约束自身、何处必须停止自动判断”。

这些问题后来影响了 Regime、约束、UNKNOWN、人类复核和“评价不等于行动”的工程边界，但二者不是数学等价关系。

### 2.3 第二轮 v0.3.2-v0.9：补足一致性、关系与自指

第二轮增加锚点一致性、约束几何、干预合法性、相域竞争、连接动力学、连接场、连接可容许性、规则自指、递归生成机和统计物理雏形。

这批材料是 `AuthorityMatrix`、relationship refs、validator、受限 UNKNOWN 等对象的解释来源之一；连续连接场、自指形式系统和统计物理模型本身没有进入 Gen-1。

### 2.4 v1.0-v2.6/v∞：连续场与 RG 的理论上界

历史理论线继续提出连续场、鞍点、RG 流、相图、分离曲线、普适类、现实校准、预测引擎、实时接入、分岔和可视化。它扩展了研究问题，也产生了明显强于当前工程事实的能力表述。

在本次终审中，这条线的主要作用是建立 `NOT_IMPLEMENTED` 上界：`rho(x,t)`、`K(x,y,t)`、作用量、配分函数、路径积分、连续 N 主体动力学和全球预测系统均不能从 `v1.5.0` 代码中得到证明。

### 2.5 QPP 13/14/15：从素材扩张转向工程筛选

QPP 13 建立六线知识地图，QPP 14 对照蓝图与仓库事实，QPP 15 把数学素材拆成候选工程对象。这里出现了关键方法变化：先区分理论、规范、架构、实现和证据，再决定哪些语义值得进入代码。

### 2.6 QPP 18/22/23/25：确定所有权与版本顺序

QPP 18 和 23 收敛 Engine、Protocol、Knowledge、Observer 等边界；QPP 22 确立先可运行、可复现、可解释和边界清晰；QPP 25 则记录 v1.1 至后续版本的主体、I/O、Profile、Replay、Audit 和企业试点顺序。

这些材料是可审计的规划与决策记录。它们必须与后来的固定 Tag 交叉阅读，既不能被改写为“当时已经完成”，也不能因为当时标为规划而否定后续 Release。

Engine 总蓝图进一步定义了第一代引擎的小内核、确定性、Evidence、UNKNOWN、Replay、现实动作分离和代际停止规则。它形成时记录的“最新公开 Tag 为 v1.4、v1.5 为开发候选”是当时状态快照，已被后续 `v1.5.0` 固定 Tag/Release 更新；本稿引用其防漂移原则，不沿用其旧状态值。

### 2.7 Engine v0.3-v0.8：从初始骨架到公开 Beta

Engine 软件项目不是从 v1.0 才开始。Engine Wiki 的 `v0.3 技术实现文档` 把 v0.3 明确定义为“全频谱协议可运行引擎的初始骨架包”。该版本建立 8 模块、22 个 Python 源文件和实验 A-H，首次把 `CivilizationState`、FSHI、ESS、L0、Guardian、Validator、Awareness Bomb、Runestone、安全制动和因果链报告连成可运行链路；`v0.3.1-alpha` 随后加入固定 seed 和 golden samples，强化确定性。

| 版本节点 | 主要工程变化 | 证据边界 |
|---|---|---|
| v0.3.0/0.3.1-alpha | 初始可运行骨架、核心状态与推演链、P0 修复、确定性仿真 | 有固定 Tag、代码、实验和早期测试；仍是实验级验证 |
| v0.4.0-alpha | `MetricAdapter`、电商客服适配器和行业指标映射 | Adapter 扩展不等于通用行业能力 |
| v0.5.0-alpha | FastAPI 薄封装、显式 Adapter 注册和结构化错误合同 | 版本 Wiki 含设计/评审状态，完成情况以固定 Tag 代码为准 |
| v0.6.0-alpha | SQLite 本地持久化、审计查询和保留策略 | 本地审计库，不是跨组织审计网络 |
| v0.7.0-alpha | 物流适配器、四个主 CASE、RiskVector 方案 B | 行业 CASE 扩展，Core 保持零侵入约束 |
| v0.7.2-alpha | 版本、告警、交接和发布质量清理 | 不新增协议层或四层递归能力 |
| v0.8.0-beta | 首个公开 Beta，收口为 runnable / reproducible / explainable / bounded | 公开可运行不等于稳定生产合同 |

这条早期软件线非常重要：Gen-1 中的 State、FSHI、ESS、Runestone 和确定性要求不是在 v1.0 突然出现，而是从 v0.3 的骨架开始，经 Adapter、API、持久化、行业 CASE 和公开发布纪律逐步收敛。

### 2.8 Engine v1.0.0-v1.5.0：稳定合同与治理证据面形成

| 版本节点 | 固定版本承担的主要边界 | 证据身份 |
|---|---|---|
| v1.0.0 | 经 v0.9 硬化后封板本地优先稳定合同 | Release/Tag |
| v1.1.0 | Subject Declaration baseline | Release/Tag |
| v1.2.0 | Observer I/O Envelope 与证据引用 | Release/Tag |
| v1.3.0 | Profile-driven observer 与受限 UNKNOWN | Release/Tag |
| v1.4.0 | Replay、Audit 和追加事件强化 | Release/Tag |
| v1.5.0 | 受控企业试点候选与 Human Review | Verified Pre-release |

在 `v1.5.0`，可核验表面包括 `CivilizationState`、FSHI、`RiskVector`、`Runestone`、`EvaluationEvent`、Audit、Replay 和 Human Review。它们共同构成一个有限、离散、证据绑定的治理评价基底，而不是历史理论全集。

### 2.9 锚点之后：v1.5.1 候选补丁轨道

最新 Engine Wiki 已记录 `v1.5.0 -> v1.5.1` 的持久化兼容修复、时间戳行为修复和试点加固 QA。该记录有明确的修复提交前缀和测试结论，但截至 2026-08-23 的 Gitee 代码远端：

- `main` 仍指向 `v1.5.0` 对应代码；
- 只有 `v1.5.0` Tag，没有 `v1.5.1` Tag；
- Wiki 验收文档同时保留大量未填写项，并明确写有 `PILOT-READY = PENDING`；
- Wiki 引用的 `e7de58e`、`e9c5d79`、`fd39a84` 未出现在当前可核验的 Gitee 远端对象中。

因此本文将其登记为 `VERIFIED_CANDIDATE_RECORD / NOT_RELEASED / EVIDENCE_INCOMPLETE`。它说明 `v1.5.0` 之后确有补丁活动，但不能替代本文的 `v1.5.0` 固定实现锚点。

---

## 3. 三类容易混淆的“同名版本”

1. RG 历史材料中的 v1.x/v2.x，是理论文本迭代编号。
2. QPP 中的版本，是知识地图、需求、评审或路线图版本。
3. Engine `v0.3.0-alpha-v1.5.0`，是软件仓库从初始骨架到企业试点候选的固定 Tag 和 Release。

三者不能只凭版本数字建立对应关系。任何“已实现”结论必须同时给出仓库、Tag/commit、代码对象和测试证据。

---

## 4. 从历史对象到 Gen-1 的最短映射

| 历史对象或问题 | Gen-1 中保留的有限语义 | `v1.5.0` 判断 |
|---|---|---|
| `S(t)` | `CivilizationState` 三维治理坐标 | M2 |
| FSHI | 配置化、确定性测量 | M2 |
| `dS/dt` | ESS 离散 `dS` 更新 | M1/M2 |
| drift | 报告和差异语义 | M1 |
| 关系/连接 | Authority/relationship refs | M1/M2 |
| `Phi` | feasible set、projection、validator | 有限约束 M2；理论等价 M1 |
| `Psi` | evidence sufficiency/review boundary 的解释 | M1 |
| 不可判定区 | 明确缺证据分支中的 `UNKNOWN` | 受限 M2 |
| Regime/Transition | 风险分类和离散状态变化 | M1/M2 |
| `rho`、`K`、作用量、`Z` | 无运行时对象 | `NOT_IMPLEMENTED` |

详细裁定以配套编译规范附录 B 为准。

---

## 5. 公开档案入口

- [数学语义与 Engine Gen-1 编译证据档案](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88)
- [既有 QPP 13/14/15/18/22/23/25 索引](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/01_%E6%97%A2%E6%9C%89QPP%E5%85%AC%E5%BC%80%E8%AE%B0%E5%BD%95%E7%B4%A2%E5%BC%95)
- [RG v0.1-v0.9 两轮早期迭代](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/03_RG%E5%8E%86%E5%8F%B2%E7%89%88%E6%9C%AC%E5%8E%9F%E6%96%87/00_v0.1-v0.9%E6%97%A9%E6%9C%9F%E8%BF%AD%E4%BB%A3)
- [RG v1.0-v2.6/v∞ 历史版本原文](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/03_RG%E5%8E%86%E5%8F%B2%E7%89%88%E6%9C%AC%E5%8E%9F%E6%96%87)
- [AI 辅助与原始工作记录](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/90_AI%E8%BE%85%E5%8A%A9%E4%B8%8E%E5%8E%9F%E5%A7%8B%E5%B7%A5%E4%BD%9C%E8%AE%B0%E5%BD%95)
- [来源清单与 SHA-256](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/99_%E6%9D%A5%E6%BA%90%E6%B8%85%E5%8D%95%E4%B8%8ESHA256)
- [Engine v0.3 技术实现文档（固定原文）](https://gitee.com/full-spectrum/full-spectrum-engine.wiki/raw/a4886355d4fef18c502c0e7ccf71a12b9b8c9296/v0.3%E7%89%88%E6%9C%AC/%E6%8A%80%E6%9C%AF%E5%AE%9E%E7%8E%B0%E6%96%87%E6%A1%A3.md)
- [Engine 项目总蓝图、版本演进与研发防漂移基线（固定原文）](https://gitee.com/full-spectrum/full-spectrum-engine.wiki/raw/a4886355d4fef18c502c0e7ccf71a12b9b8c9296/%E6%80%BB%E8%93%9D%E5%9B%BE%E3%80%81%E7%89%88%E6%9C%AC%E6%BC%94%E8%BF%9B%E4%B8%8E%E7%A0%94%E5%8F%91%E9%98%B2%E6%BC%82%E7%A7%BB%E5%9F%BA%E7%BA%BF.md)
- [Engine v1.5.0 固定 Tag](https://github.com/full-spectrum-lab/full-spectrum-engine/tree/v1.5.0)
- [Engine v1.5.0 固定提交](https://github.com/full-spectrum-lab/full-spectrum-engine/tree/ab9939b2aaf2a921b6ae6e7a6af5d34cd07af424)
- [Engine v1.5.0 Release](https://github.com/full-spectrum-lab/full-spectrum-engine/releases/tag/v1.5.0)

---

## 6. 终点不是理论兑现，而是证据分级

这条演进链最重要的成果不是证明所有历史理论都正确，而是建立了一个能主动拒绝夸大主张的判定方法：

- M0：只有概念名；
- M1：存在工程解释；
- M2：存在固定代码、合同和测试；
- M3：数学原生对象被直接实现并得到相应验证。

`v1.5.0` 的价值在于形成了若干 M2 工程表面，并明确保留大量 M0/M1 与 `NOT_IMPLEMENTED`。这使历史想象、工程计划和运行事实可以同时保留，而不必相互冒充。

---

## 证据状态

```ini
DOCUMENT_STATUS = PUBLIC_RESEARCH_NOTE
NON_NORMATIVE = YES
IMPLEMENTATION_AUTHORITY = NO
QPP_ARCHIVE_BASELINE = 7a58ccec57e37ed88150384ebf5e9fec56c5a607
ENGINE_WIKI_BASELINE = a4886355d4fef18c502c0e7ccf71a12b9b8c9296
ENGINE_RELEASE_TAGS_VALIDATED = 14_OF_14_V0.3.0_ALPHA_THROUGH_V1.5.0
ENGINE_WIKI_GIT_CONTENT = VERIFIED
ENGINE_WIKI_FIXED_RAW_LINKS = 2_OF_2_HTTP_200
V1_5_1_STATUS = VERIFIED_CANDIDATE_RECORD_NOT_RELEASED_EVIDENCE_INCOMPLETE
ENGINE_TAG = v1.5.0
ENGINE_COMMIT = ab9939b2aaf2a921b6ae6e7a6af5d34cd07af424
```
