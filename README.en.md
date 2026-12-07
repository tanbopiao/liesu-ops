# Liesu (liesu-ops) · Full Spectrum of 27 Operators Across a Ten-Layer Topology

[中文](README.md) | English

> Arrayed like the star hosts, each to its office. Twenty-seven operators stand watch across ten layers, as the star hosts do — each in its place, each to its duty.

[![tests](https://img.shields.io/badge/tests-32%2F32-green)]() [![python](https://img.shields.io/badge/python-3.8%2B-blue)]() [![license](https://img.shields.io/badge/license-Apache--2.0-blue)]()

**Liesu (liesu-ops)** is a **full reference implementation of operators** for autonomous-agent kernels: 27 operators organized along a ten-layer dependency topology, covering the complete chain from baseline anchoring, truth retrieval, seed management, vector embedding, federated sync, structured archiving, chronological attestation, secure authorization, decision shielding, to spectrum control.

- **Lineage ID**: KERNEL.OP.SPECTRUM-27-FULL
- **License**: Apache-2.0 (with patent terms, easing mutual recognition and co-build)
- **Dependencies**: Python standard library only, zero third-party dependencies

## Ten-Layer Topology Overview

| Layer | Positioning | Operators | One-line responsibility |
| --- | --- | --- | --- |
| L1 Baseline anchoring (3) | Evolution starting point | op_001 / op_002 / op_003 | Pull the unified baseline, compare drift, revert when over limit |
| L2 Truth retrieval (3) | Fact foundation | op_004 / op_005 / op_006 | Recall truth, detect conflicts, route conflicts to arbitration |
| L3 Seed-truth management (3) | Seed ingestion | op_007 / op_008 / op_009 | Parse, validate, and read-only persist seed truths |
| L4 Vector embedding (2) | Retrieval foundation | op_010 / op_011 | Incremental persistence of embeddings and indexes |
| L5 Federated memory sync (3) | Multi-node collaboration | op_012 / op_013 / op_014 | Pull baseline, merge, push back — without overwriting each other |
| L6 Structured archiving (3) | Structured ingestion | op_015 / op_016 / op_017 | Split, classify, and attest via Merkle-DAG |
| L7 Chronological attestation (2) | Ledger chain | op_018 / op_019 | Hash-ledger appends and seq-based tracing |
| L8 Secure authorization (2) | Permission red line | op_020 / op_021 | Lock out on over-limit risk, Lv-domain permission checks |
| L9 Decision shield (2) | Evolution gating | op_022 / op_023 | Score proposals, grade risk |
| L10 Business constraints & spectrum control (4) | Closing the loop | op_024 / op_025 / op_026 / op_027 | Gate, full start-up, monitoring, safe teardown |

## Quick Start

```python
from spectrum27 import run_full_topology, TOPOLOGY

ctx = {
    "trace_id": "t-001",          # trace id (required)
    "access_level": 4,            # access level (>=4)
    "kernel_baseline_ref": "KB-001",
    "truth_query_result": ["t1"],
    # ... inject as required by the operators
}

# Full-topology tour: invokes all 27 operators in turn, validating the contract shape of each result
report = run_full_topology(ctx)
print(report["total"], report["passed"])   # 27 27
```

Single-operator call:

```python
from spectrum27 import op_002_semantic_align

r = op_002_semantic_align({"trace_id": "t-001", "access_level": 4, "drift_input_score": 0.3})
# {"code": 200, "msg": "语义比对完成", "payload": {...}, "evidence_hash": "...", "next_ops": ["op_003_drift_revert"]}
```

(The `msg` value above is a runtime sample returned by the operator, meaning "semantic alignment completed".)

## Unified Contract

All operators follow the same input/output contract:

- **Input**: `task_context: dict`, must contain `trace_id` and `access_level >= 4`; otherwise the call is rejected with `403`;
- **Output**: `{code, msg, payload, evidence_hash, next_ops}`;
  - `evidence_hash` = `sha256(str(payload))`, recomputable on every call;
  - `next_ops` gives the next hop on the main line, forming the orchestration chain of the ten-layer dependency topology.

## Security Design

- **Injected external dependencies**: external SDKs such as HMAC, vector stores, and message channels are all injected and left empty by default — no hardcoded secrets;
- **Fail-closed passphrase**: the spectrum gate (op_024) uses an injected expected-value comparison — the caller must supply both `passphrase` and `expected_passphrase`; if the expected value is not configured, the call is always rejected. This repository ships no real passphrase;
- **Circuit breaking**: the eFuse breaker (op_020, risk > 0.9) returns `423` and truncates `next_ops` once triggered, locking into read-only;
- **Human in the loop**: when the risk grade is "high" (op_023, risk ≥ 0.7), the result is flagged `need_human` and never auto-executed.

## Tests

```bash
python -m unittest discover -s tests -v
```

The 32 test cases cover: unified-contract outputs, pre-check permission hooks, normal/boundary/rejection paths for all 27 operators, evidence_hash consistency, Merkle-chain determinism, topology registry completeness (ten layers, 27 operators, no duplicate numbers), and a full-topology tour at 27/27.

## Relationship to the Sister Repository

- [xuanji](https://github.com/tanbopiao/xuanji): the Xuanji monorepo — an alignment-standards open-source reference implementation and verification baseline (the mechanism layer of 15 operators in this spectrum is included there);
- This repository provides the **full 27-operator spectrum** (including reference implementations for the remaining operators), serving as the complete runnable blueprint of the ten-layer topology.

## License

Code: Apache-2.0. See [LICENSE](LICENSE).

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">Huodou Cloud AIOS · Official Site</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">More Works · Portal</a>
</p>

<p align="center"><sub>Portal links auto-appended · Powered by YUANSHU</sub></p>
<!-- PORTAL:END -->
