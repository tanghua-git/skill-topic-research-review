# Skill: 课题研究综述助手 (Topic Research Review)

![GitHub Repo stars](https://img.shields.io/github/stars/tanghua-git/skill-topic-research-review?style=flat-square)
![GitHub last commit](https://img.shields.io/github/last-commit/tanghua-git/skill-topic-research-review?style=flat-square)
![GitHub](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![Topics](https://img.shields.io/badge/tags-literature--review%20%7C%20ai--education%20%7C%20human--ai--collaboration-brightgreen?style=flat-square)

> **面向中小学教师的课题申报文献综述工具** — AI 负责检索整理，教师负责判断决策。按县级 / 市级 / 省级三档强度分步引导，产出可直接粘贴到课题申报书的文献综述（含 GB/T 7714 参考文献）。
>
> A human-AI collaborative literature review assistant for K-12 teachers' research project proposals. AI handles retrieval & organization; teachers keep all judgment calls. Three intensity tiers (county / city / province), with output ready to paste into proposal forms, including GB/T 7714 references.

---

## 🌟 Features

| Capability | Description |
|-----------|-------------|
| **3 Intensity Tiers** 🎚️ | Lite (county-level, 4 steps, ~40 min) / Standard (city-level, 6 steps, ~2 h) / Pro (provincial key projects, 7 steps) |
| **Human-in-the-Loop** 🤝 | AI does front-stage work (search, summarize, classify, compare); teachers make back-stage judgments (research questions, evidence selection, conclusions) — **AI never writes conclusions for you** |
| **Evidence Cards** 🗂️ | Star-rated credibility (⭐⭐⭐ empirical / ⭐⭐ experience summary / ⭐ opinion piece), three template depths by tier |
| **Anti-Pitfall Review** 🛡️ | Mandatory over-claim audit in EVERY tier — lists inferences reviewers would challenge; teacher rules on each one |
| **CNKI Search Templates** 🔍 | Fill-in-the-blank search strings + per-subject keyword library |
| **4 Output Formats** 📄 | A academic / B research report / C full proposal section / D brief — all with GB/T 7714 references |
| **Writing Discipline** 📏 | Citations must reference evidence-card IDs; no information beyond the cards; disagreements are never smoothed into fake consensus |

---

## 📦 Installation

### As an ima.copilot Skill

```bash
git clone https://github.com/tanghua-git/skill-topic-research-review.git
ima_skill_create -d skill-topic-research-review
```

### As a Standalone AI Agent Skill

Copy `SKILL.md` and the `references/` folder into your agent's skills directory.

---

## 🚀 Usage

Trigger words: **课题文献综述 / 课题研究综述 / 帮我写文献综述 / 课题申报书综述 / 协同综述**

The skill ALWAYS starts by asking your project tier (this step cannot be skipped):

```
① 县级课题 / 第一次做课题   → Lite（约 40 分钟，4 步）
② 市级课题 / 省级一般课题   → Standard（约 2 小时，6 步）
③ 省级重点课题 / 成果要投稿 → Pro（分多次完成，7 步）
```

### 🟢 Lite Workflow (4 steps)

1. **选题澄清**（1 次交互：课题名称 + 想解决的实际困惑 + 检索范围）
2. **证据卡**（8–12 张简版卡，教师只需剔除不相关的）
3. **防坑审查**（⚠ 强制环节：教师逐条表态"过度推论清单"）
4. **生成终稿**（教师亲笔填核心判断 / 实践建议 / 研究空白 → 格式 D，1500–2500 字）

### 🟡 Standard Workflow (6 steps)

Lite 基础上增加：检索策略逐项确认、文献分歧清单确认、"适用 / 谨慎转述 / 不适用"三档边界、初稿卡顿标记 → 格式 C（4000–5000 字）

### 🔴 Pro Workflow (7 steps)

边界诘问 S1–S5、硬数据原文核对清单、双文档交付（评审记录 + 标准文档）→ 格式 A 学术版

---

## 📁 Repository Structure

```
skill-topic-research-review/
├── SKILL.md              # Main skill file (187 lines)
├── README.md             # This file
└── references/
    ├── cnki_search.md        # 知网检索式填空模板
    ├── subject_keywords.md   # 分学科检索词库
    ├── evidence_cards.md     # 证据卡三档模板
    ├── formats.md            # 终稿格式 A / C / D 模板
    ├── gbt7714.md            # GB/T 7714 参考文献国标规范
    ├── review_guide.md       # 分歧与边界诘问话术（Standard / Pro）
    ├── pro_mode.md           # Pro 版完整 7 步流程
    └── checklist.md          # 综述提交前自查表
```

---

## 🧭 Design Philosophy

> **AI 不替教师下结论。**
>
> 核心判断、实践建议、研究空白必须由教师亲笔填写——这不是形式主义，而是让综述经得起评审专家追问的唯一方式。
>
> *AI organizes; teachers judge. Core conclusions, practical suggestions, and research gaps must be written by the teacher — that's what makes the review defensible.*

---

## 🔗 Related Projects

- [skill-instructional-design](https://github.com/tanghua-git/skill-instructional-design) — 教学设计师：中小学各学科教学设计助手（v3.0）
- [skill-ai-prompt-architect](https://github.com/tanghua-git/skill-ai-prompt-architect) — AI 绘画提示词设计助手

---

## 📄 License

MIT © 2026 Tanghua (唐华)

---

## 🤝 Contributing

Found an issue or have a suggestion? Feel free to [open an issue](https://github.com/tanghua-git/skill-topic-research-review/issues) or submit a PR.

If this skill is useful to you, consider giving it a ⭐ — it helps others discover it!

---

*Built with ❤️ for K-12 educators. AI 整理，教师判断。*
