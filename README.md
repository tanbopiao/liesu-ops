# 列宿 liesu-ops · 27算子十层拓扑全量谱

[中文](README.md) | English

> 星槎布列，各司其役。二十七枚算子如列宿分守十层，各居其位、各司其职。

[![tests](https://img.shields.io/badge/tests-32%2F32-green)]() [![python](https://img.shields.io/badge/python-3.8%2B-blue)]() [![license](https://img.shields.io/badge/license-Apache--2.0-blue)]()

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
**列宿（liesu-ops）** 是一套面向自治智能体内核的**算子全量参考实现**：27 枚算子按十层依赖拓扑组织，覆盖从基线锚定、真值检索、种子管理、向量嵌入、联邦同步、结构化归档、时序存证、安全确权、决策护盾到频谱控制的完整链路。

- **谱系标识**：KERNEL.OP.SPECTRUM-27-FULL
- **许可**：Apache-2.0（含专利条款，利于互认与共建）
- **依赖**：仅 Python 标准库，零第三方依赖

## 十层拓扑总览

| 层 | 定位 | 算子 | 职责一句话 |
| --- | --- | --- | --- |
| L1 基线锚定层（3） | 进化起点 | op_001 / op_002 / op_003 | 拉取统一基线，比对漂移，超限回正 |
| L2 真值检索层（3） | 事实底座 | op_004 / op_005 / op_006 | 召回真值、查冲突、冲突进仲裁 |
| L3 种子真值管理层（3） | 种子入库 | op_007 / op_008 / op_009 | 种子真值解析、校验、只读固化 |
| L4 向量嵌入层（2） | 检索底座 | op_010 / op_011 | 嵌入与索引增量落库 |
| L5 联邦记忆同步层（3） | 多节点协同 | op_012 / op_013 / op_014 | 拉基线、合并、回推，互不覆盖 |
| L6 结构化归档层（3） | 结构入库 | op_015 / op_016 / op_017 | 拆分、归类、Merkle-DAG 存证 |
| L7 时序存证层（2） | 账本链 | op_018 / op_019 | 哈希账本追加与 seq 溯源 |
| L8 安全确权层（2） | 权限红线 | op_020 / op_021 | 风险超限锁止、Lv 域权限校验 |
| L9 决策护盾层（2） | 进化门控 | op_022 / op_023 | 方案打分、风险分级 |
| L10 业务约束与频谱控制层（4） | 收口 | op_024 / op_025 / op_026 / op_027 | 门禁、全量拉起、监控、安全回收 |

## 快速开始

```python
from spectrum27 import run_full_topology, TOPOLOGY

ctx = {
    "trace_id": "t-001",          # 链路追踪号（必填）
    "access_level": 4,            # 权限等级（>=4）
    "kernel_baseline_ref": "KB-001",
    "truth_query_result": ["t1"],
    # ... 按算子需要注入
}

# 全拓扑巡游：27算子逐一调用，返回契约形状校验结果
report = run_full_topology(ctx)
print(report["total"], report["passed"])   # 27 27
```

单算子调用：

```python
from spectrum27 import op_002_semantic_align

r = op_002_semantic_align({"trace_id": "t-001", "access_level": 4, "drift_input_score": 0.3})
# {"code": 200, "msg": "语义比对完成", "payload": {...}, "evidence_hash": "...", "next_ops": ["op_003_drift_revert"]}
```

## 统一契约

所有算子遵循同一出入参契约：

- **入参**：`task_context: dict`，须含 `trace_id` 与 `access_level >= 4`，否则一律 `403` 拒绝；
- **出参**：`{code, msg, payload, evidence_hash, next_ops}`；
  - `evidence_hash` = `sha256(str(payload))`，逐次可复算；
  - `next_ops` 给出主线下一跳，形成十层依赖拓扑的编排链。

## 安全设计

- **注入式外部依赖**：HMAC、向量库、消息通道等外部 SDK 全部注入式留空，无硬编码密钥；
- **口令 fail-closed**：频谱门禁（op_024）采用注入式期望值比对——调用方须同时提供 `passphrase` 与 `expected_passphrase`，期望值未配置时一律拒绝，本仓不内置任何真实口令；
- **熔断断链**：eFuse 熔断（op_020，风险 > 0.9）触发后返回 `423` 并截断 `next_ops`，只读锁止；
- **人在回路**：风险分级为「高」（op_023，风险 ≥ 0.7）时标记 `need_human`，不自动执行。

## 测试

```bash
python -m unittest discover -s tests -v
```

32 条用例覆盖：统一契约出参、前置权限钩子、27 算子正常/边界/拒绝路径、evidence_hash 一致性、Merkle 链确定性、拓扑注册表完整性（十层 27 算子无重号）、全拓扑巡游 27/27。

## 与姊妹仓的关系

- [xuanji](https://github.com/tanbopiao/xuanji)：璇玑总仓——标准对齐的开源参考实现与验证基准（本谱 15 枚算子的机制层已收录其中）；
- 本仓提供 **27 算子全量谱**（含内部算子的参考实现），作为十层拓扑的完整可运行底稿。

## 许可

代码：Apache-2.0。详见 [LICENSE](LICENSE)。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is liesu-ops?**
列宿 liesu-ops · 27算子十层拓扑全量谱 (liesu-ops) — python from spectrum27 import run_full_topology, TOPOLOGY. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
