#!/usr/bin/env python3
# ============================================================
# 列宿 27算子全量谱正式测试（test_spectrum27.py）
# 被测：spectrum27（KERNEL.OP.SPECTRUM-27-FULL）
# 覆盖：统一契约出参、前置权限钩子、27算子正常/边界/拒绝路径、
#       evidence_hash 一致性、拓扑注册表完整性、全拓扑巡游
# 纪律：只测真实行为，不造逻辑；只增不覆盖。
# ============================================================
import unittest

from spectrum27 import (
    calc_sha256, base_pre_check, TOPOLOGY, run_full_topology,
    op_001_kernel_baseline_load, op_002_semantic_align, op_003_drift_revert,
    op_004_truth_retrieve, op_005_truth_consistency, op_006_truth_arbitrate,
    op_007_seed_truth_parse, op_008_seed_validate, op_009_seed_lock,
    op_010_embedding_gen, op_011_vec_index_upsert,
    op_012_federation_pull, op_013_federation_merge, op_014_federation_push,
    op_015_struct_split, op_016_meta_classify, op_017_merkle_append,
    op_018_ledger_append, op_019_seq_trace,
    op_020_efuse_fuse, op_021_permission_attest,
    op_022_plan_evaluate, op_023_risk_grade,
    op_024_spectrum_gate, op_025_topology_raise, op_026_runtime_monitor,
    op_027_safe_recall,
)

PASSPHRASE = "test-passphrase-0001"


def ctx_ok(**kw):
    c = {"trace_id": "t-test-001", "access_level": 4}
    c.update(kw)
    return c


ALL_OPS = [v for ops in TOPOLOGY.values() for v in ops]


class TestContract(unittest.TestCase):
    # ---------- 公共契约 ----------
    def test_topology_registry_complete(self):
        self.assertEqual(len(TOPOLOGY), 10)          # 十层
        self.assertEqual(len(ALL_OPS), 27)           # 27算子
        self.assertEqual(len(set(ALL_OPS)), 27)      # 无重号

    def test_evidence_hash_contract(self):
        r = op_004_truth_retrieve(ctx_ok(truth_query_result=["a", "b"]))
        self.assertEqual(r["evidence_hash"], calc_sha256(str(r["payload"])))
        for k in ("code", "msg", "payload", "evidence_hash", "next_ops"):
            self.assertIn(k, r)

    def test_precheck_gate(self):
        self.assertFalse(base_pre_check({"access_level": 4})["ok"])        # 无 trace
        self.assertFalse(base_pre_check({"trace_id": "x"})["ok"])          # 无权限
        self.assertTrue(base_pre_check({"trace_id": "x", "access_level": 4})["ok"])
        self.assertFalse(base_pre_check(ctx_ok(), require_lv=5)["ok"])     # 阈值不足

    def test_all_ops_deny_without_trace(self):
        for name in ALL_OPS:
            fn = globals().get(name) if isinstance(globals().get(name), object) else None
        import spectrum27
        for name in ALL_OPS:
            r = getattr(spectrum27, name)({"access_level": 4})
            self.assertEqual(r["code"], 403, name)


class TestL1Baseline(unittest.TestCase):
    def test_op01_baseline(self):
        with self.assertRaises(KeyError):                                      # 缺基线即缺参
            op_001_kernel_baseline_load(ctx_ok())
        r = op_001_kernel_baseline_load(ctx_ok(kernel_baseline_ref="KB-001"))
        self.assertEqual(r["code"], 200)
        self.assertEqual(r["next_ops"], ["op_002_semantic_align"])

    def test_op02_drift_threshold(self):
        below = op_002_semantic_align(ctx_ok(drift_input_score=0.25))
        self.assertFalse(below["payload"]["is_overflow"])                      # 阈值不溢出
        self.assertEqual(below["next_ops"], ["op_004_truth_retrieve"])
        above = op_002_semantic_align(ctx_ok(drift_input_score=0.26))
        self.assertTrue(above["payload"]["is_overflow"])
        self.assertEqual(above["next_ops"], ["op_003_drift_revert"])

    def test_op03_revert(self):
        with self.assertRaises(KeyError):                                      # 缺原上下文即缺参
            op_003_drift_revert(ctx_ok())
        r = op_003_drift_revert(ctx_ok(raw_context="raw-state-abc"))
        self.assertEqual(r["code"], 200)
        self.assertIn("raw-state", r["payload"]["restored"])


class TestL2Truth(unittest.TestCase):
    def test_op04_retrieve(self):
        r = op_004_truth_retrieve(ctx_ok(truth_query_result=["t1", "t2", "t3"]))
        self.assertEqual(r["payload"]["count"], 3)

    def test_op05_conflict_branch(self):
        clean = op_005_truth_consistency(ctx_ok())
        self.assertEqual(clean["next_ops"], ["op_007_seed_truth_parse"])
        conflict = op_005_truth_consistency(ctx_ok(conflict_flag=True, conflict_items=["x"]))
        self.assertEqual(conflict["next_ops"], ["op_006_truth_arbitrate"])

    def test_op06_arbitrate(self):
        r = op_006_truth_arbitrate(ctx_ok(arbitrate_result="consensus-A"))
        self.assertEqual(r["payload"]["consensus"], "consensus-A")


class TestL3Seed(unittest.TestCase):
    def test_op07_parse(self):
        r = op_007_seed_truth_parse(ctx_ok(seed_raw="SEED-XYZ"))
        self.assertIn("SEED", r["payload"]["seed"])

    def test_op08_validate_branch(self):
        ok = op_008_seed_validate(ctx_ok(seed_valid=True))
        self.assertEqual(ok["next_ops"], ["op_009_seed_lock"])
        bad = op_008_seed_validate(ctx_ok(seed_valid=False))
        self.assertEqual(bad["next_ops"], ["op_015_struct_split"])   # 无效种子跳锁档

    def test_op09_lock(self):
        r = op_009_seed_lock(ctx_ok(lock_meta={"id": "L1"}))
        self.assertEqual(r["payload"]["level"], "L4")


class TestL4Vector(unittest.TestCase):
    def test_op10_dim(self):
        r = op_010_embedding_gen(ctx_ok(vector_data=[0.1] * 8))
        self.assertEqual(r["payload"]["dim"], 8)
        empty = op_010_embedding_gen(ctx_ok())
        self.assertEqual(empty["payload"]["dim"], 0)

    def test_op11_upsert(self):
        hit = op_011_vec_index_upsert(ctx_ok(index_result=True))
        self.assertTrue(hit["payload"]["indexed"])
        miss = op_011_vec_index_upsert(ctx_ok())
        self.assertFalse(miss["payload"]["indexed"])


class TestL5Federation(unittest.TestCase):
    def test_op12_pull(self):
        r = op_012_federation_pull(ctx_ok(federation_incr="INCR-1"))
        self.assertIn("INCR", r["payload"]["incr"])

    def test_op13_merge(self):
        r = op_013_federation_merge(ctx_ok(merged_memory="MEM-9"))
        self.assertIn("MEM", r["payload"]["merged"])

    def test_op14_push_branch(self):
        ok = op_014_federation_push(ctx_ok(push_result=True, federation_targets=["n1"]))
        self.assertEqual(ok["code"], 200)
        self.assertEqual(ok["next_ops"], ["op_015_struct_split"])
        fail = op_014_federation_push(ctx_ok(push_result=False))
        self.assertEqual(fail["code"], 500)
        self.assertEqual(fail["next_ops"], [])


class TestL6Archive(unittest.TestCase):
    def test_op15_split_four_layers(self):
        r = op_015_struct_split(ctx_ok(archive_payload="payload-body"))
        for k in ("事实层", "规则层", "证据层", "索引层"):
            self.assertIn(k, r["payload"])

    def test_op16_nine_meta_classes(self):
        hit = op_016_meta_classify(ctx_ok(meta_class="元公理"))
        self.assertTrue(hit["payload"]["in_nine"])
        miss = op_016_meta_classify(ctx_ok(meta_class="不在九类"))
        self.assertFalse(miss["payload"]["in_nine"])

    def test_op17_merkle_chain(self):
        first = op_017_merkle_append(ctx_ok(archive_payload="leaf-1"))
        root1 = first["payload"]["new_root"]
        second = op_017_merkle_append(ctx_ok(archive_payload="leaf-2", prev_merkle_root=root1))
        self.assertNotEqual(second["payload"]["new_root"], root1)   # 链式推进
        # 确定性：同输入同根
        again = op_017_merkle_append(ctx_ok(archive_payload="leaf-1"))
        self.assertEqual(again["payload"]["new_root"], root1)


class TestL7Ledger(unittest.TestCase):
    def test_op18_seq_increment(self):
        r1 = op_018_ledger_append(ctx_ok(ledger_seq=0))
        r2 = op_018_ledger_append(ctx_ok(ledger_seq=r1["payload"]["seq"]))
        self.assertEqual(r2["payload"]["seq"], r1["payload"]["seq"] + 1)

    def test_op19_trace(self):
        broken = op_019_seq_trace(ctx_ok(seq_continuous=False))
        self.assertFalse(broken["payload"]["continuous"])
        ok = op_019_seq_trace(ctx_ok())
        self.assertTrue(ok["payload"]["continuous"])


class TestL8Security(unittest.TestCase):
    def test_op20_efuse_threshold(self):
        ok = op_020_efuse_fuse(ctx_ok(risk_level=0.9))
        self.assertEqual(ok["code"], 200)                            # 阈值不触发
        fused = op_020_efuse_fuse(ctx_ok(risk_level=0.91))
        self.assertEqual(fused["code"], 423)                         # 只读锁止
        self.assertTrue(fused["payload"]["fused"])
        self.assertEqual(fused["next_ops"], [])                      # 熔断即断链

    def test_op21_lv_domain(self):
        normal = op_021_permission_attest(ctx_ok())
        self.assertEqual(normal["payload"]["domain"], "normal")
        high = op_021_permission_attest(ctx_ok(access_level=11))
        self.assertEqual(high["payload"]["domain"], "spectrum")


class TestL9Shield(unittest.TestCase):
    def test_op22_auto_exec_threshold(self):
        auto = op_022_plan_evaluate(ctx_ok(plan_score=90))
        self.assertTrue(auto["payload"]["auto_exec"])
        manual = op_022_plan_evaluate(ctx_ok(plan_score=89.9))
        self.assertFalse(manual["payload"]["auto_exec"])

    def test_op23_risk_grades(self):
        for risk, grade in [(0.29, "低"), (0.3, "中"), (0.69, "中"), (0.7, "高")]:
            r = op_023_risk_grade(ctx_ok(risk_level=risk))
            self.assertEqual(r["payload"]["grade"], grade)
        high = op_023_risk_grade(ctx_ok(risk_level=0.8))
        self.assertTrue(high["payload"]["need_human"])


class TestL10Control(unittest.TestCase):
    def test_op24_gate_fail_closed(self):
        # 无期望口令：一律拒绝（fail-closed）
        self.assertEqual(op_024_spectrum_gate(ctx_ok(passphrase="x"))["code"], 403)
        self.assertEqual(op_024_spectrum_gate(ctx_ok())["code"], 403)
        # 期望口令未配置时，即使供给也不放行
        self.assertEqual(op_024_spectrum_gate(ctx_ok(passphrase=PASSPHRASE))["code"], 403)
        # 注入式比对：供给与期望一致才放行
        ok = op_024_spectrum_gate(ctx_ok(passphrase=PASSPHRASE, expected_passphrase=PASSPHRASE))
        self.assertEqual(ok["code"], 200)
        self.assertEqual(ok["next_ops"], ["op_025_topology_raise"])

    def test_op25_raise(self):
        r = op_025_topology_raise(ctx_ok())
        self.assertEqual(r["payload"]["layers"], 10)
        self.assertTrue(r["payload"]["resonance"])

    def test_op26_monitor(self):
        steady = op_026_runtime_monitor(ctx_ok())
        self.assertTrue(steady["payload"]["steady"])
        alert = op_026_runtime_monitor(ctx_ok(drift_alert=True))
        self.assertFalse(alert["payload"]["steady"])

    def test_op27_recall_and_keyframe(self):
        r = op_027_safe_recall(ctx_ok())
        self.assertEqual(r["code"], 200)
        self.assertIsNone(r["payload"]["keyframe"])
        vis = op_027_safe_recall(ctx_ok(visual_assets=["a", "b"], keyframe_ratio_ok=True))
        self.assertEqual(vis["payload"]["keyframe"]["checked"], 2)
        blocked = op_027_safe_recall(ctx_ok(visual_assets=["a"], keyframe_ratio_ok=False))
        self.assertEqual(blocked["code"], 409)                       # 回收暂缓


class TestFullTopology(unittest.TestCase):
    def test_run_full_topology_all_pass(self):
        ctx = ctx_ok(
            kernel_baseline_ref="KB-001", drift_input_score=0.1,
            raw_context="raw-state", arbitrate_result="consensus",
            truth_query_result=["t"], seed_raw="S", seed_valid=True,
            lock_meta={}, vector_data=[0.1], index_result=True,
            federation_incr="I", merged_memory="M", push_result=True,
            archive_payload="P", ledger_seq=0, risk_level=0.1,
            plan_score=95, passphrase=PASSPHRASE, expected_passphrase=PASSPHRASE,
        )
        r = run_full_topology(ctx)
        self.assertEqual(r["total"], 27)
        self.assertEqual(r["passed"], 27)


if __name__ == "__main__":
    unittest.main()
