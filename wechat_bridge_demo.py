#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wechat_bridge_demo.py — 「微信版 Orca」轻量级微信/企微远程派活示范桥接器（MIT 开源 · 纯标准库）

说明：
  程序员用 Orca 的手机 App 远程盯 Git 分支；
  普通人、小老板和一人公司不需要额外装 App，直接在微信 / 企业微信发一句话，
  通过本桥接器即可将指令精准路由到对应的隔离工作舱（加载 SOUL.md 人设 + 白盒规则 + 三层省钱路由 + 机械门禁），
  并把结果直接组装成适合手机阅读的文字回执。

本文件为 100% 脱敏开源示范骨架，不含任何真实企业凭证；
接入真实企业微信/钉钉/飞书 Webhook 时，只需将回调收到的文本传入 handle_wechat_message(text) 即可。
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import qz_deck


DEMO_MESSAGES = [
    "@内容舱 帮我检查草稿：今天上线新功能，联系 " + "138" + "00138000",
    "@算账舱 每天100次合同风险终审怎么路由省钱？",
    "@科研舱 帮我批量摘要清洗 20 篇公开文献元数据",
]


def handle_wechat_message(raw_text: str) -> dict:
    """Route a WeChat/WeCom text command into QiuZhen-Deck and format a mobile reply."""
    return qz_deck.dispatch_wechat_command(raw_text)


def main() -> int:
    ap = argparse.ArgumentParser(description="求真工作舱 QiuZhen-Deck · 微信版 Orca 远程派活示范")
    ap.add_argument("--msg", default="", help="单条微信/企微测试指令，例如 '@算账舱 合同风险终审'")
    ap.add_argument("--simulate", action="store_true", help="运行 3 条典型微信派活场景全流程演示")
    args = ap.parse_args()

    if args.msg:
        res = handle_wechat_message(args.msg)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    messages = DEMO_MESSAGES if args.simulate or not args.msg else [args.msg]
    print("=== 求真工作舱 v2.0（微信版 Orca）远程派活实测演示 ===")
    for idx, msg in enumerate(messages, 1):
        res = handle_wechat_message(msg)
        print(f"\n[场景 {idx}] 手机发来指令: {msg}")
        print(f"  → 命中工作舱: {res['cabin_name']} ({res['cabin_id']}) | SOUL 人设已加载: {res['soul_loaded']}")
        print(f"  → 算力路由: {res['route']['tier']} (单次 ¥{res['route']['unit_cost_rmb']:.2f})")
        print(f"  → 安全门禁: {res['gate_verdict']} (命中风险 {res['gate_block_count']} 处)")
        print(f"  → 手机回执: {res['mobile_reply']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
