#!/usr/bin/env python3
"""
Full Spectrum Engine API — 路由定义

4 个端点：
    GET  /api/v1/health              — 健康检查
    POST /api/v1/evaluate            — 仿真评估（直接模式 + 适配器模式）
    POST /api/v1/runestone           — 独立符石生成
    GET  /api/v1/decisions/{id}      — 决策记录查询（内存 volatile）

工程约束：
    - API body 严格兼容 CLI 输出（无 envelope）(P1-1)
    - 元信息走 HTTP headers (P1-1)
    - decision_id 与 runestone_id 严格区分 (P0-1)
    - 错误码统一 422/404/500 (P1-2)
    - risk_vector 校验失败返回 422，不裸 500 (P1-3)
    - include_input_metrics 默认 false (P1-5)
"""

import hashlib
import json
import os
import sys
import time
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse

from .models import EvaluateRequest, RunestoneRequest, HealthResponse
from .registry import get_registry

# 确保项目根目录在 sys.path 中，以便导入 simulate.py
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from simulate import run_simulation  # noqa: E402
from src.bridge.runestone import Runestone, RiskVector, ReasonField  # noqa: E402

router = APIRouter(prefix="/api/v1", tags=["v0.5-alpha"])

# API 版本标识
API_VERSION = "0.5.0-alpha-rc1"
ENGINE_VERSION = "0.4.0-alpha"

# 风险向量必需字段（与 RiskVector.to_dict() 一致）
RISK_VECTOR_FIELDS = [
    "survival_impact",
    "trust_impact",
    "meaning_impact",
    "reversibility",
    "explainability",
    "diffusivity",
    "urgency",
    "uncertainty",
]


# ============================================================
# 辅助函数
# ============================================================

def _generate_decision_id(scenario: dict, seed: int) -> str:
    """
    基于场景内容和种子生成确定性 decision_id (P0-1)。

    decision_id 是 API 层的评估记录 ID，与 runestone_id（审计令牌 ID）严格区分。
    同一 scenario + seed 总是生成相同的 decision_id，保证可复现。
    """
    payload = json.dumps(
        {"scenario": scenario, "seed": seed},
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")
    return f"DEC_{hashlib.sha256(payload).hexdigest()[:16]}"


def _set_metadata_headers(response: Response, decision_id: Optional[str] = None) -> None:
    """
    在响应上设置 API 元信息 headers (P1-1)。

    这些信息不放入 body，确保 API body 能与 CLI 输出做 diff。
    """
    response.headers["X-Storage-Mode"] = "volatile-memory"
    response.headers["X-Full-Spectrum-Notice"] = "local-dev-only"
    response.headers["X-Production-Ready"] = "false"
    if decision_id:
        response.headers["X-Decision-Id"] = decision_id


def _validate_risk_vector(rv_dict: dict) -> None:
    """
    校验风险向量字典 (P1-3)。

    缺少必需字段时抛出 422，而不是让 RiskVector 构造函数抛裸 500。
    """
    missing = [f for f in RISK_VECTOR_FIELDS if f not in rv_dict]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid risk_vector: missing fields: {missing}. Required fields: {RISK_VECTOR_FIELDS}",
        )
    # 校验值类型
    for field in RISK_VECTOR_FIELDS:
        val = rv_dict[field]
        if not isinstance(val, (int, float)):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid risk_vector: field '{field}' must be a number, got {type(val).__name__}",
            )


# ============================================================
# 端点 1: GET /api/v1/health
# ============================================================

@router.get("/health", response_model=HealthResponse)
async def health(request: Request, response: Response):
    """
    健康检查端点。

    无需外部网络和仿真输入即可返回 200。
    返回已注册适配器列表、存储模式、网络暴露级别。
    """
    registry = get_registry()
    _set_metadata_headers(response)

    # 判断网络暴露级别
    app = request.app
    host = getattr(app.state, "bind_host", "127.0.0.1")
    network_exposure = "local" if host in ("127.0.0.1", "localhost") else "non-local"

    return HealthResponse(
        status="ok",
        version=API_VERSION,
        engine_version=ENGINE_VERSION,
        registered_adapters=registry.list_industries(),
        storage_mode="memory",
        network_exposure=network_exposure,
    )


# ============================================================
# 端点 2: POST /api/v1/evaluate
# ============================================================

@router.post("/evaluate")
async def evaluate(req: EvaluateRequest, request: Request, response: Response):
    """
    仿真评估端点。

    支持两种模式：
    1. 直接模式：传入完整 scenario dict
    2. 适配器模式：传入 industry + metrics

    响应 body 严格等于 run_simulation() 的原始输出，与 CLI 完全兼容。
    decision_id 通过 X-Decision-Id header 返回 (P0-1, P1-1)。
    """
    registry = get_registry()

    # 验证：两种模式必须且只能选一种
    has_scenario = req.scenario is not None
    has_adapter = req.industry is not None and req.metrics is not None

    if has_scenario and has_adapter:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Cannot use both 'scenario' (direct mode) and 'industry'+'metrics' (adapter mode). Choose one.",
        )

    if not has_scenario and not has_adapter:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Must provide either 'scenario' (direct mode) or 'industry'+'metrics' (adapter mode).",
        )

    # 构建场景
    if has_scenario:
        # 直接模式：使用传入的 scenario dict
        scenario = req.scenario
    else:
        # 适配器模式：通过 MetricAdapter 构建 scenario
        adapter = registry.get(req.industry)
        if adapter is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Unregistered adapter: '{req.industry}'. Registered adapters: {registry.list_industries()}",
            )

        # 校验必需指标
        missing = adapter.validate_metrics(req.metrics)
        if missing:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Missing required metrics for '{req.industry}': {missing}. Required: {adapter.required_metrics}",
            )

        # 构建 scenario（include_input_metrics 默认 false，P1-5 隐私最小化）
        scenario = adapter.to_scenario(
            req.metrics,
            simulation_id=req.simulation_id,
            input_query=req.input_query,
            sensitivity_level=req.sensitivity_level,
            enterprise_id=req.enterprise_id,
            rule_version=req.rule_version,
            include_input_metrics=req.include_input_metrics,
        )

    # 执行仿真
    try:
        result = run_simulation(scenario, seed=req.seed)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Simulation error: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal simulation error: {str(e)}",
        )

    # 生成 decision_id（P0-1：与 runestone_id 严格区分）
    decision_id = _generate_decision_id(scenario, req.seed)

    # 缓存结果到内存（volatile，重启丢失）
    app = request.app
    if not hasattr(app.state, "decisions"):
        app.state.decisions = {}
        app.state.runestone_index = {}

    app.state.decisions[decision_id] = result

    # 建立反向索引：runestone_id → decision_id
    runestone_id = result.get("runestone", {}).get("runestone_id")
    if runestone_id:
        app.state.runestone_index[runestone_id] = decision_id

    # 设置元信息 headers（P1-1：元信息走 headers，不放入 body）
    _set_metadata_headers(response, decision_id=decision_id)

    # 返回原始仿真结果（严格兼容 CLI，无 envelope）
    return result


# ============================================================
# 端点 3: POST /api/v1/runestone
# ============================================================

@router.post("/runestone")
async def create_runestone(req: RunestoneRequest, request: Request, response: Response):
    """
    独立符石生成端点。

    不经过完整仿真流程，直接根据输入创建符石审计令牌。
    响应 body 等于 Runestone.to_dict() 的输出。
    """
    # 校验 reason 字段
    if "enterprise_id" not in req.reason or "rule_version" not in req.reason:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="reason must contain 'enterprise_id' and 'rule_version' fields.",
        )

    # 校验 risk_vector (P1-3：校验失败返回 422，不裸 500)
    _validate_risk_vector(req.risk_vector)

    # 构建对象
    try:
        reason_field = ReasonField(
            enterprise_id=req.reason["enterprise_id"],
            rule_version=req.reason["rule_version"],
        )
        risk_vector = RiskVector(**req.risk_vector)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to construct runestone components: {str(e)}",
        )

    # 生成确定性 runestone_id（如果 seed 提供）
    import numpy as np
    np.random.seed(req.seed)

    runestone_id = None
    if req.seed is not None:
        # 使用确定性 ID 生成
        payload = json.dumps(
            {
                "decision": req.decision,
                "reason": str(reason_field),
                "risk_vector": risk_vector.to_dict(),
                "seed": req.seed,
            },
            ensure_ascii=False,
            sort_keys=True,
        ).encode("utf-8")
        runestone_id = f"RS_{hashlib.sha256(payload).hexdigest()[:16]}"

    # 确定性时间戳
    from simulate import DETERMINISTIC_UNIX_TS
    timestamp = DETERMINISTIC_UNIX_TS + float(req.seed)

    runestone = Runestone.create(
        decision=req.decision,
        reason=str(reason_field),
        risk_vector=risk_vector,
        parent=req.parent_runestone,
        agents=req.agent_trail,
        ess_data=req.ess_snapshot,
        runestone_id=runestone_id,
        timestamp=timestamp,
    )

    _set_metadata_headers(response)

    return runestone.to_dict()


# ============================================================
# 端点 4: GET /api/v1/decisions/{decision_id}
# ============================================================

@router.get("/decisions/{decision_id}")
async def get_decision(decision_id: str, request: Request, response: Response):
    """
    决策记录查询端点。

    从内存缓存中查询之前的评估结果。
    ⚠️ 内存 volatile：服务重启后所有记录丢失。
    """
    app = request.app
    decisions = getattr(app.state, "decisions", {})

    if decision_id not in decisions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Decision '{decision_id}' not found. It may have been lost due to service restart (volatile memory storage).",
        )

    result = decisions[decision_id]
    _set_metadata_headers(response, decision_id=decision_id)

    # 返回缓存的原始结果（与 /evaluate 响应一致）
    return result
