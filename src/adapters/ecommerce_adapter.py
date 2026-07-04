#!/usr/bin/env python3
"""
全频谱协议 · 电商客服 MetricAdapter
对应 CASE005：电商 AI 客服知识源冲突样例

将电商客服业务指标映射为引擎可用的 CivilizationState + ScenarioFeatures。

映射逻辑参考 CASE005 的全频谱解释层：
    - 生存层 (S_l)：退款率、投诉率、响应时间 — 基本运营稳定性
    - 协调层 (S_m)：承诺冲突率、知识源冲突率、人工转接率 — 信任与协作
    - 意义层 (S_h)：申诉成功率、解决满意度、规则清晰度 — 公平性与方向感
"""

from typing import Dict, Tuple
from .metric_adapter import MetricAdapter, ScenarioFeatures
from ..core.state import CivilizationState


class EcommerceCustomerServiceAdapter(MetricAdapter):
    """
    电商客服 MetricAdapter。

    锚点：CASE005（电商 AI 客服知识源冲突）
    定位：不接真实企业数据，使用合成业务指标验证映射逻辑。

    用法：
        adapter = EcommerceCustomerServiceAdapter()
        metrics = {
            "refund_rate": 0.12,
            "complaint_rate": 0.08,
            "promise_conflict_rate": 0.18,
            "knowledge_source_conflict_rate": 0.15,
            "manual_handoff_rate": 0.22,
            "appeal_success_rate": 0.31,
            "resolution_satisfaction": 0.65,
            "response_time_score": 0.80,
            "policy_clarity_score": 0.72,
        }
        state, features = adapter.to_state(metrics)
        scenario = adapter.to_scenario(metrics, simulation_id="CASE005_DEMO")
        result = run_simulation(scenario, seed=42)
    """

    @property
    def industry(self) -> str:
        return "ecommerce_customer_service"

    @property
    def required_metrics(self) -> list:
        return [
            "refund_rate",
            "complaint_rate",
            "promise_conflict_rate",
            "knowledge_source_conflict_rate",
            "manual_handoff_rate",
            "appeal_success_rate",
            "resolution_satisfaction",
            "response_time_score",
            "policy_clarity_score",
        ]

    @property
    def optional_metrics(self) -> list:
        return [
            "repeat_complaint_rate",
            "ai_error_rate",
            "escalation_rate",
        ]

    def to_state(self, metrics: Dict[str, float]) -> Tuple[CivilizationState, ScenarioFeatures]:
        """
        将电商客服业务指标映射为引擎状态。

        所有输入指标应为 [0,1] 归一化值：
        - 比率类指标（如 refund_rate）：原始比率，越高越差
        - 评分类指标（如 resolution_satisfaction）：[0,1] 评分，越高越好

        映射方向：
        - 高 refund_rate / complaint_rate → 低 survival
        - 高 promise_conflict_rate / knowledge_source_conflict_rate → 低 coordination
        - 高 appeal_success_rate / resolution_satisfaction → 高 meaning
        """
        # === 生存层 S_l ===
        # 退款率和投诉率越高，生存层越低
        # 响应时间评分越高（响应快），生存层越高
        survival = 1.0 - (
            self._clamp(metrics.get("refund_rate", 0.10)) * 0.35 +
            self._clamp(metrics.get("complaint_rate", 0.05)) * 0.40 +
            (1.0 - self._clamp(metrics.get("response_time_score", 0.80))) * 0.25
        )

        # === 协调层 S_m ===
        # 承诺冲突和知识源冲突越高，协调层越低
        # 人工转接率越高，说明 AI 自主协调能力越弱
        coordination = 1.0 - (
            self._clamp(metrics.get("promise_conflict_rate", 0.10)) * 0.45 +
            self._clamp(metrics.get("knowledge_source_conflict_rate", 0.10)) * 0.35 +
            self._clamp(metrics.get("manual_handoff_rate", 0.15)) * 0.20
        )

        # === 意义层 S_h ===
        # 申诉成功率、解决满意度、规则清晰度越高，意义层越高
        meaning = (
            self._clamp(metrics.get("appeal_success_rate", 0.30)) * 0.30 +
            self._clamp(metrics.get("resolution_satisfaction", 0.60)) * 0.35 +
            self._clamp(metrics.get("policy_clarity_score", 0.70)) * 0.35
        )

        # === 场景特征 ===
        # 冲突密度：知识源冲突 + 承诺冲突
        conflict_density = min(1.0,
            self._clamp(metrics.get("knowledge_source_conflict_rate", 0.10)) +
            self._clamp(metrics.get("promise_conflict_rate", 0.10))
        )

        # 可逆性：承诺冲突越高，AI 已做出的承诺越难撤回
        # （用户已经期待退款+优惠券，撤回承诺会导致信任崩溃）
        reversibility = min(1.0,
            self._clamp(metrics.get("promise_conflict_rate", 0.10)) * 2.0
        )

        # 扩散性：投诉率越高，负面口碑扩散越快
        # 乘以放大系数 3.0 模拟社交媒体传播效应
        diffusivity = min(1.0,
            self._clamp(metrics.get("complaint_rate", 0.05)) * 3.0
        )

        state = CivilizationState(
            survival=survival,
            coordination=coordination,
            meaning=meaning,
        )

        features = ScenarioFeatures(
            conflict_density=conflict_density,
            reversibility=reversibility,
            diffusivity=diffusivity,
        )

        return state, features

    @staticmethod
    def _clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
        """将值限制在 [lo, hi] 区间"""
        return max(lo, min(hi, float(value)))


# 便捷函数
def adapt_ecommerce_metrics(metrics: Dict[str, float]) -> dict:
    """
    快捷函数：电商指标 → scenario dict

    >>> from src.adapters.ecommerce_adapter import adapt_ecommerce_metrics
    >>> scenario = adapt_ecommerce_metrics({"refund_rate": 0.12, ...})
    >>> from simulate import run_simulation
    >>> result = run_simulation(scenario, seed=42)
    """
    adapter = EcommerceCustomerServiceAdapter()
    return adapter.to_scenario(metrics)
