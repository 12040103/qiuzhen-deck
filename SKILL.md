---
name: qiuzhen-deck
description: 求真工作舱 (QiuZhen-Deck) 轻量级白盒 AI 智能体工作台：物理工作舱隔离、白盒记忆可编辑与回滚、三层智能路由省钱算账、防胡编与隐私红线门禁。
---

# 求真工作舱 (QiuZhen-Deck) Skill

## 适用目标
当你希望在一个干净、可控、零编译依赖的框架下运行个人或一人公司 AI 任务时，按本规范初始化并执行工作舱检查：
1. 不同业务（内容创作 / 科研文献 / 一人公司算账）必须物理分舱，互不读取记忆；
2. 所有纠偏规则写入白盒 `memory_rules.json` 与 `memory_rules.md`，修改前自动留存快照；
3. 按任务难度分流到本地免费开源模型、轻量接口与旗舰模型；
4. 任何对外输出交付前，必须通过 `qz_deck.py gate` 检查（`BLOCK=0`）。

## 一句话标准启动步骤
1. 查看工作舱状态：`python3 qz_deck.py status`
2. 查看指定舱规则：`python3 qz_deck.py list-rules --cabin 01_content_studio`
3. 写入一条白盒规则：`python3 qz_deck.py add-rule --cabin 01_content_studio --rule "你的规则" --pin`
4. 运行路由算账：`python3 qz_deck.py route --tasks-per-day 100 --task "合同终审"`
5. 运行防胡编门禁：`python3 qz_deck.py gate demo_materials/sample_clean.md`
6. 打开本地网页控制台：`python3 qz_deck.py serve --port 8765`
