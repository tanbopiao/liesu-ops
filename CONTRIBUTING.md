# 贡献指南

感谢关注列宿。提交前请阅读以下约定。

## 项目纪律

- **零第三方依赖**：只使用 Python 标准库（Python 3.8+），不引入任何第三方包。
- **拓扑分层不可跳层**：27 枚算子按十层依赖拓扑组织，新增或修改算子须声明所属层，不得引入跨层反向依赖；层内职责一句话见 README 总览表。
- **契约形状优先**：每个算子的输入输出保持契约形状校验（`run_full_topology` 全拓扑巡游应保持 27/27 通过），形状变更属破坏性改动，须在提交说明中注明。

## 提交前自测

```bash
# 全量测试
python -m pytest tests/ -q

# 全拓扑巡游冒烟
python -c "from spectrum27 import run_full_topology; r = run_full_topology({'trace_id': 't-001', 'access_level': 4, 'kernel_baseline_ref': 'KB-001', 'truth_query_result': ['t1']}); print(r['total'], r['passed'])"
```

- 新增功能请附带对应测试；当前基线 32/32 全绿，提交不得引入回归。
- 涉及安全红线层（L8/L10）的改动须覆盖「放行 / 锁止 / 边界」三类路径。

## 提交约定

- 提交信息用一行说明改动内容，中文或英文均可。
- 不在提交中包含任何凭据、密钥或个人环境配置。
