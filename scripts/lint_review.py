#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lint_review.py — 课题研究综述技能 v2.0 机检脚本

用法：
  python3 lint_review.py --dir <输出目录> [--file 08_文献综述终稿.md]
                         [--state review_state.json] [--strict] [--json]

检查：
  C1 字数            C2 文献数量与结构（C2b 外文 / C2c 时效 / C2d 学位论文占比）
  C3 GB/T 7714 基本格式    C4 正文引用对应    C5 占位符残留
  C6 绝对化/过度推论词     C7 匿名泄露        C8 教师亲笔字段
  C9 检索留痕完整性        C10 证据矩阵       C11 章节字数配比
  C12 确认门（辅助）

退出码：0 = 无 FAIL；1 = 有 FAIL（--strict 时 WARN 也算失败）。
"""
import argparse
import glob
import json
import os
import re
import sys

CURRENT_YEAR = 2026

TIER_DEFAULTS = {
    "lite": {"min_refs": 8, "review_min_words": 1200, "review_max_words": 2500, "min_ec": 8},
    "standard": {"min_refs": 12, "review_min_words": 2000, "review_max_words": 5000, "min_ec": 12},
    "pro": {"min_refs": 15, "review_min_words": 4000, "review_max_words": 6000, "min_ec": 15},
}

TYPE_TAGS = ("J/OL", "EB/OL", "PP/OL", "DS", "PP", "J", "M", "D", "N", "R", "S", "C", "A", "CM", "G", "CP", "DB", "P", "Z")

OVERCLAIM_WORDS = [
    "必然", "彻底", "全面提升", "填补空白", "尚属空白", "首次", "所有", "证明",
    "完全解决", "从根本上", "毫无疑问", "无疑", "一定(?!(?:程度|范围|意义|条件|的))",
]


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def cjk_count(s):
    return len(re.findall(r"[\u4e00-\u9fff]", s))


def strip_md(text):
    t = re.sub(r"```.*?```", "", text, flags=re.S)
    t = re.sub(r"`[^`]*`", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"[#*_>\-\|]", "", t)
    return t


def word_count(text):
    """中文字符 + 英文/数字词，粗计字数（不含空白与 Markdown 记号）。"""
    t = strip_md(text)
    cjk = cjk_count(t)
    tokens = re.findall(r"[A-Za-z0-9]+(?:[.\-][A-Za-z0-9]+)*", t)
    return cjk + len(tokens)


def split_references(text):
    m = re.search(r"^#{1,3}\s*参考文献\s*$", text, flags=re.M)
    if not m:
        return text, "", False
    body = text[:m.start()]
    tail = text[m.end():]
    refs = []
    for line in tail.splitlines():
        s = line.strip()
        mm = re.match(r"^\[(\d+)\]\s*(.+)$", s)
        if not mm:
            mm = re.match(r"^(\d+)[.、]\s+(.+)$", s)
        if mm:
            refs.append((int(mm.group(1)), mm.group(2).strip()))
    return body, tail, True, refs


def parse_citations(body):
    cited = set()
    bad = []
    for mm in re.finditer(r"\[(\d{1,3}(?:\s*[-,，–—]\s*\d{1,3})*)\]", body):
        token = mm.group(1)
        for part in re.split(r"[,，]", token):
            part = part.strip()
            if not part:
                continue
            if re.match(r"^\d{1,3}\s*[-–—]\s*\d{1,3}$", part):
                a, b = [int(x) for x in re.split(r"[-–—]", part)]
                if a > b or b - a > 60:
                    bad.append(part)
                    continue
                cited.update(range(a, b + 1))
            elif part.isdigit():
                n = int(part)
                if n < 1900:
                    cited.add(n)
    cited = {n for n in cited if n < 1000}
    return cited, bad


def check_reference_line(num, line, gbt_version="2025"):
    """返回 (fail_msgs, warn_msgs)"""
    fails, warns = [], []
    tag = None
    for t in TYPE_TAGS:
        if f"[{t}]" in line:
            tag = t
            break
    if not tag:
        fails.append(f"[{num}] 缺少文献类型标识（如 [J]/[M]/[D]/[EB/OL]）")
        return fails, warns

    years = re.findall(r"(?:19|20)\d{2}", line)
    if not years:
        fails.append(f"[{num}] 缺少年份")

    if tag in ("J", "J/OL"):
        if not re.search(r"\d{4}", line):
            fails.append(f"[{num}] 期刊缺少年份")
        if not re.search(r"\d{4}[^\n]{0,40}:\s*[\dA-Za-z]", line):
            warns.append(f"[{num}] 期刊缺少页码/文章编号（检查“年, 卷(期): 页码”）")
    elif tag == "D":
        if gbt_version != "2015" and not re.search(r"\d{4}\s*:\s*\d+", line):
            warns.append(f"[{num}] 学位论文缺引文页码（2025 版为“有则必备”：年: 页码）")
    elif tag == "M":
        if not re.search(r"\d{4}", line):
            fails.append(f"[{num}] 图书缺少出版年")
    elif tag in ("EB/OL", "PP/OL", "J/OL"):
        if "http" not in line.lower():
            fails.append(f"[{num}] 电子资源缺少 URL")
        if tag == "EB/OL":
            if not re.search(r"\(\d{4}[^)]*\)", line):
                warns.append(f"[{num}] 网页缺少发布日期（如 (2025-01-19)）")
            if not re.search(r"\[\d{4}[^\]]*\]", line):
                warns.append(f"[{num}] 网页缺少引用日期（如 [2026-12-15]）")

    # 外文作者姓氏全大写（2015 风格）→ 2025 应首字母大写
    if gbt_version != "2015" and not cjk_count(line[:80]):
        first = line.split(".")[0].strip()
        if re.match(r"^[A-Z][A-Z\s\-']{2,}\s+[A-Z](\s|$|,)", first):
            warns.append(f"[{num}] 外文作者姓氏似为全大写（2025 版应首字母大写，如 Einstein A）")
    return fails, warns


def check(dir_path, final_file=None, state_file=None):
    results = []  # (id, name, level, status, message)

    state_path = state_file or os.path.join(dir_path, "review_state.json")
    state = {}
    if os.path.exists(state_path):
        try:
            state = json.loads(read(state_path))
        except Exception as e:
            results.append(("C0", "状态文件", "FAIL", "FAIL", f"review_state.json 解析失败：{e}"))
    else:
        results.append(("C0", "状态文件", "WARN", "WARN", "未找到 review_state.json，使用档位默认值"))

    tier = (state.get("tier") or "standard").lower()
    defaults = TIER_DEFAULTS.get(tier, TIER_DEFAULTS["standard"])
    tpl = state.get("template") or {}

    # 定位终稿
    if not final_file:
        cands = [p for p in glob.glob(os.path.join(dir_path, "*终稿*.md"))]
        if not cands:
            cands = glob.glob(os.path.join(dir_path, "08_*文献综述*.md"))
        if not cands:
            results.append(("C0", "终稿文件", "FAIL", "FAIL", "未找到终稿文件（如 08_文献综述终稿.md）"))
            return results
        final_file = cands[0]
    if not os.path.exists(final_file):
        results.append(("C0", "终稿文件", "FAIL", "FAIL", f"终稿不存在：{final_file}"))
        return results

    text = read(final_file)
    # 兼容：split_references 在无参考文献时返回 3 元组
    sp = split_references(text)
    if len(sp) == 3:
        body, ref_tail, has_refs = sp
        refs = []
    else:
        body, ref_tail, has_refs, refs = sp

    # C1 字数
    wc = word_count(body)
    explicit_bounds = bool(tpl.get("review_max_words") and tpl.get("review_min_words"))
    max_w = tpl.get("review_max_words") or tpl.get("max_words") or defaults["review_max_words"]
    min_w = tpl.get("review_min_words") or tpl.get("min_words") or defaults["review_min_words"]
    if not explicit_bounds:
        results.append(("C1a", "字数区间配置", "WARN", "WARN", f"规格卡未配置 review_min_words/review_max_words，使用档位默认 {min_w}–{max_w}，请核对规格卡"))
    if wc > max_w:
        results.append(("C1", "字数", "FAIL", "FAIL", f"正文约 {wc} 字，超过上限 {max_w}"))
    elif wc < min_w:
        results.append(("C1", "字数", "WARN", "WARN", f"正文约 {wc} 字，低于建议下限 {min_w}"))
    else:
        results.append(("C1", "字数", "PASS", "PASS", f"正文约 {wc} 字（区间 {min_w}–{max_w}）"))

    # C2 文献数量与结构
    if not has_refs:
        results.append(("C2", "文献数量", "FAIL", "FAIL", "未找到“参考文献”章节"))
        results.append(("C3", "文献格式", "FAIL", "FAIL", "无参考文献可检查"))
        results.append(("C4", "引用对应", "FAIL", "FAIL", "无参考文献可检查"))
        refs_n = 0
    else:
        refs_n = len(refs)
        tier_min = int(tpl.get("min_refs") or defaults["min_refs"])
        ref_limit = int(tpl["ref_limit"]) if tpl.get("ref_limit") else None
        # 规格卡限项低于档位最低数时，以限项为上限，有效下限 = min(档位最低, 限项)
        eff_min = min(tier_min, ref_limit) if ref_limit else tier_min
        if ref_limit and refs_n > ref_limit:
            results.append(("C2", "文献数量", "FAIL", "FAIL", f"文献 {refs_n} 篇，超过规格卡限项 {ref_limit} 项（档位最低 {tier_min}；有效下限 {eff_min}）"))
        elif refs_n < eff_min:
            results.append(("C2", "文献数量", "FAIL", "FAIL", f"文献 {refs_n} 篇，低于有效下限 {eff_min} 篇（档位最低 {tier_min}；限项 {ref_limit}）"))
        else:
            results.append(("C2", "文献数量", "PASS", "PASS", f"文献 {refs_n} 篇（有效下限 {eff_min}；限项 {ref_limit or '未设'}）"))

        years = []
        foreign = 0
        thesis = 0
        for _, line in refs:
            ys = re.findall(r"(?:19|20)\d{2}", line)
            if ys:
                years.append(max(int(y) for y in ys))
            if cjk_count(line) == 0:
                foreign += 1
            if "[D]" in line:
                thesis += 1
        recent = sum(1 for y in years if y >= CURRENT_YEAR - 4)
        ratio = recent / refs_n if refs_n else 0
        msgs = []
        if foreign == 0:
            results.append(("C2b", "外文文献", "WARN", "WARN", "未识别到外文文献（若写了国外现状需有外文支撑）"))
        else:
            msgs.append(f"外文 {foreign}")
        if ratio < 0.5:
            results.append(("C2c", "文献时效", "WARN", "WARN", f"近 5 年文献占比约 {ratio:.0%}，低于 50%"))
        else:
            msgs.append(f"近 5 年约 {ratio:.0%}")
        if thesis / refs_n > 0.4 if refs_n else False:
            results.append(("C2d", "学位论文占比", "WARN", "WARN", f"学位论文占比 {thesis}/{refs_n}，偏高（建议≤30%–40%）"))
        if msgs:
            results.append(("C2a", "文献结构", "PASS", "PASS", "；".join(msgs)))

        # C3 逐条格式
        fails, warns = [], []
        gbt_version = str(tpl.get("gbt_version") or "2025")
        for num, line in refs:
            f, w = check_reference_line(num, line, gbt_version)
            fails += f
            warns += w
        if fails:
            results.append(("C3", "文献格式", "FAIL", "FAIL", "；".join(fails[:8]) + ("……" if len(fails) > 8 else "")))
        elif warns:
            results.append(("C3", "文献格式", "WARN", "WARN", "；".join(warns[:8])))
        else:
            results.append(("C3", "文献格式", "PASS", "PASS", f"{refs_n} 条通过基本格式检查"))

        # C4 引用对应
        cited, bad = parse_citations(body)
        listed = [n for n, _ in refs]
        dup = sorted({n for n in listed if listed.count(n) > 1})
        missing = sorted(cited - set(listed))
        uncited = sorted(set(listed) - cited)
        msgs, fail = [], False
        if bad:
            msgs.append(f"异常引用区间：{bad}")
        if dup:
            msgs.append(f"文献表重号：{dup}")
            fail = True
        if missing:
            msgs.append(f"正文引用了但文后未列：{missing}")
            fail = True
        if uncited:
            msgs.append(f"文后列了但正文未引：{uncited}")
            fail = True
        if not cited and refs_n:
            msgs.append("正文未发现 [n] 顺序编码引用")
            fail = True
        if fail:
            results.append(("C4", "引用对应", "FAIL", "FAIL", "；".join(msgs)))
        else:
            results.append(("C4", "引用对应", "PASS", "PASS", f"正文引用 {len(cited)} 个序号，与文后一一对应"))

    # C5 占位符
    placeholders = ["⏳", "TODO", "待填写", "待补充", "待您确认", "待确认", "[待", "【待", "XXX", "placeholder"]
    hits = []
    tmpl_re = re.compile(r"\[(?:\d+\s*[–\-—]\s*\d+\s*字|(?=[^\]]*(?:字|段|条|主题|关键词|年份|个))[^\]]{4,})\]")
    for i, line in enumerate(text.splitlines(), 1):
        for p in placeholders:
            if p in line:
                hits.append(f"L{i}:{p}")
        for m in tmpl_re.finditer(line):
            hits.append(f"L{i}:模板占位{m.group(0)}")
    if hits:
        results.append(("C5", "占位符", "FAIL", "FAIL", "发现占位符：" + "；".join(hits[:8])))
    else:
        results.append(("C5", "占位符", "PASS", "PASS", "无占位符残留"))

    # C6 过度推论词
    over = []
    for i, line in enumerate(body.splitlines(), 1):
        for pat in OVERCLAIM_WORDS:
            if re.search(pat, line):
                over.append(f"L{i}:{pat}")
    if over:
        results.append(("C6", "过度推论词", "WARN", "WARN", "发现需人工确认的词：" + "；".join(over[:10])))
    else:
        results.append(("C6", "过度推论词", "PASS", "PASS", "未发现常见绝对化词"))

    # C7 匿名
    if tpl.get("anonymous", False):
        terms = state.get("anon_terms") or []
        hit_body = [t for t in terms if t and t in body]
        hit_refs = [t for t in terms if t and t in (ref_tail or "")]
        builtin = re.findall(r"(?:我校|本校|我县|我区|我镇)", body)
        if hit_body:
            results.append(("C7", "匿名检查", "FAIL", "FAIL", f"正文发现匿名禁词：{hit_body}"))
        elif hit_refs:
            results.append(("C7", "匿名检查", "WARN", "WARN", f"仅参考文献出现匿名词：{hit_refs}（请确认自引是否暴露身份）"))
        elif builtin:
            results.append(("C7", "匿名检查", "WARN", "WARN", f"正文发现第一人称表述：{sorted(set(builtin))}（匿名活页请确认）"))
        else:
            results.append(("C7", "匿名检查", "PASS", "PASS", "未发现配置的匿名禁词（正文）"))
    else:
        results.append(("C7", "匿名检查", "PASS", "PASS", "非匿名申报，跳过"))

    # C8 教师亲笔字段
    teacher = state.get("teacher") or {}
    need = {
        "core_judgment": "核心判断",
        "practical_suggestions": "实践建议",
        "research_gaps": "研究空白",
    }
    missing_t = []
    for k, label in need.items():
        v = teacher.get(k)
        if isinstance(v, list):
            v = "；".join(str(x) for x in v)
        v = (v or "").strip()
        if len(v) < 8 or "（教师亲笔）" in v or "〔条件〕" in v:
            missing_t.append(label)
    if missing_t:
        results.append(("C8", "教师亲笔", "FAIL", "FAIL", f"缺教师亲笔内容：{missing_t}（写入 review_state.json 的 teacher）"))
    else:
        results.append(("C8", "教师亲笔", "PASS", "PASS", "核心判断/实践建议/研究空白均已填写"))

    # C9 检索留痕
    s_path = os.path.join(dir_path, "02_检索策略与留痕.md")
    if not os.path.exists(s_path):
        results.append(("C9", "检索留痕", "FAIL", "FAIL", "缺少 02_检索策略与留痕.md"))
    else:
        st = read(s_path)
        need_tokens = ["数据库", "检索式", "日期", "命中", "纳入"]
        miss = [t for t in need_tokens if t not in st]
        if miss:
            results.append(("C9", "检索留痕", "FAIL", "FAIL", f"检索留痕缺少：{miss}"))
        elif "待回填" in st:
            results.append(("C9", "检索留痕", "WARN", "WARN", "检索留痕仍有“待回填”格子，交付前请教师补齐"))
        else:
            results.append(("C9", "检索留痕", "PASS", "PASS", "检索留痕字段完整"))

    # C10 证据矩阵
    e_path = os.path.join(dir_path, "03_证据矩阵.md")
    if not os.path.exists(e_path):
        results.append(("C10", "证据矩阵", "FAIL", "FAIL", "缺少 03_证据矩阵.md"))
    else:
        et = read(e_path)
        ecs = sorted(set(re.findall(r"EC-\d+", et)))
        min_ec = int(tpl.get("min_ec") or defaults["min_ec"])
        if len(ecs) < min_ec:
            results.append(("C10", "证据矩阵", "FAIL", "FAIL", f"证据卡 {len(ecs)} 张，低于档位最低 {min_ec} 张"))
        elif "读到原文" not in et and "读原文" not in et:
            results.append(("C10", "证据矩阵", "WARN", "WARN", "证据卡未见“读到原文”状态"))
        elif "仅摘要" in et:
            results.append(("C10", "证据矩阵", "WARN", "WARN", "存在“仅摘要”证据卡，终稿引用前需教师核对原文"))
        else:
            results.append(("C10", "证据矩阵", "PASS", "PASS", f"证据卡 {len(ecs)} 张，含原文状态"))

    # C11 章节字数配比
    sections = re.split(r"^#{2,3}\s+", body, flags=re.M)
    sizes = []
    for sec in sections[1:]:
        title = sec.splitlines()[0].strip()[:24] if sec.splitlines() else ""
        n = word_count(sec)
        if n > 0:
            sizes.append((title, n))
    if len(sizes) >= 2:
        total = sum(n for _, n in sizes)
        big = [(t, n) for t, n in sizes if n / total > 0.7]
        if big:
            t, n = big[0]
            results.append(("C11", "章节配比", "WARN", "WARN", f"章节“{t}”占正文 {n/total:.0%}，结构可能失衡"))
        else:
            results.append(("C11", "章节配比", "PASS", "PASS", "章节字数分布未见单节>70%"))

    # C12 确认门（辅助）
    confirmed = state.get("confirmed")
    if isinstance(confirmed, dict):
        ignore = {"themes", "draft"} if tier == "lite" else set()
        pending = [k for k, v in confirmed.items() if v is not True and k not in ignore]
        if pending:
            results.append(("C12", "确认门", "WARN", "WARN", f"仍有未确认项：{pending}"))
        else:
            results.append(("C12", "确认门", "PASS", "PASS", "各步骤确认门均已确认"))
    else:
        results.append(("C12", "确认门", "WARN", "WARN", "state 未记录 confirmed，无法核验确认门"))

    return results


def main():
    ap = argparse.ArgumentParser(description="课题研究综述终稿机检")
    ap.add_argument("--dir", required=True, help="输出目录")
    ap.add_argument("--file", default=None, help="终稿文件路径")
    ap.add_argument("--state", default=None, help="review_state.json 路径")
    ap.add_argument("--strict", action="store_true", help="WARN 也返回失败")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    args = ap.parse_args()

    res = check(args.dir, args.file, args.state)
    fails = [r for r in res if r[3] == "FAIL"]
    warns = [r for r in res if r[3] == "WARN"]
    passes = [r for r in res if r[3] == "PASS"]

    if args.json:
        print(json.dumps({
            "dir": args.dir,
            "results": [{"id": r[0], "name": r[1], "level": r[2], "status": r[3], "message": r[4]} for r in res],
            "summary": {"pass": len(passes), "warn": len(warns), "fail": len(fails)},
        }, ensure_ascii=False, indent=2))
    else:
        print(f"目标目录：{args.dir}")
        for r in res:
            tag = {"PASS": "✅", "WARN": "⚠️", "FAIL": "❌"}.get(r[3], "?")
            print(f"{tag} [{r[0]}] {r[1]}：{r[4]}")
        print(f"\n结果：{'PASS' if not fails else 'FAIL'}（PASS {len(passes)} / WARN {len(warns)} / FAIL {len(fails)}）")

    if fails:
        sys.exit(1)
    if args.strict and warns:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
