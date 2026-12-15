# Skill: 课题研究综述助手 (Topic Research Review) v2.0

![GitHub Repo stars](https://img.shields.io/github/stars/tanghua-git/skill-topic-research-review?style=flat-square)
![GitHub last commit](https://img.shields.io/github/last-commit/tanghua-git/skill-topic-research-review?style=flat-square)
![GitHub](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![Topics](https://img.shields.io/badge/tags-literature--review%20%7C%20ai--education%20%7C%20human--ai--collaboration-brightgreen?style=flat-square)

> **面向中小学教师的课题申报文献综述工具** — 按申报书栏目、字数与参考文献限额，做"人机协同"综述：AI 负责检索留痕、证据矩阵、主题归纳、格式与合规校验；教师负责问题、判断、研究空白与结论。支持县级 / 市级 / 省级三档，产出可直接粘贴申报书的综述（格式 A/B/C/D，含 **GB/T 7714—2025** 参考文献、检索留痕与合规自检）。

---

## 🌟 核心能力（v2.0）

| 能力 | 说明 |
|------|------|
| **申报书适配** 🧾 | Step 0 生成《申报规格卡》：栏目名、字数、参考文献限项、匿名/查重/AIGC 要求；内置常见申报规格（全国/四川/浙江/广东/上海等，标注来源与日期） |
| **三档流程** 🎚️ | Lite（4 次交互）/ Standard（6–8 次）/ Pro（9–14 次，S1–S5 逐节），按档位压缩；不再承诺虚假时长 |
| **检索留痕** 🔍 | PICo 拆题、3 套检索式（宽/窄/备）、多库、纳入排除、检索留痕表、引文追踪；AI 不登录知网、不伪造命中数 |
| **证据矩阵** 🗂️ | 三档证据卡（核心字段 4/7/10 + 公共字段）、证据等级、质量三问、"读到原文：是/仅摘要/否"、核验状态 |
| **主题综合与 gap** 🧩 | 归类三法、比较四维、段落写作 5 条、Miles 七类研究空白、三句式论证、gap→研究内容映射 |
| **防坑审查** 🛡️ | S1–S5、评审 10 问、过度推论词表、成立条件表；全档必做 |
| **人机分工** 🤝 | AI 不替教师写核心判断、实践建议、研究空白；只给问句、空框、反例 |
| **格式与合规** 📄 | GB/T 7714—2025（默认）；格式 A/B/C/D 齐全；AI 使用边界与声明模板；匿名/查重/诚信红线 |
| **机检** ✅ | `scripts/lint_review.py`：字数、文献数/结构、格式、引用对应、占位符、过度推论词、匿名、教师字段、检索留痕、证据矩阵等 11 项主检（C1–C11）+ 1 项确认门辅助（C12） |

---

## 📦 安装

```bash
git clone https://github.com/tanghua-git/skill-topic-research-review.git
ima_skill_create -d skill-topic-research-review
```

---

## 🚀 使用

触发词：**课题文献综述 / 课题研究综述 / 帮我写文献综述 / 课题申报书综述 / 选题依据 / 国内外研究现状述评 / 协同综述 / 人机协同综述**

技能启动先问：档位 + 申报类型/地区 + 总字数 + 参考文献限项 + 是否匿名/查重/AIGC 要求 + 如需匿名需屏蔽的校名/人名/地名（可回答"不知道"用默认）。

### 流程（Step 0–8）

```
Step 0 申报体检 → Step 1 问题澄清 → Step 2 检索与留痕 → Step 3 证据矩阵
      → Step 4 主题综合 → Step 5 研究空白与切入点 → Step 6 防坑与边界
      → Step 7 写作与审读 → Step 8 合规与交付（→ 09_合规自检.md，lint）
```

- **Lite（4 次交互）**：Step 0+1 → 2+3 → 4+5+6（主题归类+gap+防坑，合并 1 次）→ 7+8（格式 D）；不产出 04/07。
- **Standard（6–8 次）**：Step 0+1 → 2 → 3 → 4+5 → 6 → 7 → 8（格式 C/D）。
- **Pro（9–14 次）**：Step 0–8 全量 + S1–S5 逐节 + 双文档（格式 A/B/C）。

### 输出目录

```
课题综述-[主题]-[日期]/
├── 00_申报规格卡.md        01_问题界定.md        02_检索策略与留痕.md
├── 03_证据矩阵.md          04_主题综合.md        05_研究空白与切入点.md
├── 06_防坑与边界.md        07_初稿.md            08_文献综述终稿.md
├── 08b_评审记录.md(Pro)    09_合规自检.md        review_state.json
```

### 机检

```bash
python3 scripts/lint_review.py --dir <输出目录>
```

退出码 0 表示无 FAIL；`--strict` 时 WARN 也算失败；`--json` 可输出机器可读结果。

---

## 📁 仓库结构

```
skill-topic-research-review/
├── SKILL.md                          # 主文件（v2.0）
├── README.md
├── references/
│   ├── intake_template.md            # 申报规格卡、常见规格、字数预算
│   ├── search_strategy.md            # 检索策略、多库、留痕、引文追踪
│   ├── subject_keywords.md           # 分学科检索词（2025 课标口径 + 英文）
│   ├── evidence_cards.md             # 证据卡、证据矩阵、质量三问
│   ├── synthesis_gap.md              # 主题综合、段落规则、Miles gap
│   ├── review_guide.md               # S1–S5、评审 10 问、教师话术
│   ├── formats.md                    # 格式 A/B/C/D、栏目变体
│   ├── gbt7714.md                    # GB/T 7714—2025 规范
│   ├── policy_refs.md                # 政策/课标时效清单（2026-12-15 核验）
│   ├── ai_integrity.md               # AI 边界、声明、诚信/匿名/查重
│   ├── checklist.md                  # 评审 20 项 + 机检
│   └── pro_mode.md                   # Pro 9 步、状态文件、双文档
├── scripts/
│   └── lint_review.py                # 机检脚本
└── tests/
    ├── test_lint.py                  # 19 个 lint 单测
    └── cases/                        # 3 个端到端案例说明
```

---

## 🧭 设计原则

> **AI 整理，教师判断。** 核心判断、实践建议、研究空白必须由教师亲笔；AI 只给问句、空框与反例。
> **证据先行。** 没有证据卡/矩阵，不写综述段落；没有来源，不立卡；"仅摘要"不冒充"已读全文"。
> **格式即交付。** 默认 GB/T 7714—2025；申报书栏目、字数、文献限项以《申报规格卡》为准。
> **可机检。** 字数、编号、格式、占位符、匿名词交给脚本，不靠模型自觉。

---

## 🕘 版本记录

- **v2.0.0（2026-12-15）**：新增 Step 0 申报适配、检索留痕、证据矩阵、Miles gap、GB/T 7714—2025、政策时效清单、AI 合规、lint 脚本与测试；补齐格式 B；重写三档流程；删除 `cnki_search.md`（由 `search_strategy.md` 替代）。
- v1.0（2026-07）：三档流程 + 证据卡 + 防坑审查初始版。

## 📄 License

MIT © 2026 Tanghua (唐华)

---

*Built with ❤ for K-12 educators. AI 整理，教师判断。*
