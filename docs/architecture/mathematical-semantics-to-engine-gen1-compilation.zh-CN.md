# Full Spectrum Mathematical Semantics → Engine Gen-1 Compilation

## 数学语义到 Engine Gen-1 的编译说明

- **文档编号：** FS-MSC-GEN1-001
- **版本：** 1.0-public-review
- **状态：** Architecture Research Note / NON_NORMATIVE / PUBLIC_REVIEW
- **作者：** 高桂兰
- 创建时间：2026-08-23 04:42
- 最后更新时间：2026-08-23 04:51
- 时区：北京时间（UTC+8）
- **公开审阅稿整理日期：** 2026-08-23
- **实现证据锚点：** Full Spectrum Engine `v1.5.0`
- **固定提交：** `ab9939b2aaf2a921b6ae6e7a6af5d34cd07af424`
- **发布状态：** Enterprise Pilot Candidate / Pre-release / 非生产完备声明
- **历史档案锚点：** QPP Wiki `7a58ccec57e37ed88150384ebf5e9fec56c5a607`
- **Engine Wiki 证据锚点：** `a4886355d4fef18c502c0e7ccf71a12b9b8c9296`

> 本文说明 Full Spectrum 的部分历史数学语义如何经过筛选、离散化和工程收敛，进入 Engine Gen-1 的有限计算表面。本文不是数学证明，不是 Protocol 规范，不是 API 合同，也不把历史理论对象自动升级为当前运行时能力。

---

## 0. 执行摘要

Full Spectrum 的理论材料曾使用状态向量、动力学、关系结构、约束、不可判定区、状态跃迁和连续场等对象描述复杂系统。Engine Gen-1 没有把这些对象逐字翻译为一个“文明连续场求解器”，而是保留其中能够在有限输入上稳定计算、测试、审计和回放的语义，形成第一代本地治理观察计算基底。

该关系可以写为：

$$
\mathfrak M_{\mathrm{FS}}
\xrightarrow{\mathcal C_1}
\mathfrak G_{\mathrm{Gen1}}
$$

其中：

$$
\mathfrak M_{\mathrm{FS}}
=
\{S,\dot S,\nabla,\Phi,\Psi,\mathcal G,\rho,K,\mathcal S,Z\}
$$

而当前可核验的 Gen-1 工程表面主要由以下对象构成：

$$
\mathfrak G_{\mathrm{Gen1}}
=
\{State,Metric,Constraint,Risk,UNKNOWN,Evaluation,
Evidence,Audit,Replay\}
$$

这里的“编译”不是数学等价证明：

$$
\mathrm{Theory}\neq\mathrm{Engine}
$$

更准确的关系是：

> Engine Gen-1 是历史理论中一部分可计算语义的有限、离散、受证据约束的工程投影。

截至固定 Tag `v1.5.0`：

- `State`、FSHI、`RiskVector`、`Runestone`、审计事件和 Replay 已有代码与测试支撑；
- `UNKNOWN` 已在明确的缺证据分支中成为可测试结果，但不能据此声称完整元治理系统已经实现；
- 离散状态更新、有限约束和主体关系对象已经存在，但不等于连续动力学、连接场或 $\Phi/\Psi$ 的数学原生实现；
- $\rho(x,t)$、$K(x,y,t)$、作用量 $\mathcal S[\rho,K]$、配分函数或路径积分 $Z$ 未进入 Gen-1 运行时。

### 0.1 读者速查入口

| 读者 | 建议先读 | 要解决的问题 |
|---|---|---|
| 工程师、审计者 | 附录 B、9、10 | `v1.5.0` 到底有哪些代码、测试和明确边界 |
| 理论研究者 | 2、5.10、10.4、附录 A | 哪些数学语义被离散保留，哪些仍停留在历史研究层 |
| 决策者、产品负责人 | 执行摘要、1、7、12 | Gen-1 能做什么、不能做什么，为什么计算结果不自动产生现实权力 |
| 历史研究者 | 配套演进导航图、附录 A | 原始材料、QPP 收敛过程与固定 Engine 版本如何相互连接 |

配套导航稿为[《从数学语义到 Engine Gen-1：演进导航图》](mathematical-semantics-to-engine-gen1-evolution.zh-CN.md)。导航稿负责指路，本文负责解释编译规则和实现边界；二者都不是规范或生产能力声明。

---

## 1. 文档定位与证据纪律

### 1.1 本文回答什么

本文回答三个问题：

1. 历史数学材料中的对象，进入 Gen-1 后变成了什么；
2. 哪些映射已经达到可计算、可测试的工程状态；
3. 哪些内容仍然只是历史来源、语义解释或未来研究。

### 1.2 本文不回答什么

本文不声明：

- 文明现象与统计物理、场论或重整化群存在已证明的科学等价；
- Engine 已实现连续文明场、路径积分、完整 N 主体连续动力学或临界指数求解；
- Engine 的治理评价等于现实授权、法律判断或业务执行；
- 架构图、历史对话、规划稿或 README 单独足以证明实现完成；
- `v1.5.0` 已达到生产完备、监管认可或跨组织网络成熟状态。

### 1.3 证据优先级

实现声明按以下顺序裁定：

```text
固定 Tag / commit
  > 代码、Schema、测试
  > Release evidence
  > 已批准架构决议
  > 版本规划与需求草案
  > 历史理论材料与对话
```

低层级材料可以解释来源和意图，但不能覆盖高层级工程事实。规划中的 `MUST` 表示当时的要求，不表示后来自动完成；历史文件中的“已实现”也必须重新对照固定 Tag。

### 1.4 论断状态

本文使用以下状态：

| 状态 | 含义 |
|---|---|
| `HISTORICAL_SOURCE` | 历史理论或思想来源 |
| `INTERPRETATION` | 对来源材料的工程解释 |
| `DESIGNED` | 已形成设计，但不能据此声称实现 |
| `PARTIAL` | 只在受限范围内实现或验证 |
| `IMPLEMENTED` | 固定代码树中存在明确实现 |
| `VERIFIED` | 有对应测试与发布证据支持 |
| `NOT_IMPLEMENTED` | 固定代码树中没有该运行时能力 |

---

## 2. 什么是数学语义编译

### 2.1 不是逐公式翻译

历史理论使用连续或抽象对象描述系统：

$$
S(t),\quad \frac{dS}{dt},\quad \nabla,\quad \Phi,\quad \Psi
$$

软件运行时面对的是有限数据、离散步骤、版本化配置和明确 I/O。因此：

$$
\mathrm{Continuous\ Theory}
\neq
\mathrm{Finite\ Runtime}
$$

本文把 Semantic Compilation 定义为：

> 在不宣称数学等价的前提下，将理论对象中可操作、可反驳、可测试的语义，转换为有限数据结构、确定性算法、状态枚举、约束机制和证据工件。

### 2.2 四层编译模型

```text
Layer A：本体语义
  系统里有什么？
  S、关系、约束、未知、状态区间

Layer B：数学语义
  对象如何变化或相互作用？
  dS/dt、Φ、Ψ、ρ、K、S[ρ,K]

Layer C：可计算语义
  当前哪些对象能在有限输入上稳定计算？
  State、Metric、Constraint、Risk、UNKNOWN

Layer D：治理运行时
  如何留下可重建结果？
  Evaluation、RiskVector、Runestone、Evidence、Audit、Replay
```

从 Layer A/B 到 Layer C/D 的转换必须允许信息损失被显式记录。未进入运行时的理论复杂度不能被隐藏在“已经编译”的笼统说法中。

---

## 3. Gen-1 编译原则

### PR-01：语义保留，不承诺形式等价

理论对象进入软件后可以改变表达形式，但不得把原本的边界语义改写为相反结论。`UNKNOWN` 不能被压成默认低风险，`Evaluation` 不能被改写为授权。

### PR-02：离散化必须可见

连续、几何或场论对象若被映射为枚举、阈值、有限向量或离散步骤，文档必须明确写出该降维。不得把离散替代物称为原始数学对象的完整实现。

### PR-03：确定性优先

相同的输入、版本、配置、Profile 和随机种子应产生可比较结果。无法做到字节级重放时，必须声明实际 Replay 等级。

### PR-04：结果必须绑定依据

重要结果不能只剩一个分数：

```text
Result
  -> source versions
  -> reason / matched rule
  -> evidence references
  -> audit event
  -> replay reference
```

### PR-05：证据不足不等于否定

$$
\mathrm{Insufficient\ Evidence}\neq\mathrm{False}
$$

在已定义的分支中，应产生 `UNKNOWN`、限制进一步行动或进入复核，而不是猜测一个确定结论。

### PR-06：计算不自动取得现实权力

$$
\mathrm{Evaluation}
\neq
\mathrm{Authorization}
\neq
\mathrm{Execution}
$$

Engine 输出评价、风险、解释和治理工件。最终现实动作仍由获得授权的人、组织或外部业务系统决定和执行。

### PR-07：实现状态必须可追溯

每个 `IMPLEMENTED/VERIFIED` 论断至少应绑定固定版本、代码或 Schema、测试，以及适用边界。没有这些绑定的内容保持 `INTERPRETATION/DESIGNED`。

---

## 4. Gen-1 核心映射总表

### 4.1 数学保真等级

| 等级 | 名称 | 判定标准 |
|---|---|---|
| M0 | Conceptual | 只保留概念启发，没有稳定语义合同 |
| M1 | Semantic | 保留可解释语义，但没有完整可计算实现 |
| M2 | Discrete Computational | 已离散化，有明确 I/O、代码和测试 |
| M3 | Mathematical Native | 按声明的原始数学形式实现并验证 |

M2 不低于 M3，也不高于 M3；二者回答不同问题。M2 表示工程上可运行，M3 表示数学形式保真。Gen-1 的主要目标是可靠的 M2，而不是用未经验证的 M3 叙事扩大能力声明。

### 4.2 映射摘要

| 理论对象 | Gen-1 对象 | 当前等级 | 当前结论 |
|---|---|---:|---|
| $S(t)$ | `CivilizationState` / Governance State | M2 | `VERIFIED` |
| FSHI | `compute_fshi` / Profile measurement | M2 | `VERIFIED` |
| $dS/dt$ | ESS 中的离散状态更新、Lyapunov 导数输入 | M1/M2 | `PARTIAL` |
| $D(t)$ | 报告中的有限 drift 语义 | M1 | `PARTIAL` |
| $\nabla$ | 主体关系、AuthorityMatrix、relationship refs | M1/M2 | `PARTIAL` |
| $\Phi$ | 有限约束、feasible projection、validation boundary | M1/M2 | `PARTIAL` |
| $\Psi$ | 元边界解释、证据充分性与复核边界 | M1 | `INTERPRETATION` |
| $\mathcal G$ | 受限分支中的 `UNKNOWN` | M2（受限） | `VERIFIED/PARTIAL` |
| Regime | FSHI/risk 的离散状态区间 | M2（分类） | `PARTIAL` |
| Transition | 离散仿真更新和风险变化 | M1/M2 | `PARTIAL` |
| $\rho(x,t)$ | 连续场 | M0/M1 | `NOT_IMPLEMENTED` |
| $K(x,y,t)$ | 连续连接核 | M0/M1 | `NOT_IMPLEMENTED` |
| $\mathcal S[\rho,K]$ | 作用量 | M0/M1 | `NOT_IMPLEMENTED` |
| $Z$ / 路径积分 | 全路径或配分对象 | M0/M1 | `NOT_IMPLEMENTED` |

---

## 5. 核心对象的编译说明

### 5.1 $S(t)$ → Governance State

历史状态定义为：

$$
S(t)=[S_l(t),S_m(t),S_h(t)]
$$

Gen-1 将其离散为 `CivilizationState`：

```text
survival
coordination
meaning
```

固定 Tag 中存在边界裁剪、数组转换、可行性检查、状态距离和有限投影；行业 Adapter 把业务指标转换为该状态，相关测试验证转换与稳定输出。因此该对象达到 M2。

边界：三维状态是治理建模坐标，不是对现实文明全部状态的科学完备描述。

### 5.2 FSHI → Deterministic Measurement

历史公式为：

$$
\mathrm{FSHI}
=w_lS_l+w_mS_m+w_hS_h-P
$$

Gen-1 中存在权重校验、百分制计算、Penalty 和离散风险级别；Adapter 与 Profile 提供场景化输入，固定种子与 golden/回归测试支持确定性检查。

边界：FSHI 是绑定 Profile、输入、Evidence、时间和版本的治理测量，不是通用真理分数、身份信用分或现实授权。

### 5.3 $dS/dt$ → Discrete State Update

`src/engine/ess.py` 中存在离散更新：

```text
dS = function(current_state, strategy, noise)
next_state = current_state + dS * step
```

`src/guardian/lyapunov.py` 也接受 $dS$ 计算有限的 $dV/dt$。这证明离散变化语义已进入代码，但没有证明一个通用连续文明微分方程求解器已经实现。

因此：离散更新机制可视为 M2；历史一般式 $dS/dt$ 仍只达到 M1。

### 5.4 $D(t)$ → Scoped Drift Semantics

历史材料把 $D(t)$ 描述为模型与现实之间的漂移。固定 Tag 中存在状态变化、报告 drift 分类和重放差异检查，但没有一个与历史 $D(t)$ 完整同构、独立版本化的统一 `Drift` 运行时对象。

当前应标为 `PARTIAL/M1`。未来若要升级为 M2，需要明确 Drift 输入、时间窗、基线、差异算法、输出 Schema、测试和证据绑定。

### 5.5 $\nabla$ → Relationship Semantics

Gen-1 包含：

- 多主体策略与 `AuthorityMatrix`；
- Subject Declaration 和 relationship references；
- Governance Chain 中的主体、关系和上下文传播。

这些机制实现了有限的关系语义，但不等于连续连接场、协变导数或曲率计算。因此关系对象的离散部分可记为 M2，$\nabla$ 的数学解释保持 M1。

### 5.6 $\Phi$ → Constraint / Validation Boundary

固定 Tag 中存在：

- `CivilizationState.is_feasible()`；
- `project_to_feasible()`；
- `DreamButterflyValidator` 的有限阈值检查；
- `AwarenessBombEngine` 的受限软重置与测试。

有限约束机制达到 M2。但“这些约束就是理论 $\Phi$”仍是 M1 的语义映射，而不是形式等价实现。

### 5.7 $\Psi$ → Meta-Governance Boundary

历史材料把 $\Psi$ 用于约束本身是否可信、系统是否知道自己的边界。Gen-1 中可以找到证据充分性、`UNKNOWN`、复核边界和禁止静默猜测等机制，但没有名为 $\Psi$ 的统一计算对象，也没有证明哥德尔意义上的元系统已经实现。

因此 $\Psi$ 保持 `INTERPRETATION/M1`。`UNKNOWN` 的实现不能反向证明 $\Psi$ 已完整实现。

### 5.8 $\mathcal G$ → Scoped UNKNOWN

`v1.5.0` 的认证分支明确规定：缺少 attestation/verification evidence 时返回 `UNKNOWN`，不能静默降级为 `NOT_CANDIDATE` 或 `CANDIDATE`；对应测试锁定了多个组合逻辑分支。

因此 `UNKNOWN` 在这些受限合同上达到 M2。边界是：这不表示所有 Engine 路径都已拥有统一三值逻辑，也不表示不可判定理论被完整实现。

### 5.9 Regime / Transition → Risk State / Discrete Transition

FSHI 风险级别、`RiskVector`、场景状态和离散模拟可以表达风险区间与变化。它们能够支持“治理状态从一个离散区间进入另一个区间”的运行时语义。

但该机制不是统计物理意义上的相变证明，没有临界指数、普适类或连续极限的实证验证。因此运行时分类可记为 M2，物理相变解释保持 M1。

### 5.10 连续场对象 → 未进入 Gen-1

以下对象没有作为 Gen-1 运行时能力实现：

$$
\rho(x,t),\quad K(x,y,t),\quad \mathcal S[\rho,K],\quad
Z=\int\mathcal D\rho\,\mathcal DK\,e^{-\beta\mathcal S[\rho,K]}
$$

它们可以继续作为历史理论或未来研究来源，但不得出现在当前 README 的已实现能力列表中，也不能用于扩大 Release 声明。

---

## 6. Gen-1 增加的治理工件

语义编译不是只做减法。为了让有限计算可验证，Gen-1 增加了历史数学对象中没有充分规定的工程工件。

### 6.1 RiskVector

`RiskVector` 把多个风险维度、来源 Profile、方向和解释保留为结构化输出，而不是只留下综合分。固定 Tag 中存在计算代码、Schema/输出合同与场景测试。

### 6.2 Runestone

`Runestone` 是紧凑的解释与审计锚点，不是法律裁决、身份凭证或因果证明。其标识、结构、API 校验和确定性行为已有测试。

### 6.3 Evidence 与 Audit

Engine 通过 Evaluation Event、内容摘要、追加事件、完整性检查和审计导出保留结果来路。Evidence 不等于 Result；Result 必须能指向其依据和版本。

### 6.4 Replay

`ReplayBundle` 绑定输入、版本、Profile、Policy、环境和其他依赖；Replay 支持 `EXACT/SEMANTIC/EXPLANATORY` 模式。缺失依赖时抛出明确错误，不允许猜测。相关测试覆盖原事件不变、追加 Replay 事件、引用可解析、摘要稳定和篡改检测。

### 6.5 Human Review

`v1.5.0` 增加与真实 Evaluation Event 绑定、追加式保存的人工复核记录。该能力支持“人类监督”边界，但不把人类复核写成 Engine 自动拥有现实权力。

---

## 7. 与其他工程轨道的边界

### 7.1 Engine

Engine 回答：

> 在固定输入、版本、Profile、Policy 和证据下，计算表明什么？

它不执行退款、处罚、封禁、最终裁决或跨组织授权。

### 7.2 Protocol

Protocol 回答：

> 谁在行动，声明了什么能力和边界，需要承担什么责任，哪些对象必须机器可读？

Protocol 的身份、能力和授权语义不能被 Engine 的风险分数替代。当前第一代引擎只消费或携带兼容引用，不签发网络资格。

### 7.3 Knowledge Governance

Knowledge Governance 回答：

> 哪个知识对象、哪个精确版本、来自哪里、在什么范围和生命周期内有效？

可重现评价需要固定知识与来源，但 Engine `v1.5.0` 不等于完整 Knowledge Governance Network。

### 7.4 Observer

Observer 回答：

> 获得授权的现实输入是什么，证据如何保存，结果如何被查看、审计、回放和有限人工复核？

Observer 是现实证据与治理界面，不是 Engine 数学对象的证明器，也不是最终业务执行器。

### 7.5 授权的人、组织和外部系统

现实世界行动权不由计算结果自动产生。Engine 和 Observer 提供可检查的判断与工件，最终行动仍需要适用制度下的授权主体。

---

## 8. Gen-1 语义不变量

### INV-01：状态可追踪

治理评价必须能回答输入被映射为什么状态，以及使用了什么 Adapter/Profile。

### INV-02：评价可重现

同一输入、版本、配置、Policy、Profile 和 seed 应产生可比较结果；差异必须被解释。

### INV-03：UNKNOWN 不得被默认值消灭

缺少证据时，不得无留痕地转换为零、空字符串、低风险或否定结论。

### INV-04：Evidence 不得被 Result 替代

结果不是自己的证据。结果必须绑定来源、规则、版本和审计引用。

### INV-05：Evaluation 不等于 Action

计算结果不得自动升级为认证、授权、处罚或业务写回。

### INV-06：观察事实与模型解释分离

```text
Observed Fact != Engine Interpretation
```

### INV-07：历史不可被新版本原位覆盖

Evaluation Event、Replay、Audit 和历史 Profile 引用应保持可追溯；新版本不能把旧结论伪装成当时已经存在的事实。

### INV-08：规划不等于执行证据

Requirements、Roadmap、Architecture Decision 和代码实现属于不同证据层。任何完成声明必须回到固定版本和测试。

---

## 9. “编译进入 Gen-1”的判定标准

一个数学语义只有同时满足以下条件，才可以在本文中升级为 M2：

1. 有明确输入和输出；
2. 有固定代码或 Schema；
3. 有正向、负向或边界测试；
4. 结果不是无法审计的 opaque score；
5. 能绑定版本和来源；
6. 说明什么不计算；
7. 不因计算结果自动取得现实执行权。

不满足这些条件时，保持 M0/M1 或 `PARTIAL`。

---

## 10. 当前状态声明

### 10.1 已达到明确 M2 的核心表面

```text
Governance State
FSHI
RiskVector
Runestone
Evaluation Event
Audit integrity
ReplayBundle / Replay modes
受限合同中的 UNKNOWN
```

### 10.2 只达到局部 M2 或 M1/M2 的对象

```text
离散状态变化
有限关系语义
有限约束与投影
风险状态区间
离散状态跃迁
```

### 10.3 保持 M1 的解释

```text
∇ 作为连接场的完整语义
Φ 作为理论存在过滤器
Ψ 作为完整元治理函数
文明相变的物理解释
```

### 10.4 未实现

```text
ρ(x,t)
K(x,y,t)
S[ρ,K]
Z / 路径积分运行时
完整 N 主体连续动力学
临界指数与普适类实证
生产级跨组织 Protocol Network
自动现实执行
```

---

## 11. Gen-1 到后续研究的边界

Gen-1 不应通过不断增加 Dashboard、Agent 或 API 来冒充数学升级。后续研究如果进入新的数学代际，应回答新的、可测试的问题，例如：

```text
Gen-1
  有限状态、约束、风险、证据、回放

Gen-2 候选研究
  多主体动态图、关系演化、离散网络动力学、临界转换检测

更远期研究
  连续近似、ρ/K、作用量、相空间或其他可反驳形式
```

这些路线是研究候选，不是当前版本承诺，也不能成为 Gen-1 的安装或使用前提。

---

## 12. 结论

Engine Gen-1 的工程意义不是“把完整文明连续场论写成 Python”，而是完成了一次有边界的语义收敛：

```text
历史理论与数学对象
  -> 可计算语义筛选
  -> 有限、离散、确定性计算
  -> Risk / Evaluation
  -> Evidence / Audit / Replay
  -> 授权主体的监督与决策
```

这条链的价值来自可运行、可反驳、可审计和可回放，而不是来自数学词汇的宏大程度。

最终关系可以写为：

$$
\mathcal C_1:
\mathrm{Historical\ Theory}
\rightarrow
\mathrm{Discrete\ Governance\ Semantics}
\rightarrow
\mathrm{Evidence\ Bound\ Computation}
$$

本文最重要的保护性结论是：

> 只有固定代码、测试和 Release evidence 才能把一个理论映射升级为工程事实；未实现声明与已实现声明具有同等重要性。

---

# 附录 A：理论到 Engine v1.5.0 的演进时间轴

## A.1 阶段时间轴

| 阶段 | 主要内容 | 当时证据身份 | 本文使用方式 |
|---|---|---|---|
| 第一轮 v0.1-v0.4 | FSHI、文明动力学、L0、漂移、归因、干预、相空间与现实校准 | `HISTORICAL_SOURCE` | State、FSHI、离散变化、drift 和约束解释的早期来源 |
| 第一轮 v0.5-v0.9/FSF | 相域、控制、目标治理、元治理、存在论与统一形式系统 | `HISTORICAL_SOURCE` | Regime、约束边界和元治理问题意识的来源，不证明实现 |
| 第二轮 v0.3.2-v0.9 | 锚点一致性、约束几何、干预合法性、竞争、连接动力学、自指、递归生成机、统计物理雏形 | `HISTORICAL_SOURCE` | 关系、约束、UNKNOWN 和后续连续场研究的解释来源 |
| v1.0-v2.6/v∞ 历史理论线 | 连续场、鞍点、RG、相图、预测系统和可视化构想 | `HISTORICAL_SOURCE/RESEARCH` | 明确 Gen-1 未实现的理论上界，不作为运行能力证据 |
| 2026-07-04 QPP 13 | 六线知识地图，首次系统区分理论、规范、骨架、论文、案例与未来系统 | `INTERNAL_ANALYSIS` | 证明“先分层、后工程化”的方法形成 |
| 2026-07-04 QPP 14 | 蓝图与当时仓库实际状态差距分析 | `INTERNAL_ANALYSIS` | 记录蓝图不等于实现 |
| 2026-07-04 QPP 15 | 数学论素材工程化提炼清单 | `DESIGNED` | 形成候选工程对象与优先级 |
| 2026-07-04 Engine v0.3.0/0.3.1-alpha | 8 模块初始可运行骨架、实验 A-H、P0 修复、固定 seed 与 golden samples | `RELEASED ALPHA` | State、FSHI、ESS、L0、Runestone 和确定性工程线的起点 |
| 2026-07-05 Engine v0.4.0-alpha | MetricAdapter 与电商行业映射 | `RELEASED ALPHA` | Adapter 扩展面形成 |
| 2026-07-05 Engine v0.5.0-alpha | FastAPI、显式注册和结构化错误合同 | `RELEASED ALPHA` | 本地计算获得受限 API 表面 |
| 2026-07-06 Engine v0.6.0-alpha | SQLite 持久化、审计查询和保留策略 | `RELEASED ALPHA` | 本地 Evidence/Audit 的早期持久化基础 |
| 2026-07-07 Engine v0.7.0-alpha | 物流适配器、四个主 CASE、RiskVector 方案 B | `RELEASED ALPHA` | 行业扩展与 Core 零侵入约束 |
| 2026-07-07 Engine v0.7.2-alpha | 发布质量清理 | `RELEASED ALPHA` | 版本、告警和交接边界收敛 |
| 2026-07 上旬 QPP 18 | 企业内部引擎、细胞协议、协议网络三层融合需求 | `PLANNING` | 形成分层所有权边界 |
| 2026-07-07 QPP 23 | 四层架构收敛评审 | `ARCHITECTURAL_DECISION` | 一套核心、Profile、Adapter、Context、Report、Policy 的收敛方向 |
| 2026-07-10 Engine v0.8.0-beta | 首个公开 Beta | `RELEASED BETA` | runnable、reproducible、explainable、bounded 的公开收口 |
| 2026-07-10 QPP 22 | v0.8 收口与 v1.0 计划 | `PLANNING_BASELINE` | 明确先可运行、可复现、可解释、边界清晰 |
| 2026-07-11 Engine v1.0.0 | 经 v0.9 硬化后封板本地优先稳定合同 | `RELEASED` | 第一代稳定边界 |
| 2026-07-12 QPP 25 | v1.1-v1.5 规划、需求和追踪矩阵 | `PLANNING_BASELINE` | 记录主体、I/O、Profile、Replay、企业试点的顺序 |
| 2026-07-13 Engine v1.1.0 | Subject Declaration baseline | `RELEASED` | 主体声明进入固定版本 |
| 2026-07-13 Engine v1.2.0 | Observer I/O Envelope | `RELEASED` | 输入输出与证据引用进入固定版本 |
| 2026-07-13 Engine v1.3.0 | Profile-driven observer | `RELEASED` | Profile、Scenario、UNKNOWN 分支扩展 |
| 2026-07-13 Engine v1.4.0 | Replay and Audit hardening | `RELEASED` | 追加事件、重放和完整性进入固定版本 |
| 2026-07-13/14 Engine v1.5.0 | Enterprise Pilot Candidate | `VERIFIED PRE-RELEASE` | 本文唯一实现事实锚点 |
| 2026-08-01 至 02 Engine v1.5.1 轨道 | 两项修复与试点加固 QA 记录 | `VERIFIED_CANDIDATE_RECORD / NOT_RELEASED / EVIDENCE_INCOMPLETE` | 锚点后的维护活动；无固定 Tag，不改变本文实现基线 |
| 2026-08-22 至 23 本稿 | 历史语义、公开档案、规划过程和固定实现重新对照 | `UNDER_REVIEW` | 不改变任何现有规范或 Release |

## A.2 规划快照与后续事实

QPP 早期追踪矩阵曾把 v1.3-v1.5 标为“规划”。后续 Tag 和 Release 表明这些版本已经进入实现与发布阶段。正确的历史表达是：

```text
当时规划状态
  -> 需求与评审
  -> 实现与测试
  -> 固定 Tag / Release
```

旧矩阵不应被改写为“当时已经完成”；新 Release 也不应被旧规划状态否定。两者共同构成可审计的演进链。

Engine 总蓝图补充规定了第一代引擎的小内核、确定性、Evidence、UNKNOWN、Replay、现实动作分离和代际停止规则。它适合解释“为什么这样收敛”，但其版本总览从 v0.7.2 才开始，不能替代 v0.3-v0.7 的逐版实现记录。早期软件事实应优先回到各版本 Wiki、固定 Tag、代码和测试。

最新 Wiki 还记录了 `v1.5.1` 候选补丁轨道。其修复和 QA 叙述具有维护参考价值，但当前 Gitee 代码远端没有 `v1.5.1` Tag，`main` 仍对应 `v1.5.0`；验收文档同时残留未填写测试项和 `PILOT-READY = PENDING`。因此它不能作为 `RELEASED` 或本文 M2 证据锚点，也不能用来回写 `v1.5.0` 的历史状态。

## A.3 公开来源登记

历史来源已归档到 QPP Wiki，固定档案基线为 `7a58ccec57e37ed88150384ebf5e9fec56c5a607`。公开引用只指向档案页面，不登记个人绝对路径；文件身份可在档案内的 SHA-256 清单复核。

| 来源组 | 公开入口 | 证据身份 | 使用边界 |
|---|---|---|---|
| QPP 13/14/15/18/22/23/25 | [既有 QPP 公开记录索引](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/01_%E6%97%A2%E6%9C%89QPP%E5%85%AC%E5%BC%80%E8%AE%B0%E5%BD%95%E7%B4%A2%E5%BC%95) | `PLANNING_RECORD / ENGINEERING_REVIEW` | 证明当时的分层、计划和评审，不证明实现 |
| G1-001 至 G1-014 | [G1 观察者引擎研究](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/02_G1%E8%A7%82%E5%AF%9F%E8%80%85%E5%BC%95%E6%93%8E%E7%A0%94%E7%A9%B6) | `ENGINEERING_REVIEW` | 提供候选映射与问题清单，仍需固定代码核验 |
| RG v0.1-v0.9 两轮迭代 | [早期迭代原文](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/03_RG%E5%8E%86%E5%8F%B2%E7%89%88%E6%9C%AC%E5%8E%9F%E6%96%87/00_v0.1-v0.9%E6%97%A9%E6%9C%9F%E8%BF%AD%E4%BB%A3) | `HISTORICAL_SOURCE` | 概念形成记录；数学和科学有效性未验证 |
| RG v1.0-v2.6/v∞ | [RG 历史版本原文](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/03_RG%E5%8E%86%E5%8F%B2%E7%89%88%E6%9C%AC%E5%8E%9F%E6%96%87) | `HISTORICAL_SOURCE / RESEARCH` | 连续场和 RG 构想，不是 Engine 运行能力 |
| 历史预印本与架构索引 | [档案总入口](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88) | `HISTORICAL_SOURCE` | 解释思想谱系，不提供实现证明 |
| AI 辅助与多轮对话 | [原始工作记录](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/90_AI%E8%BE%85%E5%8A%A9%E4%B8%8E%E5%8E%9F%E5%A7%8B%E5%B7%A5%E4%BD%9C%E8%AE%B0%E5%BD%95) | `AI_ASSISTED_NOTE / WORKING_RECORD` | 只用于追溯过程，不作为规范、论文或实现证据 |
| 来源身份 | [来源清单与 SHA-256](https://gitee.com/full-spectrum/qpp/wikis/33_%E6%95%B0%E5%AD%A6%E8%AF%AD%E4%B9%89%E4%B8%8EEngine_Gen1%E7%BC%96%E8%AF%91%E8%AF%81%E6%8D%AE%E6%A1%A3%E6%A1%88/99_%E6%9D%A5%E6%BA%90%E6%B8%85%E5%8D%95%E4%B8%8ESHA256) | `ARCHIVE_INTEGRITY` | 哈希证明文件身份，不证明内容正确 |
| Engine v0.3-v1.5 逐版记录 | [v0.3 技术实现文档（固定原文）](https://gitee.com/full-spectrum/full-spectrum-engine.wiki/raw/a4886355d4fef18c502c0e7ccf71a12b9b8c9296/v0.3%E7%89%88%E6%9C%AC/%E6%8A%80%E6%9C%AF%E5%AE%9E%E7%8E%B0%E6%96%87%E6%A1%A3.md) | `ENGINEERING_RECORD` | 说明早期软件演进；每版完成状态仍需固定 Tag 和代码交叉核验 |
| Engine 总蓝图 | [总蓝图、版本演进与研发防漂移基线（固定原文）](https://gitee.com/full-spectrum/full-spectrum-engine.wiki/raw/a4886355d4fef18c502c0e7ccf71a12b9b8c9296/%E6%80%BB%E8%93%9D%E5%9B%BE%E3%80%81%E7%89%88%E6%9C%AC%E6%BC%94%E8%BF%9B%E4%B8%8E%E7%A0%94%E5%8F%91%E9%98%B2%E6%BC%82%E7%A7%BB%E5%9F%BA%E7%BA%BF.md) | `MASTER_BASELINE_CANDIDATE` | 引用职责、不变量和停止规则；其中 v1.4/v1.5 状态快照已被后续 Release 更新 |

---

# 附录 B：Engine v1.5.0 实现与证据矩阵

## B.1 固定实现基线

```ini
repository = full-spectrum-lab/full-spectrum-engine
tag = v1.5.0
tag_object = bc00400cb21baceb1bec0d5f5e2637ad6b98e962
commit = ab9939b2aaf2a921b6ae6e7a6af5d34cd07af424
release_type = PRE_RELEASE
release_boundary = ENTERPRISE_PILOT_CANDIDATE
pytest = 285_passed_plus_3_subtests
v1_5_black_box = 13_of_13
v1_4_regression_black_box = 9_of_9
red_line_verification = 9_of_9
protected_core_diff_vs_v1_2 = 0_bytes
production_complete = NO
```

跨镜像身份说明：本稿的实现锚点是 GitHub Tag 对象 `bc00400...` 及其提交 `ab9939b...`。2026-08-23 复核时，Gitee 镜像的同名 Tag 指向另一组历史对象（Tag `f6eb92a...`、提交 `8849300...`），但两端提交的 tree 均为 `8a7fc975dcc5d2b410ae842172b51bd54fe7f7f5`，逐文件差异为 0。该结果只能证明此版本代码树内容一致，不能把两个 commit SHA 当作同一历史身份互换引用。

## B.2 逐对象矩阵

| ID | 理论/治理对象 | Gen-1 工程对象 | 代码或 Schema | 测试证据 | 等级 | 边界 |
|---|---|---|---|---|---:|---|
| M-01 | $S(t)$ | `CivilizationState` | `src/core/state.py` | `tests/test_adapters_v07.py`、`tests/test_ecommerce_adapter.py`、`tests/test_bomb.py` | M2 | 三维治理坐标，不是现实完备状态 |
| M-02 | FSHI | `FSHIConfig`、`compute_fshi`、Profile measurement | `src/core/fshi.py`、`src/governance_chain/risk_vector.py` | `tests/test_bomb.py`、`tests/test_adapters_v07.py`、`tests/test_ecommerce_adapter.py` | M2 | 绑定场景和 Profile，不是通用信用分 |
| M-03 | $dS/dt$ | ESS 离散 `dS` 更新 | `src/engine/ess.py` | `tests/test_simulate_determinism.py`、golden samples | M1/M2 | 只证明离散更新，不证明通用连续方程 |
| M-04 | Lyapunov 变化 | 有限 $dV/dt$ 计算 | `src/guardian/lyapunov.py` | `tests/test_bomb.py` 及 Release 回归证据的间接覆盖 | M1/M2 | 没有独立、一般化的稳定性定理测试 |
| M-05 | $D(t)$ | drift 报告/差异语义 | `src/report_generator.py` 等局部路径 | 无统一 Drift 合同测试 | M1 | 尚无第一类 Drift 对象 |
| M-06 | $\nabla$ | `AuthorityMatrix`、relationship refs | `src/engine/agents.py`、I/O relationship 字段 | `tests/test_envelope_v12.py`、`tests/test_enterprise_pilot_v15.py` | M1/M2 | 不等于连接场或曲率实现 |
| M-07 | $\Phi$ | feasible set、projection、validator | `src/core/state.py`、`src/governance/validator.py` | `tests/test_bomb.py` | M1/M2 | 有限约束达到 M2；$\Phi$ 等价仅 M1 |
| M-08 | $\Psi$ | evidence sufficiency / review boundary 解释 | `src/governance_chain/certification.py`、`src/enterprise_pilot/review.py` | `tests/test_certification_unknown_v13.py`、`tests/test_enterprise_pilot_v15.py`；没有统一 $\Psi$ 对象测试 | M1 | 不声称哥德尔元系统实现 |
| M-09 | $\mathcal G$ | `UNKNOWN` | `src/governance_chain/certification.py`、I/O Schema | `tests/test_certification_unknown_v13.py` | M2（受限） | 只覆盖明确认证/证据分支 |
| M-10 | Regime | FSHI level / risk state | `src/core/fshi.py`、`src/governance_chain/risk_vector.py` | `tests/test_adapters_v07.py`、`tests/test_ecommerce_adapter.py` | M2（分类） | 不是物理相态证明 |
| M-11 | Transition | ESS 离散状态变化、风险变化 | `src/engine/ess.py`、场景链路 | `tests/test_simulate_determinism.py`、`tests/test_ecommerce_adapter.py` | M1/M2 | 不含临界指数与连续极限 |
| M-12 | $\rho(x,t)$ | 无 | 无 | 无 | M0/M1 | `NOT_IMPLEMENTED` |
| M-13 | $K(x,y,t)$ | 无 | 无 | 无 | M0/M1 | `NOT_IMPLEMENTED` |
| M-14 | $\mathcal S[\rho,K]$ | 无 | 无 | 无 | M0/M1 | `NOT_IMPLEMENTED` |
| M-15 | $Z$/路径积分 | 无 | 无 | 无 | M0/M1 | `NOT_IMPLEMENTED` |
| G-01 | Risk | `RiskVectorComputer` | `src/governance_chain/risk_vector.py` | `tests/test_adapters_v07.py`、`tests/test_ecommerce_adapter.py`、`tests/test_api.py` | M2 | 多维风险表达，不是最终裁决 |
| G-02 | 紧凑治理工件 | `Runestone` | `src/bridge/runestone.py` | `tests/test_api.py`、`tests/test_adapters_v07.py` | M2 | 审计锚点，不是法律或身份凭证 |
| G-03 | Evaluation | `EvaluationEvent` | `src/governance_chain/evaluation_event.py`、Schema | `tests/test_evaluation_event_v14.py` | M2 | 事件可审计，不产生现实授权 |
| G-04 | Audit | append-only store / integrity checker | `src/governance_chain/audit.py`、`replay_store.py` | `tests/test_audit_v14.py` | M2 | 本地审计合同，不是跨组织审计网络 |
| G-05 | Replay | `ReplayBundle` / `ReplayEngine` | `src/governance_chain/replay_bundle.py`、`replay.py` | `tests/test_replay_v14.py` | M2 | 依赖缺失时显式失败，不猜测 |
| G-06 | Human Review | append-only review record | `src/enterprise_pilot/review.py` | `tests/test_enterprise_pilot_v15.py` | M2（试点） | 复核记录不等于现实最终决定 |

## B.3 Release 证据与限制

`docs/release-v1.5.0.md` 记录：285 个 pytest 用例加 3 个子测试、v1.5 黑盒 13/13、v1.4 回归黑盒 9/9、红线验证 9/9、受保护核心相对 `v1.2.0` 零字节变化。

同一 Release 明确限制：

- 本地受控企业试点候选，不是完整企业平台；
- 没有把 ObservedSubject 当登录身份；
- 没有多租户授权模型；
- 没有自动业务执行或跨组织网络；
- Connector writeback 默认关闭；
- 线程超时能按期限返回，但不能强制终止已运行的 Python 函数。

这些限制是实现事实的一部分，不能从公开文档中删除。

## B.4 公开引用

- Engine v0.3 技术实现固定原文：https://gitee.com/full-spectrum/full-spectrum-engine.wiki/raw/a4886355d4fef18c502c0e7ccf71a12b9b8c9296/v0.3%E7%89%88%E6%9C%AC/%E6%8A%80%E6%9C%AF%E5%AE%9E%E7%8E%B0%E6%96%87%E6%A1%A3.md
- Engine 总蓝图与防漂移基线固定原文：https://gitee.com/full-spectrum/full-spectrum-engine.wiki/raw/a4886355d4fef18c502c0e7ccf71a12b9b8c9296/%E6%80%BB%E8%93%9D%E5%9B%BE%E3%80%81%E7%89%88%E6%9C%AC%E6%BC%94%E8%BF%9B%E4%B8%8E%E7%A0%94%E5%8F%91%E9%98%B2%E6%BC%82%E7%A7%BB%E5%9F%BA%E7%BA%BF.md
- Engine 仓库：https://github.com/full-spectrum-lab/full-spectrum-engine
- 固定 Tag：https://github.com/full-spectrum-lab/full-spectrum-engine/tree/v1.5.0
- 固定提交：https://github.com/full-spectrum-lab/full-spectrum-engine/tree/ab9939b2aaf2a921b6ae6e7a6af5d34cd07af424
- Release：https://github.com/full-spectrum-lab/full-spectrum-engine/releases/tag/v1.5.0
- Release note：`docs/release-v1.5.0.md`
- 当前边界：`README.md`、`docs/public-preview-boundary.md`

---

## 证据状态

```ini
DOCUMENT_STATUS = PUBLIC_RESEARCH_NOTE
NON_NORMATIVE = YES
IMPLEMENTATION_AUTHORITY = NO
QPP_ARCHIVE_BASELINE = 7a58ccec57e37ed88150384ebf5e9fec56c5a607
ENGINE_WIKI_BASELINE = a4886355d4fef18c502c0e7ccf71a12b9b8c9296
TAG_PATH_VALIDATION = 27_OF_27
ENGINE_RELEASE_TAGS_VALIDATED = v0.3.0-alpha_THROUGH_v1.5.0
ENGINE_WIKI_GIT_CONTENT = VERIFIED
ENGINE_WIKI_FIXED_RAW_LINKS = 2_OF_2_HTTP_200
V1_5_1_STATUS = VERIFIED_CANDIDATE_RECORD_NOT_RELEASED_EVIDENCE_INCOMPLETE
SOURCE_CITATION_MODE = PUBLIC_QPP_AND_ENGINE_WIKI_LINKS
MARKDOWN_STATIC_CHECK = PASS
PUBLIC_QPP_LINK_CHECK = 7_OF_7_HTTP_200
ENGINE_RELEASE_NOTE_METRICS = MATCH
CROSS_MIRROR_TREE_DIFF = 0_FILES
```
