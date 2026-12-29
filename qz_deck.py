#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qz_deck.py — 求真工作舱 (QiuZhen-Deck) 零依赖核心引擎
功能：
  1. 工作舱物理隔离（按业务分目录维护配置与规则，互不串台）
  2. 白盒记忆与快照回滚（JSON + Markdown 双存，写入即扫隐私红线）
  3. 三层智能省钱路由测算（本地 0 元 + 轻量接口 + 旗舰终审）
  4. 防胡编与占位词机械门禁（BLOCK=0 才放行）
  5. 可选零依赖本地 Web 控制台（python3 qz_deck.py serve --port 8765）
"""
import argparse
import datetime
import http.server
import json
import pathlib
import re
import shutil
import socketserver
import sys
from typing import Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
CABINS_DIR = ROOT / "cabins"
DOCS_INDEX = ROOT / "docs" / "index.html"

PLACEHOLDER_PATTERNS = [
    ("占位未完成", re.compile(r"(待补|占位|截图位|图片说明待补|\bTODO\b|\bTBD\b|\bFIXME\b|\bF11\b)", re.I)),
]

PRIVACY_PATTERNS = [
    ("API密钥疑似泄漏", re.compile(r"\bsk-[A-Za-z0-9_-]{12,}")),
    ("手机号疑似泄漏", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("本机绝对路径泄漏", re.compile(r"(/Users/|C:\\\\Users\\\\)[^\s\"']+")),
    ("内部敏感词泄漏", re.compile(r"(绝密配方|客户实名|家庭住址)")),
]

LOCAL_KEYWORDS = ("清洗", "摘要", "分类", "汇总", "去重", "抽取", "整理", "格式", "标签")
FLAGSHIP_KEYWORDS = ("终审", "红线", "裁判", "方案", "架构", "报价", "合同", "决策", "综述")


def check_text_safety(text: str, check_placeholders: bool = True) -> List[Dict[str, str]]:
    """Scan text against privacy redlines and optional placeholder patterns."""
    hits: List[Dict[str, str]] = []
    patterns = list(PRIVACY_PATTERNS)
    if check_placeholders:
        patterns.extend(PLACEHOLDER_PATTERNS)
    for label, rx in patterns:
        for m in rx.finditer(text):
            ctx = text[max(0, m.start() - 12):m.end() + 12].replace("\n", " ")
            hits.append({"type": label, "match": m.group(0), "ctx": ctx})
    return hits


def list_cabins(cabins_dir: pathlib.Path = CABINS_DIR) -> List[Dict[str, object]]:
    """Return metadata and rule summary for all isolated cabins."""
    out = []
    if not cabins_dir.is_dir():
        return out
    for cdir in sorted(p for p in cabins_dir.iterdir() if p.is_dir()):
        cfg_file = cdir / "cabin_config.json"
        mem_file = cdir / "memory_rules.json"
        if not cfg_file.is_file():
            continue
        cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        rules = json.loads(mem_file.read_text(encoding="utf-8")) if mem_file.is_file() else []
        snap_dir = cdir / ".snapshots"
        snap_count = len(list(snap_dir.glob("rules_*.json"))) if snap_dir.is_dir() else 0
        soul_file = cdir / "SOUL.md"
        soul_text = soul_file.read_text(encoding="utf-8") if soul_file.is_file() else ""
        soul_role = ""
        for sline in soul_text.splitlines():
            if "岗位身份" in sline:
                soul_role = sline.split("：", 1)[-1].strip()
                break
        out.append({
            "id": cfg.get("id", cdir.name),
            "name": cfg.get("name", cdir.name),
            "isolation_boundary": cfg.get("isolation_boundary", ""),
            "skills": cfg.get("skills", []),
            "routing_policy": cfg.get("routing_policy", ""),
            "irreversible_locks": cfg.get("irreversible_locks", []),
            "rule_count": len(rules),
            "pinned_count": sum(1 for r in rules if r.get("pinned")),
            "snapshot_count": snap_count,
            "soul_loaded": bool(soul_text),
            "soul_role": soul_role,
            "soul_preview": soul_text[:280],
            "rules": rules,
        })
    return out


def _sync_markdown(cdir: pathlib.Path, cabin_name: str, rules: List[Dict[str, object]]) -> None:
    lines = [f"# {cabin_name} · 白盒记忆规则卡", ""]
    for r in rules:
        pin_mark = "📌 [已钉住]" if r.get("pinned") else "• [常规]"
        lines.append(f"- `{r.get('id')}` {pin_mark} **[{r.get('tag', '规则')}]** {r.get('text')}")
    lines.append("")
    (cdir / "memory_rules.md").write_text("\n".join(lines), encoding="utf-8")


def _save_snapshot(cdir: pathlib.Path, mem_file: pathlib.Path) -> pathlib.Path:
    snap_dir = cdir / ".snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    snap_path = snap_dir / f"rules_{ts}.json"
    shutil.copy2(mem_file, snap_path)
    return snap_path


def add_rule(
    cabin_id: str,
    rule_text: str,
    tag: str = "自定义规则",
    pinned: bool = False,
    cabins_dir: pathlib.Path = CABINS_DIR,
) -> Tuple[bool, str]:
    """Add a white-box rule into an isolated cabin after privacy/redline checks."""
    cdir = cabins_dir / cabin_id
    cfg_file = cdir / "cabin_config.json"
    mem_file = cdir / "memory_rules.json"
    if not cfg_file.is_file():
        return False, f"工作舱不存在: {cabin_id}"
    clean = (rule_text or "").strip()
    if not clean:
        return False, "规则内容不能为空"
    hits = check_text_safety(clean, check_placeholders=True)
    if hits:
        return False, f"触发安全红线拦截 ({hits[0]['type']}): {hits[0]['match']}"

    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    rules: List[Dict[str, object]] = json.loads(mem_file.read_text(encoding="utf-8")) if mem_file.is_file() else []
    if mem_file.is_file():
        _save_snapshot(cdir, mem_file)

    next_num = len(rules) + 1
    new_id = f"r{next_num:02d}"
    existing_ids = {r.get("id") for r in rules}
    while new_id in existing_ids:
        next_num += 1
        new_id = f"r{next_num:02d}"

    rules.append({
        "id": new_id,
        "tag": tag,
        "text": clean,
        "pinned": bool(pinned),
        "created_at": datetime.date.today().isoformat(),
    })
    mem_file.write_text(json.dumps(rules, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _sync_markdown(cdir, cfg.get("name", cabin_id), rules)
    return True, f"已写入 {cabin_id} ({new_id})，并同步保存回滚快照"


def toggle_pin(cabin_id: str, rule_id: str, cabins_dir: pathlib.Path = CABINS_DIR) -> Tuple[bool, str]:
    cdir = cabins_dir / cabin_id
    cfg_file = cdir / "cabin_config.json"
    mem_file = cdir / "memory_rules.json"
    if not mem_file.is_file():
        return False, f"规则文件不存在: {cabin_id}"
    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    rules = json.loads(mem_file.read_text(encoding="utf-8"))
    found = False
    for r in rules:
        if r.get("id") == rule_id:
            _save_snapshot(cdir, mem_file)
            r["pinned"] = not bool(r.get("pinned"))
            found = True
            break
    if not found:
        return False, f"未找到规则 {rule_id}"
    mem_file.write_text(json.dumps(rules, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _sync_markdown(cdir, cfg.get("name", cabin_id), rules)
    return True, f"已切换 {rule_id} 钉住状态"


def rollback_cabin(cabin_id: str, cabins_dir: pathlib.Path = CABINS_DIR) -> Tuple[bool, str]:
    """Restore the most recent snapshot for a given cabin."""
    cdir = cabins_dir / cabin_id
    cfg_file = cdir / "cabin_config.json"
    mem_file = cdir / "memory_rules.json"
    snap_dir = cdir / ".snapshots"
    if not snap_dir.is_dir():
        return False, f"{cabin_id} 暂无可回滚快照"
    snaps = sorted(snap_dir.glob("rules_*.json"))
    if not snaps:
        return False, f"{cabin_id} 暂无可回滚快照"
    latest = snaps[-1]
    shutil.copy2(latest, mem_file)
    latest.unlink()
    cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    rules = json.loads(mem_file.read_text(encoding="utf-8"))
    _sync_markdown(cdir, cfg.get("name", cabin_id), rules)
    return True, f"已回滚 {cabin_id} 至快照 {latest.name}（当前规则数: {len(rules)}）"


def classify_task_tier(task_desc: str) -> Dict[str, object]:
    """Classify a task into L1 (local ¥0), L2 (light API), or L3 (flagship judge)."""
    txt = (task_desc or "").strip()
    if any(k in txt for k in FLAGSHIP_KEYWORDS):
        return {"tier": "L3 · 旗舰大模型终审", "unit_cost_rmb": 0.18, "reason": "涉及核心决策/终审/风险把关"}
    if any(k in txt for k in LOCAL_KEYWORDS):
        return {"tier": "L1 · 本地开源小模型", "unit_cost_rmb": 0.0, "reason": "常规清洗/分类/摘要，本地 0 元完成"}
    return {"tier": "L2 · 轻量高性价比接口", "unit_cost_rmb": 0.03, "reason": "常规改写与结构化整理"}


def estimate_monthly_roi(tasks_per_day: int, days: int = 30) -> Dict[str, object]:
    """Compare all-flagship cost vs 3-tier routing (60% L1 / 25% L2 / 15% L3)."""
    total_tasks = max(1, int(tasks_per_day)) * max(1, int(days))
    all_flagship = round(total_tasks * 0.18, 2)
    l1_tasks = round(total_tasks * 0.60)
    l2_tasks = round(total_tasks * 0.25)
    l3_tasks = total_tasks - l1_tasks - l2_tasks
    routed_cost = round(l1_tasks * 0.0 + l2_tasks * 0.03 + l3_tasks * 0.18, 2)
    saved = round(all_flagship - routed_cost, 2)
    save_pct = round((saved / all_flagship) * 100, 1) if all_flagship > 0 else 0.0
    return {
        "tasks_per_day": tasks_per_day,
        "days": days,
        "total_tasks": total_tasks,
        "all_flagship_rmb": all_flagship,
        "routed_rmb": routed_cost,
        "saved_rmb": saved,
        "save_pct": save_pct,
        "breakdown": {"L1_local_0rmb": l1_tasks, "L2_light_api": l2_tasks, "L3_flagship": l3_tasks},
    }


def run_gate_file(file_path: pathlib.Path) -> Tuple[int, Dict[str, object]]:
    """Run truth-gate & privacy scan on a markdown or text file."""
    if not file_path.is_file():
        return 1, {"error": f"文件不存在: {file_path}"}
    txt = file_path.read_text(encoding="utf-8", errors="ignore")
    hits = check_text_safety(txt, check_placeholders=True)
    return (2 if hits else 0), {
        "file": str(file_path),
        "verdict": "BLOCK" if hits else "PASS",
        "block_count": len(hits),
        "hits": hits,
    }


CABIN_ALIASES = {
    "内容舱": "01_content_studio",
    "创作舱": "01_content_studio",
    "01_content_studio": "01_content_studio",
    "科研舱": "02_research_lab",
    "文献舱": "02_research_lab",
    "02_research_lab": "02_research_lab",
    "算账舱": "03_solo_biz",
    "报价舱": "03_solo_biz",
    "一人公司舱": "03_solo_biz",
    "03_solo_biz": "03_solo_biz",
}


def dispatch_wechat_command(raw_text: str, cabins_dir: pathlib.Path = CABINS_DIR) -> Dict[str, object]:
    """Dispatch a WeChat/WeCom message to an isolated cabin with SOUL.md + tier routing + safety gate."""
    text = (raw_text or "").strip()
    cabins = {c["id"]: c for c in list_cabins(cabins_dir)}
    target_id = "01_content_studio"
    body = text
    for alias, cid in CABIN_ALIASES.items():
        token = f"@{alias}"
        if text.startswith(token):
            target_id = cid
            body = text[len(token):].strip()
            break
    else:
        if any(k in text for k in ("文献", "论文", "实验", "科研")):
            target_id = "02_research_lab"
        elif any(k in text for k in ("报价", "算账", "合同", "成本", "路由", "省钱")):
            target_id = "03_solo_biz"

    cabin = cabins.get(target_id) or next(iter(cabins.values()))
    route = classify_task_tier(body or text)
    hits = check_text_safety(body or text, check_placeholders=True)
    verdict = "BLOCK" if hits else "PASS"

    if hits:
        reply = (
            f"⛔ [{cabin['name']}] 机械门禁拦截 {len(hits)} 处风险（{hits[0]['type']}），"
            "已阻断外发并保留在本地舱内，请脱敏后重试。"
        )
    else:
        reply = (
            f"✅ 已接入 [{cabin['name']}]（SOUL人设：{cabin.get('soul_role') or '已加载'}｜"
            f"锁定铁律 {cabin['pinned_count']} 条），按「{route['tier']}」分流处理，"
            f"门禁 PASS，完成后直接回传手机。"
        )

    return {
        "input": text,
        "cabin_id": cabin["id"],
        "cabin_name": cabin["name"],
        "soul_loaded": bool(cabin.get("soul_loaded")),
        "soul_role": cabin.get("soul_role", ""),
        "pinned_rules": cabin["pinned_count"],
        "route": route,
        "gate_verdict": verdict,
        "gate_block_count": len(hits),
        "gate_hits": hits,
        "mobile_reply": reply,
    }


def serve_web(port: int = 8765) -> None:
    """Start a zero-dependency local HTTP console wired to real cabin files."""
    class Handler(http.server.BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: object) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                if not DOCS_INDEX.is_file():
                    self.send_error(404, "docs/index.html missing")
                    return
                body = DOCS_INDEX.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path == "/api/state":
                self._send_json(200, {"mode": "live_local", "cabins": list_cabins()})
                return
            self.send_error(404, "Not Found")

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                self._send_json(400, {"ok": False, "msg": "Invalid JSON"})
                return

            if self.path == "/api/add_rule":
                ok, msg = add_rule(
                    data.get("cabin_id", "01_content_studio"),
                    data.get("text", ""),
                    tag=data.get("tag", "自定义规则"),
                    pinned=bool(data.get("pinned", False)),
                )
                self._send_json(200 if ok else 400, {"ok": ok, "msg": msg, "cabins": list_cabins()})
                return
            if self.path == "/api/toggle_pin":
                ok, msg = toggle_pin(data.get("cabin_id", ""), data.get("rule_id", ""))
                self._send_json(200 if ok else 400, {"ok": ok, "msg": msg, "cabins": list_cabins()})
                return
            if self.path == "/api/rollback":
                ok, msg = rollback_cabin(data.get("cabin_id", ""))
                self._send_json(200 if ok else 400, {"ok": ok, "msg": msg, "cabins": list_cabins()})
                return
            if self.path == "/api/gate":
                hits = check_text_safety(data.get("text", ""), check_placeholders=True)
                self._send_json(200, {"verdict": "BLOCK" if hits else "PASS", "hits": hits})
                return
            if self.path == "/api/dispatch":
                res = dispatch_wechat_command(data.get("msg", ""))
                self._send_json(200, res)
                return
            self.send_error(404, "Not Found")

        def log_message(self, format: str, *args: object) -> None:
            pass

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        print(f"🚀 求真工作舱 QiuZhen-Deck 本地控制台已启动: http://127.0.0.1:{port}")
        httpd.serve_forever()


def main() -> int:
    ap = argparse.ArgumentParser(description="求真工作舱 QiuZhen-Deck · 轻量白盒 AI 智能体工作台")
    sub = ap.add_subparsers(dest="cmd")

    sub.add_parser("status", help="查看全部隔离工作舱与白盒记忆状态")

    p_list = sub.add_parser("list-rules", help="列出指定工作舱的白盒规则")
    p_list.add_argument("--cabin", default="01_content_studio")

    p_add = sub.add_parser("add-rule", help="向指定工作舱写入一条白盒规则（自动安检并生成快照）")
    p_add.add_argument("--cabin", default="01_content_studio")
    p_add.add_argument("--rule", required=True)
    p_add.add_argument("--tag", default="自定义规则")
    p_add.add_argument("--pin", action="store_true")

    p_rb = sub.add_parser("rollback", help="将指定工作舱白盒规则回滚到上一快照")
    p_rb.add_argument("--cabin", default="01_content_studio")

    p_rt = sub.add_parser("route", help="三层智能省钱路由分流与月度 ROI 算账")
    p_rt.add_argument("--tasks-per-day", type=int, default=100)
    p_rt.add_argument("--task", default="")

    p_gt = sub.add_parser("gate", help="运行防胡编与隐私红线机械门禁")
    p_gt.add_argument("file")

    p_dp = sub.add_parser("dispatch", help="微信版 Orca 远程派活路由与门禁演练")
    p_dp.add_argument("--msg", required=True, help="例如 '@算账舱 每天100次合同终审怎么省钱'")

    p_sv = sub.add_parser("serve", help="启动零依赖本地交互控制台")
    p_sv.add_argument("--port", type=int, default=8765)

    args = ap.parse_args()
    if args.cmd == "status" or not args.cmd:
        cabins = list_cabins()
        print(f"=== 求真工作舱 QiuZhen-Deck 状态总览（共 {len(cabins)} 个物理隔离舱）===")
        for c in cabins:
            print(f"[{c['id']}] {c['name']} | 规则 {c['rule_count']} 条 (钉住 {c['pinned_count']} 条) | 快照 {c['snapshot_count']} 份")
            print(f"   隔离边界: {c['isolation_boundary']}")
        return 0
    if args.cmd == "list-rules":
        cabins = {c["id"]: c for c in list_cabins()}
        c = cabins.get(args.cabin)
        if not c:
            print(f"❌ 未找到工作舱: {args.cabin}")
            return 1
        print(f"=== {c['name']} ({c['id']}) 白盒规则 ===")
        for r in c["rules"]:
            pin = "📌" if r.get("pinned") else "•"
            print(f"  {pin} [{r.get('id')}] ({r.get('tag')}) {r.get('text')}")
        return 0
    if args.cmd == "add-rule":
        ok, msg = add_rule(args.cabin, args.rule, tag=args.tag, pinned=args.pin)
        print(("✅ " if ok else "⛔ ") + msg)
        return 0 if ok else 2
    if args.cmd == "rollback":
        ok, msg = rollback_cabin(args.cabin)
        print(("↩️ " if ok else "⚠️ ") + msg)
        return 0 if ok else 1
    if args.cmd == "route":
        roi = estimate_monthly_roi(args.tasks_per_day)
        print(json.dumps({"task_classify": classify_task_tier(args.task) if args.task else None, "monthly_roi": roi}, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "gate":
        code, report = run_gate_file(pathlib.Path(args.file))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return code
    if args.cmd == "dispatch":
        res = dispatch_wechat_command(args.msg)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 2 if res["gate_block_count"] > 0 else 0
    if args.cmd == "serve":
        serve_web(args.port)
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
