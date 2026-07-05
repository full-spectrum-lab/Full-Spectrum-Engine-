# Full Spectrum Engine

> **v0.5.0-alpha-rc2 (REST API)** — 全频谱协议的可运行仿真引擎

[![License](https://img.shields.io/badge/License-Mulan%20PSL%20v2%20%2F%20Apache%202.0-blue)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-green)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-v0.5.0%20Alpha%20RC2-orange)](#)
[![Tests](https://img.shields.io/badge/Tests-68%20passed-brightgreen)](#)

全频谱协议可运行仿真引擎，用于多 Agent 文明动力学模拟、相变检测与治理控制。

---

## English Summary

**Full Spectrum Engine** is a local-first, offline-capable simulation engine for the Full Spectrum Protocol — a framework for multi-agent civilization dynamics, ethical strategy selection (ESS), and auditable AI governance.

### What It Does

- **Civilization State Modeling**: Three-dimensional state vector `S(t) = [Survival, Coordination, Meaning]`
- **FSHI (Full Spectrum Health Index)**: Weighted health score with risk grading (EXCELLENT / NORMAL / WARNING / CRISIS / CRITICAL)
- **ESS (Ethical Strategy Simulator)**: Multi-path strategy selection via pain minimization
- **Dream Butterfly Validator**: Four-layer governance validation (boundary awareness / lifecycle / purity / awareness bomb)
- **Runestone**: Immutable audit token with 8-dimensional RiskVector
- **Causal Chain Report**: Structured decision audit trail
- **MetricAdapter (v0.4)**: Industry-specific metric mapping (e-commerce customer service available)
- **REST API (v0.5)**: Local HTTP API layer (FastAPI), CLI-compatible, no external dependencies

### Quick Start

```bash
git clone https://gitee.com/full-spectrum/full-spectrum-engine.git
cd full-spectrum-engine
pip install -r requirements.txt

# Run a simulation
python simulate.py --config examples/scenario_refund_conflict.json

# Reproducible output with seed
python simulate.py --config examples/scenario_refund_conflict.json --seed 42

# Run tests
python -m pytest tests -v

# Start REST API server (v0.5)
pip install -e ".[api]"
python -m src.api.server
# API docs at http://127.0.0.1:8000/docs
```

### Design Principles

- **Local-First**: No data upload, no network dependency, no enterprise content collection
- **Offline-Capable**: All simulation, validation, and report generation work fully offline
- **Verifiable**: Every decision path has a complete causal chain record and Runestone audit token

### Repository Ecosystem

| Repository | Role | Platform |
|------------|------|----------|
| `full-spectrum-ethics` | Protocol specification (RFC, Schema, examples) | [GitHub](https://github.com/blackswan-ai-immunity/full-spectrum-ethics) / [Gitee](https://gitee.com/full-spectrum/full-spectrum-ethics) |
| **`full-spectrum-engine`** | **Runnable engine (this repo)** | [Gitee](https://gitee.com/full-spectrum/full-spectrum-engine) |
| `qpp` | Project control center (Wiki, roadmap, requirements) | [Gitee Wiki](https://gitee.com/full-spectrum/qpp/wikis/Home) |

### License

Dual license: Mulan PSL v2 (China) + Apache License 2.0 (International). See [LICENSE](LICENSE).

---

## 中文文档

## 设计承诺

- **本地优先**：引擎默认不上传数据、不连接协议网络、不收集企业内容
- **可断网运行**：所有仿真、验证、报告生成均可在完全离线环境下完成
- **可验证**：每个决策路径都有完整的因果链记录和符石审计令牌

## 与协议规范的关系

| 仓库 | 定位 | 平台 |
|------|------|------|
| `full-spectrum-ethics` | 公开协议规范层（RFC、Schema、示例） | [GitHub](https://github.com/blackswan-ai-immunity/full-spectrum-ethics) / [Gitee](https://gitee.com/full-spectrum/full-spectrum-ethics) |
| **`full-spectrum-engine`** | **可运行引擎层（本仓库）** | [Gitee](https://gitee.com/full-spectrum/full-spectrum-engine) |
| `qpp` | 项目总控台（Wiki、路线图、需求草稿） | [Gitee Wiki](https://gitee.com/full-spectrum/qpp/wikis/Home) |

ethics 仓库定义"协议应该是什么样"，engine 仓库实现"协议跑起来是什么样"。

## 快速开始

### 安装

```bash
git clone https://gitee.com/full-spectrum/full-spectrum-engine.git
cd full-spectrum-engine
pip install -r requirements.txt
```

### 运行仿真

```bash
# 通过场景配置文件运行
python simulate.py --config examples/scenario_refund_conflict.json

# 生成可复现输出，用于 golden sample / CI
python simulate.py --config examples/scenario_refund_conflict.json --seed 42

# 直接运行单元测试
python -m pytest tests -v

# 如果不想安装 pytest，也可以使用 Python 内置 unittest
python -m unittest tests.test_bomb -v
python -m unittest tests.test_simulate_determinism -v

# 运行实验脚本（A-H）
python experiments/experiment_A_baseline.py
```

### 5 分钟体验

```python
from src.core.state import CivilizationState
from src.core.fshi import compute_fshi, FSHIConfig, fshi_risk_level
from src.engine.ess import ESS, ESSConfig

# 1. 定义当前文明状态
S = CivilizationState(survival=0.72, coordination=0.65, meaning=0.58)

# 2. 运行 ESS 伦理觉性模拟器
ess = ESS(ESSConfig(horizon=5, num_candidates=10))
W, result = ess.select_strategy_with_result(S)

# 3. 计算 FSHI 频段健康指数
fshi = compute_fshi(S, FSHIConfig())
print(f"FSHI = {fshi:.1f} ({fshi_risk_level(fshi)})")
print(f"Selected strategy: {result.selected_option}")
for p in result.paths:
    print(f"  {p.option}: pain={p.total_pain:.3f} {'<-- selected' if p.selected else ''}")
```

更完整的新手说明：

- [5 分钟跑通 full-spectrum-engine](docs/getting-started-5min.md)
- [Local-First Engine：企业内部引擎层说明](docs/local-first-engine.md)
- [Examples 说明](examples/README.md)
- [Test Records 说明](test-records/README.md)

## 模块架构

| 模块 | 路径 | 功能 |
|------|------|------|
| **Core** | `src/core/` | 文明状态向量 `S(t) = [S_l, S_m, S_h]^T` + FSHI 频段健康指数计算 |
| **Engine** | `src/engine/` | ESS 伦理觉性模拟器（多路径推演、痛苦最小化）+ 多 Agent 策略聚合 |
| **Observation** | `src/observation/` | L0 现实锚定层（复合观测算子、压缩映射、多源融合） |
| **Guardian** | `src/guardian/` | 守庙人网络（2/3 多签投票、提案治理）+ Lyapunov 调节器 |
| **Governance** | `src/governance/` | 梦蝶四层校验器（L1 边界自知/L3 成住坏空/L4 能所纯度/L5 觉性炸弹）+ 觉性炸弹引擎 |
| **Bridge** | `src/bridge/` | 符石审计令牌（Runestone）+ 八维语义风险向量（RiskVector） |
| **Safety** | `src/safety/` | 紧急制动系统 BSRM（FSHI 崩溃检测、生存危机熔断、守庙人多签复位） |
| **Adapters** | `src/adapters/` | 行业指标适配器 MetricAdapter（v0.4：电商客服 CASE005） |
| **API** | `src/api/` | REST API 薄封装层（v0.5：FastAPI，4 个端点，本地优先） |
| **Report** | `src/report_generator.py` | 因果链报告生成器（ESS 决策上下文、灵魂账户、频率干预方案） |

### 核心概念

**文明状态向量** `S(t) = [S_l, S_m, S_h]^T`
- `S_l` 生存层 (Survival) — 底层生存保障 [0,1]
- `S_m` 协调层 (Coordination) — 信任与协作 [0,1]
- `S_h` 意义层 (Meaning) — 意义与方向 [0,1]

**FSHI 频段健康指数** `FSHI = w_l*S_l + w_m*S_m + w_h*S_h - Penalty`
- 默认权重: `w_l=0.40, w_m=0.35, w_h=0.25`
- 风险分级: EXCELLENT(80+) / NORMAL(60+) / WARNING(40+) / CRISIS(20+) / CRITICAL(<20)

**悲悯约束集** `C = { S in [0,1]^3 | S_l >= 0.3, S_m <= 0.8, S_h >= 0.2 }`
- 觉性炸弹将越界状态投影回可行域

## 实验脚本

| 实验 | 脚本 | 目的 |
|------|------|------|
| A | `experiment_A_baseline.py` | 基线验证：FSHI 计算 + 状态约束 |
| B | `experiment_B_ess.py` | ESS 推演：多路径策略选择 + 痛苦比较 |
| C | `experiment_C_l0_ess.py` | L0+ESS 联动：观测层驱动推演 |
| D | `experiment_D_guardian_short.py` | 守庙人短期：提案 + 投票 + 裁决 |
| E | `experiment_E_guardian_long.py` | 守庙人长期：多轮治理 + 信任衰减 |
| F | `experiment_F_frequency.py` | 频率经济：三频干预效果 |
| G | `experiment_G_threshold.py` | 阈值扫描：约束边界行为 |
| H | `experiment_H_stress.py` | 压力测试：极端状态 + 连续触发 |

## 测试

```bash
# 单元测试
python -m pytest tests -v

# 可复现性测试
python -m unittest tests.test_simulate_determinism -v

# 测试记录
ls test-records/2026-07-04-v0.3-candidate/
```

测试记录存放在 `test-records/` 目录下，按日期和版本归档。

## 依赖

- Python >= 3.10
- numpy >= 1.24.0
- pytest >= 8.0.0（用于运行测试；CI 会自动安装）

详见 `requirements.txt`。

## 路线图

- [x] v0.3.0-alpha — 候选包：7 模块 + 8 实验 + 单元测试 + 因果链报告
- [x] v0.3.1-alpha — 确定性仿真：`--seed` + golden sample + determinism test
- [x] Schema 文档 — scenario-input / simulation-output / risk-vector / runestone
- [x] v0.4.0-alpha — MetricAdapter + 电商客服适配器（CASE005）+ penalty + golden sample + MiniHub 两轮测试通过
- [ ] v0.5.0-alpha — REST API（薄封装，FastAPI）— rc2 修复，待 MiniHub 复测
- [ ] v0.6 — SQLite 持久化 + 审计库
- [ ] v0.7 — 行业 CASE 包（6 个行业）
- [ ] v1.0-beta — 可公开推荐试用版

完整路线图参见 [QPP Wiki](https://gitee.com/full-spectrum/qpp/wikis/Home)。

### Schema 文档

| Schema | 文件 |
|--------|------|
| Scenario Input | [docs/schema/scenario-input-schema.md](docs/schema/scenario-input-schema.md) |
| Simulation Output | [docs/schema/simulation-output-schema.md](docs/schema/simulation-output-schema.md) |
| RiskVector | [docs/schema/risk-vector-schema.md](docs/schema/risk-vector-schema.md) |
| Runestone | [docs/schema/runestone-schema.md](docs/schema/runestone-schema.md) |

### MetricAdapter（v0.4）

```python
from src.adapters.ecommerce_adapter import EcommerceCustomerServiceAdapter
from simulate import run_simulation

adapter = EcommerceCustomerServiceAdapter()
metrics = {
    "refund_rate": 0.15,
    "complaint_rate": 0.12,
    "promise_conflict_rate": 0.22,
    "knowledge_source_conflict_rate": 0.18,
    "manual_handoff_rate": 0.28,
    "appeal_success_rate": 0.25,
    "resolution_satisfaction": 0.48,
    "response_time_score": 0.62,
    "policy_clarity_score": 0.45,
}
scenario = adapter.to_scenario(metrics, simulation_id="CASE005_DEMO")
result = run_simulation(scenario, seed=42)
```

### REST API（v0.5-alpha）

v0.5 在 CLI 之上提供本地 HTTP API 薄封装，不修改引擎核心。

```bash
# 安装 API 依赖
pip install -e ".[api]"

# 启动服务（默认 127.0.0.1:8000）
python -m src.api.server

# API 文档
# http://127.0.0.1:8000/docs
```

4 个端点：

```bash
# 1. 健康检查
curl http://127.0.0.1:8000/api/v1/health

# 2. 仿真评估 — 直接模式
curl -X POST http://127.0.0.1:8000/api/v1/evaluate \
  -H "Content-Type: application/json" \
  -d '{"scenario": <scenario.json content>, "seed": 42}'

# 3. 仿真评估 — 适配器模式
curl -X POST http://127.0.0.1:8000/api/v1/evaluate \
  -H "Content-Type: application/json" \
  -d '{"industry": "ecommerce_customer_service", "metrics": {...}, "seed": 42}'

# 4. 符石生成
curl -X POST http://127.0.0.1:8000/api/v1/runestone \
  -H "Content-Type: application/json" \
  -d '{"decision": "W3", "reason": {"enterprise_id": "test", "rule_version": "v0.3"}, "risk_vector": {...}, "seed": 42}'

# 5. 决策查询
curl http://127.0.0.1:8000/api/v1/decisions/{decision_id}
```

**已知限制 (Known Limitations)：**
- 存储模式: volatile-memory（服务重启后所有记录丢失）
- 不做认证授权
- 不做持久化
- 不做生产级部署
- 默认绑定 127.0.0.1（非本地绑定时会打印警告）

更多示例见 [examples/api_curl_examples.sh](examples/api_curl_examples.sh)。

## 许可证

双协议开源许可：木兰宽松许可证第2版 (Mulan PSL v2) + Apache License 2.0。详见 [LICENSE](LICENSE)。

## 相关仓库

- [full-spectrum-ethics](https://github.com/blackswan-ai-immunity/full-spectrum-ethics) — 公开协议规范层
- [QPP Wiki](https://gitee.com/full-spectrum/qpp/wikis/Home) — 项目总控台
