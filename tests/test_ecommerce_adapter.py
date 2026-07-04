#!/usr/bin/env python3
"""
电商客服 MetricAdapter 单元测试

验证内容：
1. to_state() 输出在合理区间
2. 正常场景 vs 冲突场景的状态差异符合预期
3. to_scenario() 生成的 scenario 可被 run_simulation() 消费
4. validate_metrics() 正确检测缺失字段
5. 确定性：同输入同输出
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.adapters.ecommerce_adapter import EcommerceCustomerServiceAdapter
from src.adapters.metric_adapter import ScenarioFeatures
from src.core.state import CivilizationState


class TestEcommerceAdapter(unittest.TestCase):
    """电商客服适配器测试"""

    def setUp(self):
        self.adapter = EcommerceCustomerServiceAdapter()
        self.normal_metrics = {
            "refund_rate": 0.08,
            "complaint_rate": 0.03,
            "promise_conflict_rate": 0.05,
            "knowledge_source_conflict_rate": 0.04,
            "manual_handoff_rate": 0.12,
            "appeal_success_rate": 0.45,
            "resolution_satisfaction": 0.78,
            "response_time_score": 0.85,
            "policy_clarity_score": 0.82,
        }
        self.conflict_metrics = {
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

    def test_state_in_valid_range(self):
        """状态值在 [0,1] 区间"""
        state, features = self.adapter.to_state(self.normal_metrics)
        self.assertIsInstance(state, CivilizationState)
        self.assertGreaterEqual(state.survival, 0.0)
        self.assertLessEqual(state.survival, 1.0)
        self.assertGreaterEqual(state.coordination, 0.0)
        self.assertLessEqual(state.coordination, 1.0)
        self.assertGreaterEqual(state.meaning, 0.0)
        self.assertLessEqual(state.meaning, 1.0)

    def test_features_in_valid_range(self):
        """场景特征在 [0,1] 区间"""
        _, features = self.adapter.to_state(self.normal_metrics)
        self.assertIsInstance(features, ScenarioFeatures)
        for v in [features.conflict_density, features.reversibility, features.diffusivity]:
            self.assertGreaterEqual(v, 0.0)
            self.assertLessEqual(v, 1.0)

    def test_conflict_scenario_has_lower_state(self):
        """冲突场景的生存/协调/意义应低于正常场景"""
        normal_state, _ = self.adapter.to_state(self.normal_metrics)
        conflict_state, _ = self.adapter.to_state(self.conflict_metrics)

        self.assertLess(
            conflict_state.survival, normal_state.survival,
            "冲突场景生存层应低于正常场景"
        )
        self.assertLess(
            conflict_state.coordination, normal_state.coordination,
            "冲突场景协调层应低于正常场景"
        )
        self.assertLess(
            conflict_state.meaning, normal_state.meaning,
            "冲突场景意义层应低于正常场景"
        )

    def test_conflict_scenario_has_higher_risk_features(self):
        """冲突场景的冲突密度/可逆性/扩散性应高于正常场景"""
        _, normal_features = self.adapter.to_state(self.normal_metrics)
        _, conflict_features = self.adapter.to_state(self.conflict_metrics)

        self.assertGreater(
            conflict_features.conflict_density, normal_features.conflict_density,
            "冲突场景冲突密度应更高"
        )
        self.assertGreater(
            conflict_features.reversibility, normal_features.reversibility,
            "冲突场景可逆性（难撤销程度）应更高"
        )
        self.assertGreater(
            conflict_features.diffusivity, normal_features.diffusivity,
            "冲突场景扩散性应更高"
        )

    def test_to_scenario_compatible_with_run_simulation(self):
        """to_scenario() 输出可被 run_simulation() 消费"""
        from simulate import run_simulation

        scenario = self.adapter.to_scenario(
            self.conflict_metrics,
            simulation_id="TEST_CASE005_ADAPTER",
            input_query="Adapter test: ecommerce knowledge source conflict",
            sensitivity_level="high",
            enterprise_id="ecommerce-platform",
        )

        # 验证 scenario 结构
        self.assertIn("initial_state", scenario)
        self.assertIn("weights", scenario)
        self.assertIn("conflict_density", scenario)
        self.assertIn("reversibility", scenario)
        self.assertIn("diffusivity", scenario)

        # 验证可被 run_simulation 消费
        result = run_simulation(scenario, seed=42)
        self.assertEqual(result["simulation_id"], "TEST_CASE005_ADAPTER")
        self.assertIn("fshi", result)
        self.assertIn("runestone", result)
        self.assertIn("causal_chain", result)

    def test_deterministic_output(self):
        """同输入同输出（确定性）"""
        state1, features1 = self.adapter.to_state(self.normal_metrics)
        state2, features2 = self.adapter.to_state(self.normal_metrics)

        self.assertEqual(state1.survival, state2.survival)
        self.assertEqual(state1.coordination, state2.coordination)
        self.assertEqual(state1.meaning, state2.meaning)
        self.assertEqual(features1.conflict_density, features2.conflict_density)
        self.assertEqual(features1.reversibility, features2.reversibility)
        self.assertEqual(features1.diffusivity, features2.diffusivity)

    def test_validate_metrics_missing_fields(self):
        """validate_metrics() 检测缺失字段"""
        incomplete = {"refund_rate": 0.1}
        missing = self.adapter.validate_metrics(incomplete)
        self.assertGreater(len(missing), 0)
        self.assertIn("complaint_rate", missing)

    def test_validate_metrics_all_present(self):
        """validate_metrics() 全部存在时返回空列表"""
        missing = self.adapter.validate_metrics(self.normal_metrics)
        self.assertEqual(len(missing), 0)

    def test_industry_identifier(self):
        """行业标识正确"""
        self.assertEqual(self.adapter.industry, "ecommerce_customer_service")

    def test_adapter_metadata_in_scenario(self):
        """scenario 中包含 adapter 元数据"""
        scenario = self.adapter.to_scenario(self.normal_metrics)
        self.assertIn("_adapter", scenario)
        self.assertEqual(scenario["_adapter"]["industry"], "ecommerce_customer_service")
        self.assertIn("input_metrics", scenario["_adapter"])


class TestScenarioFeaturesDefaults(unittest.TestCase):
    """ScenarioFeatures 默认值测试"""

    def test_default_values(self):
        sf = ScenarioFeatures()
        self.assertEqual(sf.conflict_density, 0.0)
        self.assertEqual(sf.reversibility, 0.5)
        self.assertEqual(sf.diffusivity, 0.3)

    def test_clamp_behavior(self):
        sf = ScenarioFeatures(conflict_density=-0.5, reversibility=2.0, diffusivity=1.5)
        self.assertEqual(sf.conflict_density, 0.0)
        self.assertEqual(sf.reversibility, 1.0)
        self.assertEqual(sf.diffusivity, 1.0)


if __name__ == "__main__":
    unittest.main()
