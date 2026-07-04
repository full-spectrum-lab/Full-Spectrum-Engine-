#!/usr/bin/env python3
"""
全频谱协议 · MetricAdapter 基类
业务指标 → 文明状态 + 场景特征

v0.4 核心问题：
    survival / coordination / meaning / conflict_density / reversibility / diffusivity
    这些值从真实业务系统哪里来？如何清洗？如何映射到三频状态向量？

MetricAdapter 回答这个问题：
    输入：行业业务指标（合成或真实）
    输出：CivilizationState + ScenarioFeatures，可直接进入 run_simulation()
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

from ..core.state import CivilizationState


@dataclass
class ScenarioFeatures:
    """
    场景级特征，由业务指标推导，用于补充 simulate.py 的 scenario 配置。

    这些字段对应 Scenario Input Schema 中的同名字段：
    - conflict_density: 冲突密度 [0,1]
    - reversibility: 可逆性 [0,1]，值越高表示决策后果越难撤销
    - diffusivity: 扩散性 [0,1]，值越高表示风险越容易扩散
    """
    conflict_density: float = 0.0
    reversibility: float = 0.5
    diffusivity: float = 0.3

    def __post_init__(self):
        self.conflict_density = max(0.0, min(1.0, self.conflict_density))
        self.reversibility = max(0.0, min(1.0, self.reversibility))
        self.diffusivity = max(0.0, min(1.0, self.diffusivity))


class MetricAdapter(ABC):
    """
    行业指标适配器基类。

    子类需要实现 to_state() 方法，将行业业务指标映射为：
    1. CivilizationState (survival, coordination, meaning)
    2. ScenarioFeatures (conflict_density, reversibility, diffusivity)

    用法：
        adapter = EcommerceCustomerServiceAdapter()
        state, features = adapter.to_state(metrics)
        scenario = adapter.to_scenario(metrics, simulation_id="CASE005_DEMO")
        result = run_simulation(scenario, seed=42)
    """

    @property
    @abstractmethod
    def industry(self) -> str:
        """行业标识，如 'ecommerce'"""
        pass

    @property
    @abstractmethod
    def required_metrics(self) -> list:
        """必需的指标键名列表"""
        pass

    @property
    def optional_metrics(self) -> list:
        """可选的指标键名列表"""
        return []

    @abstractmethod
    def to_state(self, metrics: Dict[str, float]) -> tuple:
        """
        将业务指标映射为 (CivilizationState, ScenarioFeatures)。

        Args:
            metrics: 业务指标字典，键为指标名，值为 [0,1] 归一化值

        Returns:
            (CivilizationState, ScenarioFeatures)
        """
        pass

    def to_scenario(
        self,
        metrics: Dict[str, float],
        simulation_id: Optional[str] = None,
        input_query: Optional[str] = None,
        sensitivity_level: str = "medium",
        enterprise_id: str = "default",
        rule_version: str = "v0.3",
        weights: Optional[Dict[str, float]] = None,
        ess_horizon: int = 5,
        ess_candidates: int = 10,
    ) -> dict:
        """
        将业务指标转换为完整的 scenario dict，可直接传入 run_simulation()。

        Args:
            metrics: 业务指标字典
            simulation_id: 仿真 ID
            input_query: 场景描述
            sensitivity_level: 敏感度等级
            enterprise_id: 企业 ID
            rule_version: 规则版本
            weights: FSHI 权重
            ess_horizon: ESS 推演步数
            ess_candidates: ESS 候选路径数

        Returns:
            scenario dict，兼容 simulate.py 的 run_simulation()
        """
        state, features = self.to_state(metrics)

        if weights is None:
            weights = {"survival": 0.40, "coordination": 0.35, "meaning": 0.25}

        scenario = {
            "simulation_id": simulation_id or f"SIM-{self.industry.upper()}-ADAPTED",
            "input_query": input_query or f"MetricAdapter({self.industry}) auto-generated scenario",
            "sensitivity_level": sensitivity_level,
            "enterprise_id": enterprise_id,
            "rule_version": rule_version,
            "initial_state": {
                "survival": round(state.survival, 4),
                "coordination": round(state.coordination, 4),
                "meaning": round(state.meaning, 4),
            },
            "weights": weights,
            "ess_horizon": ess_horizon,
            "ess_candidates": ess_candidates,
            "conflict_density": round(features.conflict_density, 4),
            "reversibility": round(features.reversibility, 4),
            "diffusivity": round(features.diffusivity, 4),
            # 元数据：记录适配器来源
            "_adapter": {
                "industry": self.industry,
                "input_metrics": metrics,
            },
        }

        return scenario

    def validate_metrics(self, metrics: Dict[str, float]) -> list:
        """
        校验指标字典是否包含所有必需字段。

        Returns:
            缺失字段列表（空列表表示校验通过）
        """
        missing = []
        for key in self.required_metrics:
            if key not in metrics:
                missing.append(key)
        return missing
