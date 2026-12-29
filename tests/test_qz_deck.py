#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import qz_deck


class TestQiuZhenDeck(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="qz_deck_test_"))
        self.cabins = self.tmp / "cabins"
        shutil.copytree(ROOT / "cabins", self.cabins)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_cabins_isolated(self):
        cabins = qz_deck.list_cabins(self.cabins)
        self.assertEqual(len(cabins), 3)
        ids = [c["id"] for c in cabins]
        self.assertIn("01_content_studio", ids)
        self.assertIn("02_research_lab", ids)
        self.assertIn("03_solo_biz", ids)

    def test_add_rule_privacy_block_and_rollback(self):
        # 1. Privacy / key leak must be blocked
        fake_key = "sk-" + "unittest9876543210"
        ok, msg = qz_deck.add_rule("01_content_studio", f"调试密钥 {fake_key}", cabins_dir=self.cabins)
        self.assertFalse(ok)
        self.assertIn("拦截", msg)

        fake_phone = "139" + "00001111"
        ok2, _ = qz_deck.add_rule("01_content_studio", f"联系 {fake_phone}", cabins_dir=self.cabins)
        self.assertFalse(ok2)

        # 2. Clean rule succeeds and snapshots, then rollback restores count
        before = [c for c in qz_deck.list_cabins(self.cabins) if c["id"] == "01_content_studio"][0]["rule_count"]
        ok3, _ = qz_deck.add_rule("01_content_studio", "所有对外图必须经过抽帧检查", pinned=True, cabins_dir=self.cabins)
        self.assertTrue(ok3)
        after = [c for c in qz_deck.list_cabins(self.cabins) if c["id"] == "01_content_studio"][0]["rule_count"]
        self.assertEqual(after, before + 1)

        ok_rb, _ = qz_deck.rollback_cabin("01_content_studio", cabins_dir=self.cabins)
        self.assertTrue(ok_rb)
        reverted = [c for c in qz_deck.list_cabins(self.cabins) if c["id"] == "01_content_studio"][0]["rule_count"]
        self.assertEqual(reverted, before)

    def test_routing_roi_math(self):
        roi = qz_deck.estimate_monthly_roi(100, 30)
        self.assertEqual(roi["total_tasks"], 3000)
        self.assertEqual(roi["all_flagship_rmb"], 540.0)
        self.assertEqual(roi["routed_rmb"], 103.5)
        self.assertEqual(roi["save_pct"], 80.8)

        tier_local = qz_deck.classify_task_tier("批量摘要清洗日报")
        self.assertEqual(tier_local["unit_cost_rmb"], 0.0)
        tier_flag = qz_deck.classify_task_tier("合同风险终审与架构决策")
        self.assertEqual(tier_flag["unit_cost_rmb"], 0.18)

    def test_truth_gate_samples(self):
        code_ok, rep_ok = qz_deck.run_gate_file(ROOT / "demo_materials" / "sample_clean.md")
        self.assertEqual(code_ok, 0)
        self.assertEqual(rep_ok["verdict"], "PASS")

        code_bad, rep_bad = qz_deck.run_gate_file(ROOT / "demo_materials" / "sample_blocked.md")
        self.assertEqual(code_bad, 2)
        self.assertEqual(rep_bad["verdict"], "BLOCK")
        self.assertGreaterEqual(rep_bad["block_count"], 3)

    def test_soul_loaded_for_all_cabins(self):
        cabins = qz_deck.list_cabins(self.cabins)
        self.assertEqual(len(cabins), 3)
        for c in cabins:
            self.assertTrue(c["soul_loaded"], f"{c['id']} missing SOUL.md")
            self.assertTrue(len(c["soul_role"]) > 2)

    def test_wechat_dispatch_routing_and_gate(self):
        res_biz = qz_deck.dispatch_wechat_command("@算账舱 合同风险终审报价方案", cabins_dir=self.cabins)
        self.assertEqual(res_biz["cabin_id"], "03_solo_biz")
        self.assertEqual(res_biz["gate_verdict"], "PASS")
        self.assertEqual(res_biz["route"]["unit_cost_rmb"], 0.18)

        fake_phone = "138" + "00138000"
        res_blk = qz_deck.dispatch_wechat_command(f"@内容舱 帮发草稿 联系 {fake_phone}", cabins_dir=self.cabins)
        self.assertEqual(res_blk["cabin_id"], "01_content_studio")
        self.assertEqual(res_blk["gate_verdict"], "BLOCK")
        self.assertGreaterEqual(res_blk["gate_block_count"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
