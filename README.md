<p align="center">
  <img src="./assets/banner.svg" alt="求真工作舱 QiuZhen-Deck" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/License-MIT-047857?style=for-the-badge" alt="MIT">
  <img src="https://img.shields.io/badge/Python-3.9%2B%20Zero%20Deps-1d4ed8?style=for-the-badge" alt="ZeroDeps">
  <a href="https://12040103.github.io/qiuzhen-deck/"><img src="https://img.shields.io/badge/🌐%20在线互动演示-立即打开体验-ea580c?style=for-the-badge" alt="LiveDemo"></a>
  <a href="https://gitee.com/qiuzhenbenfen/qiuzhen-deck"><img src="https://img.shields.io/badge/Gitee-国内无墙镜像-c71d23?style=for-the-badge" alt="Gitee"></a>
</p>

> **面向普通人、高校师生与一人公司的「微信版 Orca」轻量级白盒 AI 智能体工作台（v2.0 · MIT 协议 · 纯 Python 零依赖 · 30 秒跑通）。**  
> **GitHub 主页**：`https://github.com/12040103/qiuzhen-deck` ｜ **在线互动控制台**：[`https://12040103.github.io/qiuzhen-deck/`](https://12040103.github.io/qiuzhen-deck/) ｜ **Gitee 国内镜像**：`https://gitee.com/qiuzhenbenfen/qiuzhen-deck`

---

## 🆕 v2.0 升级亮点：为什么说它是「普通人的微信版 Orca」？

爆火的开源项目 **Orca** 用 `Git worktree` + `SOUL.md` + 手机 App 解决了程序员同时指挥多个编码 AI 的痛点；但 99% 的一人公司、小老板、老师和创作者**不会用 Git，也不想单独装海外 App**。

**求真工作舱 QiuZhen-Deck v2.0** 吸收了 Orca 最讨喜的设计，并做了彻底的「民用化＋微信化」改造：
- **每间工作舱自带 `SOUL.md` 明文人设卡**：不用写代码，改两行中文就能把 AI 切换成内容主编、科研助手或财务参谋；
- **新增 `wechat_bridge_demo.py`（微信/企微派活示范桥接器）**：支持 `@内容舱 / @科研舱 / @算账舱` 一句话派活，自动完成分舱隔离、三层省钱路由与隐私门禁检查，并直接生成手机回执；
- **零编译、零第三方库、MIT 自由商用**：30 秒跑通全部 **6 项单元测试**，开源骨架免费放，核心行业技能私有化交付。

---

## 一、这是个啥？先看它能干哪 4 件事（核心功能）

很多人把写文章、查文献、算报价全塞进同一个 AI 聊天框里，结果聊着聊着上下文串台、教过的规矩转头就忘、全程调用旗舰大模型费用居高不下，发出去才发现 AI 漏写了占位符甚至瞎编数字。

**求真工作舱（QiuZhen-Deck）** 把多智能体工作台最核心的 4 项工程能力拆解成一个**零编译、纯 Python 标准库**的透明轻量底座：

| 核心功能 | 解决什么痛点 | 具体怎么工作 |
|---|---|---|
| **1. 工作舱物理隔离** (`cabins/`) | 多个任务混在一个对话框，记忆与草稿互相污染 | 内置 `01_content_studio`（内容创作）、`02_research_lab`（科研文献）、`03_solo_biz`（一人公司算账）三间独立舱，各自保存边界、技能与人工死锁动作。 |
| **2. 白盒记忆与快照回滚** (`qz_deck.py`) | AI 长期记忆像黑盒，记错了只能重开对话 | 规则以可读 `memory_rules.json` + `memory_rules.md` 双格式明文保存；支持钉住铁律（Pin）、修改前自动存档快照、1 秒回滚，并在写入瞬间拦截敏感词。 |
| **3. 三层智能省钱路由** (`route`) | 所有粗活累活全烧昂贵旗舰模型 | 按任务特征分流：**60% 清洗摘要走本地免费模型（¥0.00） + 25% 改写走轻量接口（¥0.03） + 15% 核心决策与把关走旗舰（¥0.18）**。按日均 100 次任务算，月费从 ¥540.00 降至 ¥103.50（省 **80.8%**）。 |
| **4. 防胡编与隐私门禁** (`gate`) | 漏掉 `TODO / 待补 / 截图位` 或泄露密钥路径就发布 | 所有对外文本交付前过 `qz_deck.py gate`，发现占位词、疑似密钥、手机号或本机路径泄漏直接返回 `exit 2 (BLOCK)` 拦截，必须 `BLOCK=0` 才放行。 |

<p align="center">
  <img src="./assets/architecture.svg" alt="求真工作舱四层核心架构" width="96%" />
</p>

---

## 二、为什么要开源这样一套系统？（设计理念与长期意义）

1. **MIT 协议商业自由，没有强传染后顾之忧**  
   许多重型开源 Agent 框架采用强传染开源协议（例如 AGPL-3.0），个人本地自用没问题，但一旦基于它改造成在线服务给客户商用，法律上要求开源全部服务端代码。求真工作舱全仓采用 **MIT 协议**，一人公司、创业者、高校团队可放心拿去二次改造和私有部署。
2. **零编译门槛，普通人 30 秒就能跑通**  
   不依赖 Node 原生编译链、不用折腾 Docker 和数据库配置。只要电脑里有 Python 3.9+，一条命令即可查看工作舱、演练路由算账、跑通机械门禁并启动本地交互网页。
3. **补齐「防胡编＋隐私死锁」最后一公里**  
   通用框架往往只追求把任务跑完，而真实工作最致命的是“没填完占位词就发出去”或“把内部参数混进公开文案”。我们把机械门禁和人工死锁（付款/签约/群发/删帖停下确认）直接焊进工作舱底层。
4. **把工程实践沉淀成可持续演进的公开名片**  
   配套我们全网同步连载的「一人公司 AI 开源实战」教程与《求真六部曲》开源试读站，让开源仓库不再只是冷冰冰的代码，而是可对照视频逐行复现、人人可参与改进的实战底座。

---

## 三、30 秒极速上手（两种方式任选）

### 方式 A：小白「一句话让 AI 自己装」（推荐）
把下面这段话直接发给你的 **WorkBuddy / Claude Code / Antigravity / Cursor**：
```text
请帮我读取开源项目 https://github.com/12040103/qiuzhen-deck （国内镜像 https://gitee.com/qiuzhenbenfen/qiuzhen-deck ），克隆到本地后运行 python3 tests/test_qz_deck.py 和 python3 qz_deck.py status 把实测结果发给我看。
```

### 方式 B：标准命令行 3 步跑通（零第三方库安装）
```bash
git clone https://github.com/12040103/qiuzhen-deck.git
cd qiuzhen-deck

# 1. 跑通 6 项单元测试（含 SOUL.md 人设加载与微信派活路由门禁）与工作舱巡检
python3 tests/test_qz_deck.py
python3 qz_deck.py status

# 2. 体验「微信版 Orca」一句微信指令派活与门禁拦截
python3 wechat_bridge_demo.py --simulate
python3 qz_deck.py dispatch --msg "@算账舱 合同风险终审报价方案"

# 3. 测算三层省钱路由与防胡编门禁
python3 qz_deck.py route --tasks-per-day 100 --task "合同风险终审与架构决策"
python3 qz_deck.py gate demo_materials/sample_clean.md
python3 qz_deck.py gate demo_materials/sample_blocked.md

# 4. 启动本地交互式白盒控制台（浏览器访问 http://127.0.0.1:8765）
python3 qz_deck.py serve --port 8765
```

---

## 四、本机实测核验记录（零虚构）

- **单元测试**：`python3 tests/test_qz_deck.py` — **6/6 用例全部通过**，覆盖 3 舱物理隔离、`SOUL.md` 人设加载、微信远程派活路由与门禁、隐私规则拦截、快照回滚、三层 ROI 算账。
- **路由算账实测**（`100` 次/天 × `30` 天 = `3000` 次任务）：全用旗舰模型 `¥540.00` vs 三层智能路由 `¥103.50`，单月净省 `¥436.50`（**节省 `80.8%`**）。
- **门禁核验实测**：`sample_clean.md` 返回 `PASS (BLOCK=0)`；`sample_blocked.md` 精准截获 4 处未填完标记并返回 `BLOCK (exit=2)`。

---

## 五、配套开源生态与 24 小时 AI 分身

- 🌐 **求真工作舱在线互动版**：[`https://12040103.github.io/qiuzhen-deck/`](https://12040103.github.io/qiuzhen-deck/)
- 📖 **《求真六部曲》免费在线试读**：[`https://12040103.github.io/qiuzhen-books-preview/`](https://12040103.github.io/qiuzhen-books-preview/)
- 🧰 **6 套生产级 Agent Skill 库**：[`qiuzhen-skills`](https://github.com/12040103/qiuzhen-skills)
- 🔬 **科研文献防胡编 0 元引擎**：[`literature-truth-kit`](https://github.com/12040103/literature-truth-kit)
- 🤖 **周博士 · AI 数字分身（24 小时免费领口令与咨询）**：[`点此微信直连 ↗`](https://work.weixin.qq.com/kfid/kfced7543147a2842e0)
- 📺 **全网同步搜索**：`求真本分`（微信视频号 / 抖音 / B 站 / 今日头条 / 知乎 / 微信公众号）
