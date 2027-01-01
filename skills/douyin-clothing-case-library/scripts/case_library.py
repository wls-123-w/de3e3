#!/usr/bin/env python3
"""抖音服装带货视频案例库 v0.1 工具（纯标准库）。
子命令: init / ingest / validate / funnel / query / triage / selftest
数据与程序分开: 默认数据目录 ~/workspace/douyin-clothing-cases
"""
import argparse, json, os, re, sys, tempfile
from datetime import datetime, timedelta, timezone

TZ = timezone(timedelta(hours=8))
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = json.load(open(os.path.join(HERE, "..", "config.json"), encoding="utf-8"))
TABLES = ["leads", "works", "snapshots", "breakdowns", "templates", "runs"]


def data_dir(arg=None):
    return os.path.expanduser(arg or CONFIG["data_dir"])


def load(dd, table):
    p = os.path.join(dd, table + ".jsonl")
    if not os.path.exists(p):
        return []
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def save(dd, table, rows):
    os.makedirs(dd, exist_ok=True)
    with open(os.path.join(dd, table + ".jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def parse_dt(s):
    if not s:
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=TZ)


def date_bucket(published_at, now=None):
    """main(<=14d) / history(14-30d) / excluded(>30d) / pending(未知或未来)"""
    now = now or datetime.now(TZ)
    d = parse_dt(published_at)
    if d is None or d > now:
        return "pending"
    age = now - d
    if age <= timedelta(days=CONFIG["windows_days"]["main"]):
        return "main"
    if age <= timedelta(days=CONFIG["windows_days"]["history_max"]):
        return "history"
    return "excluded"


def comment_intent_ok(n, k, categories, anomaly=False):
    c = CONFIG["comment_intent"]
    if anomaly or n is None or k is None:
        return False
    return n >= c["min_n"] and k >= c["min_k"] and len(categories or []) >= c["min_strong_categories"]


def payment_ok(w, snap):
    """支付证据须对上来源、视频ID、目标商品、归因周期，缺一不算可核成交。"""
    ev = (snap or {}).get("payment_evidence") or {}
    return bool(ev.get("source") and ev.get("attribution_window")
                and ev.get("video_id") == w.get("video_id")
                and w.get("target_product")
                and ev.get("target_product") == w.get("target_product"))


def triage(w, snap=None, now=None):
    """返回 (status, reason)。snap 为该作品最新快照 dict 或 None。"""
    snap = snap or {}
    bucket = date_bucket(w.get("published_at"), now)
    if bucket == "pending":
        return "pending", "日期不清或无法核验"
    if bucket == "excluded":
        return "excluded", "超过30天窗口，不计本轮新增"
    if bucket == "history":
        return "history", "14-30天，仅历史对照"
    if w.get("watch_scope") != "full":
        return "pending", "未完整观看"
    if w.get("product_link_evidence") != "confirmed":
        return "creative_ref", "缺目标商品关联证据，只学创意"
    sig = snap.get("signals") or {}
    if sig.get("payment") is True and payment_ok(w, snap):
        return "priority", "商业条件(a)单条可核支付（来源/ID/商品/归因已对上）"
    b = snap.get("behavior") or {}
    num, den, base_den, rate, base_rate = (b.get("numerator"), b.get("denominator"),
        b.get("baseline_denominator"), b.get("rate"), b.get("baseline_rate"))
    min_den = CONFIG["behavior_branch"]["min_denominator_each"]
    if None not in (num, den, base_den, rate, base_rate):
        if num > 0 and den >= min_den and base_den >= min_den and rate > base_rate:
            return "priority", "商业条件(b)行为率高于可比基线且分母达标"
    cs = snap.get("comment_sample") or {}
    if comment_intent_ok(cs.get("n"), cs.get("k"), cs.get("strong_categories"), cs.get("anomaly")):
        return "priority", "商业条件(c)评论意向达标（不等于有成交）"
    return "creative_ref", "缺商业证据（成交/行为/评论意向均未达标）"


def latest_snapshot(snaps, video_id):
    cand=[x for x in snaps if x.get("video_id")==video_id]
    return max(cand, key=lambda x: x.get("observed_at") or "") if cand else None


def retriage(dd, work, now=None):
    """按最新快照重算评级；manual_status 存在时不自动改。返回是否变化。"""
    if work.get("manual_status"):
        return False
    snap=latest_snapshot(load(dd,"snapshots"), work.get("video_id"))
    status,reason=triage(work,snap,now)
    changed=work.get("status")!=status
    work["status"],work["status_reason"]=status,reason
    return changed


def ingest(dd, table, new_rows):
    """幂等写入。works 按 video_id 去重（合并 sources）；snapshots 按
    (video_id, observed_at, source_locator) 去重；leads 按 lead_id；
    templates 按 template_id；runs 按 run_id；breakdowns 按 video_id。"""
    rows = load(dd, table)
    keyf = {
        "works": lambda r: r.get("video_id"),
        "snapshots": lambda r: (r.get("video_id"), r.get("observed_at"), r.get("source_locator")),
        "leads": lambda r: r.get("lead_id"),
        "templates": lambda r: r.get("template_id"),
        "runs": lambda r: r.get("run_id"),
        "breakdowns": lambda r: r.get("video_id"),
    }[table]
    idx = {keyf(r): r for r in rows}
    added = merged = updated = 0
    status_changes = []
    for r in new_rows:
        k = keyf(r)
        if k in idx:
            if table in ("works", "breakdowns"):
                old = idx[k]
                before = old.get("status")
                src = list(dict.fromkeys((old.get("sources") or []) + (r.get("sources") or [])))
                if src != old.get("sources"):
                    old["sources"] = src
                    merged += 1
                for fk, fv in r.items():
                    if fk != "sources" and fv is not None and old.get(fk) != fv:
                        old[fk] = fv
                        updated += 1
                save(dd, table, rows)
                if table == "works" and retriage(dd, old):
                    status_changes.append({"video_id": old.get("video_id"),
                                           "from": before, "to": old.get("status")})
            continue
        rows.append(r); idx[k] = r; added += 1
        if table == "works":
            save(dd, table, rows)
            before = r.get("status")
            if retriage(dd, r):
                status_changes.append({"video_id": r.get("video_id"),
                                       "from": before, "to": r.get("status")})
    save(dd, table, rows)
    if table == "snapshots":
        works = load(dd, "works")
        touched = {r.get("video_id") for r in new_rows}
        for w in works:
            if w.get("video_id") in touched:
                before = w.get("status")
                if retriage(dd, w):
                    status_changes.append({"video_id": w.get("video_id"),
                                           "from": before, "to": w.get("status")})
        save(dd, "works", works)
    back = load(dd, table)  # 回读核对
    assert len(back) == len(rows), "回读行数不一致"
    return {"table": table, "added": added, "merged_sources": merged,
            "updated_fields": updated, "status_changes": status_changes,
            "total": len(back)}


def validate(dd):
    errs = []
    for w in load(dd, "works"):
        vid = w.get("video_id")
        if not isinstance(vid, str) or not vid.isdigit():
            errs.append(f"works video_id 须为数字字符串: {vid!r}")
        if w.get("status") == "priority":
            if w.get("watch_scope") != "full":
                errs.append(f"{vid} 优先试制但未完整观看")
            if w.get("product_link_evidence") != "confirmed":
                errs.append(f"{vid} 优先试制但商品关联未确认")
            if date_bucket(w.get("published_at")) != "main":
                errs.append(f"{vid} 优先试制但不在主窗口")
            snap = latest_snapshot(load(dd, "snapshots"), vid)
            if triage(w, snap)[0] != "priority":
                errs.append(f"{vid} 优先试制但缺商业证据（成交/行为/评论意向均未达标）")
            bd = [b for b in load(dd, "breakdowns") if b.get("video_id") == vid]
            if not bd:
                errs.append(f"{vid} 优先试制但无画面拆解")
            else:
                tid = bd[0].get("template_id")
                tpl = [t for t in load(dd, "templates") if t.get("template_id") == tid]
                feasible = bool(w.get("feasible_plan")) or bool(
                    tpl and (tpl[0].get("experiments") or tpl[0].get("materials")))
                if not feasible:
                    errs.append(f"{vid} 优先试制但无可行拍法（模板/试拍提案缺失）")
    for lead in load(dd, "leads"):
        if lead.get("status") == "promoted" and not lead.get("video_id"):
            errs.append(f"lead {lead.get('lead_id')} 无 video_id 不得 promoted")
    for s in load(dd, "snapshots"):
        cs = s.get("comment_sample") or {}
        n, k = cs.get("n"), cs.get("k")
        if n == 0 and cs.get("ratio") is not None:
            errs.append(f"{s.get('video_id')} n=0 不得算比例")
        if n and k is not None and cs.get("ratio") is not None:
            if abs(cs["ratio"] - k / n) > 1e-9:
                errs.append(f"{s.get('video_id')} k/n 与 ratio 不一致")
    return errs


def funnel(dd, now=None):
    leads, works, snaps = load(dd, "leads"), load(dd, "works"), load(dd, "snapshots")
    by_route = {}
    for l in leads:
        by_route.setdefault(l.get("route"), []).append(l)
    out = {"leads_total": len(leads), "by_route": {r: len(v) for r, v in by_route.items()},
           "leads_by_gender": {}, "works_total": len(works), "works_by_status": {},
           "date_buckets": {}, "full_watch": 0, "product_confirmed": 0,
           "signals": {"payment": 0, "behavior": 0, "comment_intent": 0}}
    for l in leads:
        g = l.get("gender") or "unknown"
        out["leads_by_gender"][g] = out["leads_by_gender"].get(g, 0) + 1
    for w in works:
        out["works_by_status"][w.get("status")] = out["works_by_status"].get(w.get("status"), 0) + 1
        b = date_bucket(w.get("published_at"), now)
        out["date_buckets"][b] = out["date_buckets"].get(b, 0) + 1
        out["full_watch"] += w.get("watch_scope") == "full"
        out["product_confirmed"] += w.get("product_link_evidence") == "confirmed"
    out["snapshots_total"] = len(snaps)
    latest = {}
    for s in snaps:
        vid = s.get("video_id")
        if vid not in latest or (s.get("observed_at") or "") > (latest[vid].get("observed_at") or ""):
            latest[vid] = s
    out["works_with_snapshot"] = len(latest)
    inter = 0
    for s in latest.values():
        sig = s.get("signals") or {}
        for k in out["signals"]:
            out["signals"][k] += sig.get(k) is True
        inter += all(sig.get(k) is True for k in out["signals"])
    out["signals_intersection"] = inter
    return out


def query(dd, text):
    """按关键词在模板字段中打分检索（中文按二字片段匹配）。"""
    grams = set(re.findall(r"[\u4e00-\u9fff]{2,}", text)) | set(text.lower().split())
    hits = []
    for t in load(dd, "templates"):
        blob = json.dumps(t, ensure_ascii=False)
        score = sum(blob.count(g) for g in grams if len(g) >= 2)
        if score:
            hits.append((score, t))
    return [t for _, t in sorted(hits, key=lambda x: -x[0])]


def selftest():
    """隔离测试：全部用临时目录与模拟记录，不碰真实库。"""
    now = datetime(2026, 12, 31, 21, 0, tzinfo=TZ)
    recent = (now - timedelta(days=3)).isoformat()
    results = []

    def check(name, expected, actual):
        results.append({"case": name, "expected": expected, "actual": actual,
                        "pass": expected == actual})

    base = {"video_id": "7000000000000000001", "published_at": recent,
            "watch_scope": "full", "product_link_evidence": "confirmed"}
    # 评论意向正例: n=20,k=4,两类 -> priority（但不写成交）
    s = {"comment_sample": {"n": 20, "k": 4, "strong_categories": ["求购入口", "补货"]},
         "signals": {"payment": None}}
    check("评论意向正例 n=20 k=4 两类", "priority", triage(base, s, now)[0])
    # 评论意向反例: n=6,k=4 -> 小样本观察，不得 priority
    s2 = {"comment_sample": {"n": 6, "k": 4, "strong_categories": ["求购入口", "补货"]}}
    check("评论意向反例 n=6 k=4", "creative_ref", triage(base, s2, now)[0])
    # 关闭评论但有可核单条支付 -> 成交分支
    pay_ev = {"source": "授权后台导出", "video_id": base["video_id"],
              "target_product": "测试大衣", "attribution_window": "发布后7天"}
    base = dict(base, target_product="测试大衣")
    s3 = {"comment_sample": {"n": 0, "k": 0, "ratio": None}, "signals": {"payment": True},
          "payment_evidence": pay_ev}
    check("关闭评论+可核支付", "priority", triage(base, s3, now)[0])
    # 标称近期的旧视频
    old = dict(base, published_at=(now - timedelta(days=60)).isoformat())
    check("旧视频冒充近期", "excluded", triage(old, s3, now)[0])
    # 未完整播放
    check("未完整播放", "pending", triage(dict(base, watch_scope="partial"), s3, now)[0])
    # 商品总销量冒充单条: product_link 未确认 -> 不得 priority
    check("商品关联未确认", "creative_ref",
          triage(dict(base, product_link_evidence="unconfirmed"), s3, now)[0])
    # 诱导刷屏: anomaly -> 意向不达标
    s4 = {"comment_sample": {"n": 30, "k": 10, "strong_categories": ["求购入口", "补货"],
                             "anomaly": True}}
    check("诱导刷屏评论", "creative_ref", triage(base, s4, now)[0])
    # 行为分支小样本: 分母<100 不通过; 达标且高于基线通过; 分子0不通过
    sb = {"behavior": {"numerator": 5, "denominator": 50, "baseline_denominator": 200,
                       "rate": 0.1, "baseline_rate": 0.05}}
    check("行为分支分母不足", "creative_ref", triage(base, sb, now)[0])
    sb2 = {"behavior": {"numerator": 20, "denominator": 200, "baseline_denominator": 200,
                        "rate": 0.1, "baseline_rate": 0.05}}
    check("行为分支达标", "priority", triage(base, sb2, now)[0])
    sb3 = {"behavior": {"numerator": 0, "denominator": 200, "baseline_denominator": 200,
                        "rate": 0.0, "baseline_rate": 0.0}}
    check("行为分支分子为零", "creative_ref", triage(base, sb3, now)[0])
    # 账号获赞混入/缺真货: 由字段纪律拦截——validate 查 priority 前置条件
    with tempfile.TemporaryDirectory() as dd:
        w = dict(base, status="priority", watch_scope="none")
        save(dd, "works", [w])  # 直写绕过入库降级，测 validate 本身
        check("validate 拦截未看全的优先试制", True, len(validate(dd)) > 0)
        ingest(dd, "works", [dict(base, sources=["B:词0"])])
        # 同 ID 多链接去重 + 重跑幂等
        ingest(dd, "works", [dict(base, url="https://www.douyin.com/video/7000000000000000001",
                                  sources=["B:词1"])])
        r = ingest(dd, "works", [dict(base, sources=["C:词2"])])
        check("同ID多入口去重后总数", 1, r["total"])
        check("重跑新增作品为0", 0, r["added"])
        snap = {"video_id": base["video_id"], "observed_at": now.isoformat(),
                "source_locator": "test", "comment_sample": {"n": 0, "k": 0, "ratio": None}}
        ingest(dd, "snapshots", [snap])
        r2 = ingest(dd, "snapshots", [snap])
        check("重跑重复快照为0", 0, r2["added"])
        # 模板检索已知命中
        ingest(dd, "templates", [{"template_id": "T-test", "name": "抬手下摆参照",
                                  "formula": "固定机位同一参照物→抬手→定格看下摆位置",
                                  "concern": "男装通勤抬手衣摆"}])
        hits = query(dd, "男装通勤，一个人一个机位，怎样展示抬手后的下摆位置")
        check("模板检索已知命中", "T-test", hits[0]["template_id"] if hits else None)
        check("模板检索零命中", 0, len(query(dd, "泳装潜水面镜防雾")))
    # 回归1: 同一作品补证后评级更新（先无证据 creative_ref，补支付快照 -> priority）
    with tempfile.TemporaryDirectory() as dd:
        recent_real = (datetime.now(TZ) - timedelta(days=3)).isoformat()
        w = {"video_id": "7000000000000000002", "published_at": recent_real,
             "watch_scope": "full", "product_link_evidence": "confirmed",
             "target_product": "测试大衣", "status": "creative_ref"}
        ingest(dd, "works", [w])
        check("补证前评级", "creative_ref", load(dd, "works")[0]["status"])
        ingest(dd, "snapshots", [{"video_id": w["video_id"],
                "observed_at": datetime.now(TZ).isoformat(), "source_locator": "test",
                "signals": {"payment": True},
                "payment_evidence": {"source": "授权后台", "video_id": w["video_id"],
                                     "target_product": "测试大衣",
                                     "attribution_window": "7天"}}])
        check("回归:补证后评级更新", "priority", load(dd, "works")[0]["status"])
        # 回归2: 漏斗计入新快照（首个无信号、第二个有支付）
        ingest(dd, "snapshots", [{"video_id": w["video_id"],
                "observed_at": (datetime.now(TZ) + timedelta(hours=1)).isoformat(),
                "source_locator": "test2", "signals": {"payment": True, "behavior": True},
                "payment_evidence": {"source": "授权后台", "video_id": w["video_id"],
                                     "target_product": "测试大衣",
                                     "attribution_window": "7天"}}])
        f = funnel(dd)
        check("回归:漏斗快照总数", 2, f["snapshots_total"])
        check("回归:漏斗用最新快照信号", 1, f["signals"]["behavior"])
        # 回归3: 缺证据不得进优先试制（入库自动降级 + validate 拦截直写）
        w2 = dict(w, video_id="7000000000000000003", status="priority")
        ingest(dd, "works", [w2])
        got = [x for x in load(dd, "works") if x["video_id"] == w2["video_id"]][0]
        check("回归:缺证据入库降级", "creative_ref", got["status"])
        got["status"] = "priority"
        save(dd, "works", load(dd, "works")[:-1] + [got])
        check("回归:validate拦截缺证据优先试制", True,
              any("缺商业证据" in e for e in validate(dd)))
    # 回归: 优先试制支付证据三情况
    check("支付证据:只有成交标记", "creative_ref",
          triage(base, {"signals": {"payment": True}}, now)[0])
    check("支付证据:商品不匹配", "creative_ref",
          triage(base, {"signals": {"payment": True},
                        "payment_evidence": dict(pay_ev, target_product="别的商品")}, now)[0])
    check("支付证据:ID不匹配", "creative_ref",
          triage(base, {"signals": {"payment": True},
                        "payment_evidence": dict(pay_ev, video_id="7000000000000000999")}, now)[0])
    check("支付证据:缺归因周期", "creative_ref",
          triage(base, {"signals": {"payment": True},
                        "payment_evidence": {k: v for k, v in pay_ev.items()
                                             if k != "attribution_window"}}, now)[0])
    check("支付证据:齐全且匹配", "priority", triage(base, s3, now)[0])
    with tempfile.TemporaryDirectory() as dd:
        recent_real = (datetime.now(TZ) - timedelta(days=3)).isoformat()
        w = {"video_id": "7000000000000000004", "published_at": recent_real,
             "watch_scope": "full", "product_link_evidence": "confirmed",
             "target_product": "测试大衣", "status": "priority"}
        save(dd, "works", [w])
        save(dd, "snapshots", [{"video_id": w["video_id"],
              "observed_at": datetime.now(TZ).isoformat(), "source_locator": "test",
              "signals": {"payment": True},
              "payment_evidence": {"source": "授权后台", "video_id": w["video_id"],
                                   "target_product": "测试大衣",
                                   "attribution_window": "7天"}}])
        check("validate:有支付证据无拆解拦截", True,
              any("无画面拆解" in e for e in validate(dd)))
        save(dd, "breakdowns", [{"video_id": w["video_id"], "template_id": "T-x"}])
        check("validate:有拆解无可行拍法拦截", True,
              any("无可行拍法" in e for e in validate(dd)))
        save(dd, "templates", [{"template_id": "T-x", "materials": "真货1件",
                                "experiments": [{"experiment_id": "E1"}]}])
        check("validate:证据齐全且匹配通过", [], validate(dd))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init", "ingest", "validate", "funnel", "query", "selftest"])
    ap.add_argument("--data-dir")
    ap.add_argument("--table")
    ap.add_argument("--file", help="JSONL 文件，ingest 用")
    ap.add_argument("--text", help="query 检索词")
    a = ap.parse_args()
    dd = data_dir(a.data_dir)
    if a.cmd == "init":
        for t in TABLES:
            if not os.path.exists(os.path.join(dd, t + ".jsonl")):
                save(dd, t, [])
        print(json.dumps({"data_dir": dd, "tables": TABLES}, ensure_ascii=False))
    elif a.cmd == "ingest":
        rows = [json.loads(x) for x in open(a.file, encoding="utf-8") if x.strip()]
        print(json.dumps(ingest(dd, a.table, rows), ensure_ascii=False))
    elif a.cmd == "validate":
        errs = validate(dd)
        print(json.dumps({"errors": errs, "ok": not errs}, ensure_ascii=False))
        sys.exit(1 if errs else 0)
    elif a.cmd == "funnel":
        print(json.dumps(funnel(dd), ensure_ascii=False, indent=1))
    elif a.cmd == "query":
        print(json.dumps(query(dd, a.text or ""), ensure_ascii=False, indent=1))
    elif a.cmd == "selftest":
        res = selftest()
        for r in res:
            print(("PASS" if r["pass"] else "FAIL"), r["case"],
                  "| expected:", r["expected"], "| actual:", r["actual"])
        print(f"{sum(r['pass'] for r in res)}/{len(res)} passed")
        sys.exit(0 if all(r["pass"] for r in res) else 1)


if __name__ == "__main__":
    main()
