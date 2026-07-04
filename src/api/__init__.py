"""
Full Spectrum Engine — REST API Package (v0.5-alpha)

薄封装层：在 v0.4 核心引擎之上提供本地 HTTP API，不修改引擎核心。

端点：
    GET  /api/v1/health              — 健康检查
    POST /api/v1/evaluate            — 仿真评估
    POST /api/v1/runestone           — 符石生成
    GET  /api/v1/decisions/{id}      — 决策记录查询

约束：
    - 本地优先 (默认 127.0.0.1)
    - 内存 volatile (重启丢失)
    - API body 严格兼容 CLI 输出
    - 元信息走 HTTP headers
    - 不做认证 / 持久化 / SaaS / 协议网络
"""

__version__ = "0.5.0-alpha-rc1"
