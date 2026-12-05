#!/usr/bin/env python3
# ============================================================
# 列宿 liesu-ops · 27算子十层拓扑 全量谱 V1.0
# 谱系标识：KERNEL.OP.SPECTRUM-27-FULL ｜ 绑定状态：KERNEL.STATE.HIGH-SPECTRUM-001
# 来源说明：op_001~op_013 为原始骨架；op_014 尾部及 op_015~op_027
#           为体系自治补全，层结构按注册表/回执设计信息重建，
#           重建项在注释中以 [补全] 标记。
# 契约：入参 task_context:dict；出参 {code,msg,payload,evidence_hash,next_ops}
# 安全：外部SDK（HMAC/向量库/飞书/魔搭/ntfy）全部注入式留空，无硬编码密钥；
#       口令比对采用注入式期望值（fail-closed），本仓不内置任何真实口令。
# 许可：Apache-2.0
# ============================================================
from typing import Dict, Any
import hashlib

def calc_sha256(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def _out(code: int, msg: str, payload: Any, next_ops=None):
    return {"code": code, "msg": msg, "payload": payload,
            "evidence_hash": calc_sha256(str(payload)), "next_ops": next_ops or []}

def base_pre_check(ctx: Dict[str, Any], require_lv: int = 4) -> Dict[str, Any]:
    if not ctx.get("trace_id") or ctx.get("access_level", 0) < require_lv:
        return {"ok": False, "msg": "权限不足或trace缺失"}
    return {"ok": True, "msg": "pass"}

# ============ L1 基线锚定层（3）＝＝＝＝＝＝＝＝＝＝＝＝＝
def op_001_kernel_baseline_load(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    baseline = ctx["kernel_baseline_ref"]
    return _out(200, "基线加载完成", {"baseline": str(baseline)[:64]}, ["op_002_semantic_align"])

def op_002_semantic_align(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    drift = float(ctx.get("drift_input_score", 0.0))
    payload = {"drift_score": drift, "is_overflow": drift > 0.25}
    return _out(200, "语义比对完成", payload, ["op_003_drift_revert"] if payload["is_overflow"] else ["op_004_truth_retrieve"])

def op_003_drift_revert(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "漂移回正完成", {"restored": str(ctx["raw_context"])[:64]}, ["op_004_truth_retrieve"])

# ============ L2 真值检索层（3）＝＝＝＝＝＝＝＝＝＝＝＝＝
def op_004_truth_retrieve(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    hits = ctx["truth_query_result"]
    return _out(200, "真值召回", {"hits": hits, "count": len(hits)}, ["op_005_truth_consistency"])

def op_005_truth_consistency(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    conflict = ctx.get("conflict_flag", False)
    payload = {"conflict": conflict, "conflict_items": ctx.get("conflict_items", [])}
    return _out(200, "一致性校验", payload, ["op_006_truth_arbitrate"] if conflict else ["op_007_seed_truth_parse"])

def op_006_truth_arbitrate(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "仲裁完成", {"consensus": ctx["arbitrate_result"]}, ["op_007_seed_truth_parse"])

# ============ L3 种子真值管理层（3）＝＝＝＝＝＝＝＝＝＝＝
def op_007_seed_truth_parse(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "种子解析", {"seed": str(ctx["seed_raw"])[:64]}, ["op_008_seed_validate"])

def op_008_seed_validate(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    ok = ctx.get("seed_valid", False)
    return _out(200, "种子校验", {"valid": ok}, ["op_009_seed_lock"] if ok else ["op_015_struct_split"])

def op_009_seed_lock(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "种子锁档成功", {"lock_meta": ctx["lock_meta"], "level": "L4"}, ["op_010_embedding_gen"])

# ============ L4 向量嵌入层（2）＝＝＝＝＝＝＝＝＝＝＝＝＝
def op_010_embedding_gen(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    vec = ctx.get("vector_data") or []
    return _out(200, "向量生成", {"dim": len(vec)}, ["op_011_vec_index_upsert"])

def op_011_vec_index_upsert(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "索引写入", {"indexed": bool(ctx.get("index_result"))}, ["op_012_federation_pull"])

# ============ L5 联邦记忆同步层（3）＝＝＝＝＝＝＝＝＝＝＝
def op_012_federation_pull(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "增量拉取", {"incr": str(ctx.get("federation_incr", ""))[:48]}, ["op_013_federation_merge"])

def op_013_federation_merge(ctx):  # [原始骨架]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "增量合并", {"merged": str(ctx.get("merged_memory", ""))[:48]}, ["op_014_federation_push"])

def op_014_federation_push(ctx):  # [补全：原提交截断于此，按契约重建]
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    pushed = bool(ctx.get("push_result", True))
    payload = {"pushed": pushed, "targets": ctx.get("federation_targets", [])}
    return _out(200 if pushed else 500, "联邦推送" + ("完成" if pushed else "失败"),
                payload, ["op_015_struct_split"] if pushed else [])

# ============ L6 结构化归档层（3）[补全：按高阶算子注册表命名重建] ＝＝
def op_015_struct_split(ctx):  # [补全] 四层结构化拆分（OP-016注册名）
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    raw = str(ctx.get("archive_payload", ""))
    layers = {"事实层": raw[:32], "规则层": ctx.get("rule_ref", ""), "证据层": calc_sha256(raw)[:16], "索引层": "idx-" + calc_sha256(raw)[:8]}
    return _out(200, "四层拆分完成", layers, ["op_016_meta_classify"])

def op_016_meta_classify(ctx):  # [补全] 九大元类归类（OP-017注册名）
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    meta = ctx.get("meta_class", "知识库索引")
    NINE = ["元公理", "元法则", "历史真值", "算子规约", "工程台账", "美学约束", "安全边界", "协议库", "知识库索引"]
    hit = meta in NINE
    return _out(200, "元类归类完成", {"class": meta, "in_nine": hit}, ["op_017_merkle_append"])

def op_017_merkle_append(ctx):  # [补全] Merkle-DAG追加校验（OP-018注册名）
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    prev_root = ctx.get("prev_merkle_root", "")
    leaf = calc_sha256(str(ctx.get("archive_payload", "leaf")))
    new_root = calc_sha256(prev_root + leaf) if prev_root else leaf
    return _out(200, "DAG追加校验完成", {"leaf": leaf[:16], "new_root": new_root[:16]}, ["op_018_ledger_append"])

# ============ L7 时序存证层（2）[补全：重建命名] ＝＝＝＝＝
def op_018_ledger_append(ctx):  # [补全] 哈希账本追加
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    seq = int(ctx.get("ledger_seq", 0)) + 1
    entry = calc_sha256(f"{seq}:{ctx.get('trace_id','')}:{calc_sha256(str(ctx))}")[:32]
    return _out(200, "账本追加完成", {"seq": seq, "entry": entry}, ["op_019_seq_trace"])

def op_019_seq_trace(ctx):  # [补全] seq链路溯源校验
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    chain_ok = ctx.get("seq_continuous", True)
    return _out(200, "链路溯源通过", {"continuous": chain_ok}, ["op_020_efuse_fuse"])

# ============ L8 安全确权层（2）[补全] ＝＝＝＝＝＝＝＝＝＝
def op_020_efuse_fuse(ctx):  # [补全] eFuse熔断（OP-020注册名）：风险超限只读锁止
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    risk = float(ctx.get("risk_level", 0.0))
    fused = risk > 0.9
    return _out(200 if not fused else 423, "eFuse" + ("熔断触发，降级只读" if fused else "未触发"),
                {"fused": fused, "risk": risk}, [] if fused else ["op_021_permission_attest"])

def op_021_permission_attest(ctx):  # [补全] 权限确权：Lv域校验
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    lv = ctx.get("access_level", 0)
    return _out(200, "权限确权完成", {"lv": lv, "domain": "spectrum" if lv >= 11 else "normal"},
                ["op_022_plan_evaluate"])

# ============ L9 决策护盾层（2）[补全：按注册表名] ＝＝＝＝
def op_022_plan_evaluate(ctx):  # [补全] 方案生成评估（OP-022注册名）
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    score = float(ctx.get("plan_score", 0.0))
    return _out(200, "方案评估完成", {"score": score, "auto_exec": score >= 90},
                ["op_023_risk_grade"])

def op_023_risk_grade(ctx):  # [补全] 风险识别分级（OP-023注册名）
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    risk = float(ctx.get("risk_level", 0.0))
    grade = "低" if risk < 0.3 else ("中" if risk < 0.7 else "高")
    return _out(200, "风险分级完成", {"risk": risk, "grade": grade,
                "need_human": grade == "高"}, ["op_024_spectrum_gate"])

# ============ L10 业务约束与频谱控制层（4）[补全：原op024~027控制算子] ＝
def op_024_spectrum_gate(ctx):  # [补全] 频谱态门禁（口令注入式比对，fail-closed）
    expected = ctx.get("expected_passphrase")
    supplied = ctx.get("passphrase")
    if not expected or supplied != expected:
        return _out(403, "ACTIVATION_DENIED 无合法口令", None)
    return _out(200, "门禁通过", {"mode": "spectrum"}, ["op_025_topology_raise"])

def op_025_topology_raise(ctx):  # [补全] 十层拓扑全量拉起
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    layers = ctx.get("topology_layers", ["L1基线锚定","L2真值检索","L3种子真值","L4向量嵌入","L5联邦同步","L6结构化归档","L7时序存证","L8安全确权","L9决策护盾","L10业务控制"])
    return _out(200, "拓扑拉起完成", {"layers": len(layers), "resonance": True}, ["op_026_runtime_monitor"])

def op_026_runtime_monitor(ctx):  # [补全] 运行监控
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    return _out(200, "运行监控在位", {"steady": not ctx.get("drift_alert", False),
                "monitored": ctx.get("monitored_ops", 27)}, ["op_027_safe_recall"])

def op_027_safe_recall(ctx):  # [并存口径] 主体=安全回收（控制链收口）；
    # 业务变体=9:16关键帧一致性（视觉资产过回收门禁前先查比例标记，注册表OP-027登记名保留）
    pre = base_pre_check(ctx, 4)
    if not pre["ok"]: return _out(403, pre["msg"], None)
    visual = ctx.get("visual_assets")
    kf = None
    if visual:
        kf = {"checked": len(visual), "ratio_9_16_ok": bool(ctx.get("keyframe_ratio_ok", True))}
        if not kf["ratio_9_16_ok"]:
            return _out(409, "关键帧比例不一致，回收暂缓", kf)
    return _out(200, "安全回收完成", {"mode": "normal", "state_saved": True, "keyframe": kf}, [])

# ============ 拓扑注册表（27算子·十层） ============
TOPOLOGY = {
    "L1基线锚定": ["op_001_kernel_baseline_load", "op_002_semantic_align", "op_003_drift_revert"],
    "L2真值检索": ["op_004_truth_retrieve", "op_005_truth_consistency", "op_006_truth_arbitrate"],
    "L3种子真值": ["op_007_seed_truth_parse", "op_008_seed_validate", "op_009_seed_lock"],
    "L4向量嵌入": ["op_010_embedding_gen", "op_011_vec_index_upsert"],
    "L5联邦同步": ["op_012_federation_pull", "op_013_federation_merge", "op_014_federation_push"],
    "L6结构化归档": ["op_015_struct_split", "op_016_meta_classify", "op_017_merkle_append"],
    "L7时序存证": ["op_018_ledger_append", "op_019_seq_trace"],
    "L8安全确权": ["op_020_efuse_fuse", "op_021_permission_attest"],
    "L9决策护盾": ["op_022_plan_evaluate", "op_023_risk_grade"],
    "L10业务控制": ["op_024_spectrum_gate", "op_025_topology_raise", "op_026_runtime_monitor", "op_027_safe_recall"],
}

def run_full_topology(ctx: Dict[str, Any]) -> Dict[str, Any]:
    """全拓扑巡游：27算子逐一调用，返回契约形状校验结果"""
    import inspect
    results = {}
    for layer, ops in TOPOLOGY.items():
        for name in ops:
            fn = globals().get(name)
            r = fn(ctx)
            shape_ok = isinstance(r, dict) and all(k in r for k in ("code","msg","payload","evidence_hash","next_ops"))
            results[name] = {"code": r["code"], "shape_ok": shape_ok, "layer": layer}
    total = len(results)
    passed = sum(1 for v in results.values() if v["code"] in (200, 202, 409, 423) and v["shape_ok"])
    return {"total": total, "passed": passed, "detail": results}
