#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "lint_review.py"

FINAL_OK = """# 示例课题

## 一、国内外研究现状

在实施路径方面，已有研究形成了两条思路（[1]；[2]）。一条以任务驱动重构单元，另一条以记录工具支持探究。上述研究提供了可复制流程，但样本较小，缺少对照（[3]）。

## 二、已有研究不足与本研究的切入点

现有研究多为经验总结，缺少小学中段的课堂实证（[3]；[4]）。本课题拟在常规课时下整合任务、记录与评价，补上这一缺口。

## 参考文献

[1] 张某某. 小学科学项目式学习的设计研究[J]. 示例教育研究, 2024, 45(3): 12-20.
[2] 李某某. 小学科学项目式学习的实施路径[J]. 示例教育研究, 2023, 44(2): 25-33.
[3] Einstein A. Learning by doing in primary science[J]. Journal of Example, 2023, 12(2): 33-40.
[4] 赵某某. 小学中段科学观察记录的教学研究[D]. 上海: 示例师范大学, 2024: 87.
"""

STATE_OK = {
    "skill_version": "2.0.0",
    "tier": "standard",
    "topic": "示例课题",
    "template": {
        "type": "测试模板",
        "section": "国内外研究现状述评",
        "word_limit": 5000,
        "review_min_words": 100,
        "review_max_words": 1200,
        "ref_limit": 10,
        "min_refs": 4,
        "min_ec": 3,
        "anonymous": True,
    },
    "teacher": {
        "core_judgment": "在常规课时条件下，任务与记录整合有助于提升小学中段学生的观察记录质量。",
        "practical_suggestions": "教研组以单元为单位设计任务单与记录单，并在每单元末开展作品复盘。",
        "research_gaps": "缺少县域小学中段课堂的实证证据与评价工具。",
    },
    "anon_terms": ["示例小学"],
}

SEARCH_MD = """# 02 检索策略与留痕

数据库：知网、万方；检索式：主题=("项目式学习") AND ("小学科学")；
日期：2026-12-15；命中 120 篇；去重 98 篇；纳入 12 篇。
"""

EVIDENCE_MD = """# 03 证据矩阵

## EC-001
- 读到原文：是

## EC-002
- 读到原文：是

## EC-003
- 读到原文：是
"""


def make_dir(final=FINAL_OK, state=None, search=SEARCH_MD, evidence=EVIDENCE_MD):
    d = tempfile.mkdtemp(prefix="lint_")
    if state is not None:
        Path(d, "review_state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    if final is not None:
        Path(d, "08_文献综述终稿.md").write_text(final, encoding="utf-8")
    if search is not None:
        Path(d, "02_检索策略与留痕.md").write_text(search, encoding="utf-8")
    if evidence is not None:
        Path(d, "03_证据矩阵.md").write_text(evidence, encoding="utf-8")
    return d


def run(d):
    p = subprocess.run(
        [sys.executable, str(SCRIPT), "--dir", d],
        capture_output=True, text=True, timeout=30
    )
    return p.returncode, p.stdout + p.stderr


class LintTests(unittest.TestCase):
    def test_pass(self):
        d = make_dir(state=STATE_OK)
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertIn("结果：PASS", out)

    def test_word_limit_fail(self):
        st = json.loads(json.dumps(STATE_OK))
        st["template"]["review_max_words"] = 50
        code, out = run(make_dir(state=st))
        self.assertEqual(code, 1, out)
        self.assertIn("[C1]", out)

    def test_ref_limit_fail(self):
        st = json.loads(json.dumps(STATE_OK))
        st["template"]["ref_limit"] = 2
        code, out = run(make_dir(state=st))
        self.assertEqual(code, 1, out)
        self.assertIn("超过规格卡限项", out)

    def test_ref_format_fail(self):
        bad = FINAL_OK.replace("[1] 张某某. 小学科学项目式学习的设计研究[J]. 示例教育研究, 2024, 45(3): 12-20.",
                               "[1] 张某某. 小学科学项目式学习的设计研究. 示例教育研究, 2024.")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 1, out)
        self.assertIn("[C3]", out)

    def test_citation_mismatch_fail(self):
        bad = FINAL_OK.replace("（[3]；[4]）", "（[3]；[5]）")  # 正文引用5但文后只有4
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 1, out)
        self.assertIn("[C4]", out)

    def test_placeholder_fail(self):
        bad = FINAL_OK.replace("补上这一缺口。", "补上这一缺口。⏳")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 1, out)
        self.assertIn("[C5]", out)

    def test_anon_fail(self):
        bad = FINAL_OK.replace("示例课题", "示例小学课题")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 1, out)
        self.assertIn("[C7]", out)

    def test_teacher_missing_fail(self):
        st = json.loads(json.dumps(STATE_OK))
        st["teacher"]["core_judgment"] = ""
        code, out = run(make_dir(state=st))
        self.assertEqual(code, 1, out)
        self.assertIn("[C8]", out)

    def test_search_missing_fail(self):
        code, out = run(make_dir(state=STATE_OK, search=None))
        self.assertEqual(code, 1, out)
        self.assertIn("[C9]", out)

    def test_evidence_too_few_fail(self):
        ev = "# 03 证据矩阵\n\n## EC-001\n- 读到原文：是\n"
        code, out = run(make_dir(state=STATE_OK, evidence=ev))
        self.assertEqual(code, 1, out)
        self.assertIn("低于档位最低", out)

    def test_overclaim_warn(self):
        bad = FINAL_OK.replace("补上这一缺口。", "必然全面提升，填补空白。")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 0, out)
        self.assertIn("[C6]", out)
        self.assertIn("WARN", out)

    def test_old_caps_foreign_warn(self):
        bad = FINAL_OK.replace("Einstein A.", "EINSTEIN A.")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 0, out)
        self.assertIn("首字母大写", out)

    def test_missing_refs_section_fail(self):
        bad = FINAL_OK.split("## 参考文献")[0]
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 1, out)
        self.assertIn("未找到“参考文献”章节", out)


    def test_ref_limit_overrides_min(self):
        st = json.loads(json.dumps(STATE_OK))
        st["template"]["min_refs"] = 12
        st["template"]["ref_limit"] = 4
        code, out = run(make_dir(state=st))
        self.assertEqual(code, 0, out)
        self.assertIn("有效下限 4", out)

    def test_template_placeholder_fail(self):
        bad = FINAL_OK.replace("上述研究提供了可复制流程，但样本较小，缺少对照（[3]）。", "[400–600 字，1–2 段：主要发现]")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 1, out)
        self.assertIn("模板占位", out)

    def test_anon_only_in_refs_warn(self):
        st = json.loads(json.dumps(STATE_OK))
        st["anon_terms"] = ["示例师范大学"]
        code, out = run(make_dir(state=st))
        self.assertEqual(code, 0, out)
        self.assertIn("仅参考文献出现匿名词", out)

    def test_gbt2015_skips_2025_warn(self):
        st = json.loads(json.dumps(STATE_OK))
        st["template"]["gbt_version"] = "2015"
        bad = FINAL_OK.replace("Einstein A.", "EINSTEIN A.").replace("2024: 87.", "2024.")
        code, out = run(make_dir(final=bad, state=st))
        self.assertEqual(code, 0, out)
        self.assertNotIn("首字母大写", out)
        self.assertNotIn("引文页码", out)

    def test_c12_confirmed_warn(self):
        code, out = run(make_dir(state=STATE_OK))
        self.assertEqual(code, 0, out)
        self.assertIn("[C12]", out)

    def test_recent_ratio_warn(self):
        bad = FINAL_OK.replace("2024, 45(3)", "2005, 45(3)").replace("2023, 44(2)", "2006, 44(2)").replace("2023, 12(2)", "2007, 12(2)").replace("2024: 87.", "2008: 87.")
        code, out = run(make_dir(final=bad, state=STATE_OK))
        self.assertEqual(code, 0, out)
        self.assertIn("近 5 年文献占比", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
