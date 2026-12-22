#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""学位论文一键自检脚本（Python 标准库，无需安装依赖）。

用法：
    python3 check.py .           # 检查当前目录的 Quarto 项目（Windows 上通常是 python）
    python3 check.py /path/to/proj

判定范围：机器可判定的技术条件（清单中标记 🤖 的项）。
人眼项（封面、学校模板一致性、三线表观感等）见 checklist.md。

⚠️ 本脚本只回答「技术条件是否具备」，不回答「论文是否合规」。
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

OK, WARN, FAIL, SKIP = "OK", "WARN", "FAIL", "SKIP"
SYM = {OK: "✓", WARN: "⚠", FAIL: "✗", SKIP: "-"}

results = []


def report(code, item, msg):
    results.append((code, item, msg))
    print(f"  {SYM[code]} [{item:>2}] {msg}")


def section(title):
    print(f"\n{title}")


# ---------- 极简 YAML 映射抽取（不依赖 PyYAML） ----------

def yaml_entries(lines):
    """返回 [(indent, key, value, lineno)]，忽略注释与非映射行。"""
    out = []
    for i, line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())
        if stripped.startswith("- "):
            stripped = stripped[2:].strip()
            indent += 2
        m = re.match(r"^([\w.\-]+)\s*:\s*(.*)$", stripped)
        if m:
            out.append((indent, m.group(1), m.group(2).strip(), i + 1))
    return out


def lookup(entries, path, start=0, parent_indent=-1):
    """按路径找键，返回 (value, lineno, indent)；找不到返回 None。"""
    if not path:
        return None
    key = path[0]
    cand = next(
        (j for j in range(start, len(entries))
         if entries[j][1] == key and entries[j][0] > parent_indent),
        None,
    )
    if cand is None:
        return None
    ind, _, val, ln = entries[cand]
    if len(path) == 1:
        return (val, ln, ind)
    end = cand + 1
    while end < len(entries) and entries[end][0] > ind:
        end += 1
    return lookup(entries, path[1:], cand + 1, ind)


# ---------- 文本清洗 ----------

def strip_code(text):
    """去掉围栏代码块与行内代码，避免把语法示例当成正文。"""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


# ---------- 各项检查 ----------

def check_yaml(root, entries, yaml_path):
    section("A. 模板与配置层")
    if not yaml_path:
        report(FAIL, 6, "找不到 _quarto.yml——请在你的论文项目根目录运行，不要在模板仓克隆目录内运行")
        return None

    fmt = lookup(entries, ["format"])
    if fmt is None:
        report(FAIL, 6, "_quarto.yml 中没有 format: 段")
        return None

    declared = [n for n in ("html", "pdf", "docx")
                if lookup(entries, ["format", n]) is not None]
    top_csl = lookup(entries, ["csl"])
    if top_csl and top_csl[0] and top_csl[2] == 0:
        report(OK, 6, "顶层 csl: 一处声明，三格式共用")
    elif not declared:
        report(FAIL, 6, "format: 下未发现 html / pdf / docx 任何一个格式")
    else:
        missing = [n for n in declared
                   if not (lambda h: h and h[0])(lookup(entries, ["format", n, "csl"]))]
        if missing:
            report(FAIL, 6, f"已声明的格式中缺 csl: {'、'.join(missing)}（多格式著录会不一致）")
        else:
            report(OK, 6, f"已声明的格式（{'、'.join(declared)}）均配置了 csl:")

    crossref = lookup(entries, ["crossref"])
    if crossref is None:
        report(WARN, 15, "未配置 crossref:，图表题注可能显示英文前缀（写法见 README 第 2 步）")
    else:
        want = {"fig-title": "图", "tbl-title": "表", "fig-prefix": "图",
                "tbl-prefix": "表", "eq-prefix": "公式"}
        bad = [k for k, v in want.items()
               if not (lambda h: h and v in h[0])(lookup(entries, ["crossref", k]))]
        if bad:
            report(WARN, 15, f"crossref 中 {'、'.join(bad)} 未设为中文值，题注/引用前缀可能为英文")
        else:
            report(OK, 15, "已配置 crossref: 中文题注标签")

    bib = lookup(entries, ["bibliography"])
    if bib is None or not bib[0]:
        report(WARN, "-", "顶层未声明 bibliography: references.bib")
    return root


def check_reference_doc(root, entries):
    hit = lookup(entries, ["format", "docx", "reference-doc"])
    if hit is None or not hit[0]:
        report(SKIP, 1, "docx 未声明 reference-doc:，跳过样式齐备性检查")
        return
    raw = hit[0].strip().strip("'\"")
    p = Path(raw)
    if not p.is_absolute():
        p = root / p
    if not p.exists():
        report(FAIL, 1, f"reference-doc 指向的文件不存在：{raw}")
        return
    report(OK, 1, f"reference-doc 文件存在：{raw}")

    required = ["Normal", "Title", "Subtitle", "Heading1", "Heading2",
                "Heading3", "Caption", "TableCaption", "ImageCaption",
                "BodyText", "FirstParagraph", "Abstract", "Bibliography"]
    try:
        with zipfile.ZipFile(p) as z:
            xml = z.read("word/styles.xml").decode("utf-8", "ignore")
    except (zipfile.BadZipFile, KeyError) as e:
        report(FAIL, 1, f"无法读取 docx 样式表：{e}")
        return
    ids = set(re.findall(r'w:styleId="([^"]+)"', xml))
    missing = [s for s in required if s not in ids]
    if missing:
        report(FAIL, 1, f"样式缺失：{'、'.join(missing)}（共 {len(ids)} 个样式）")
    else:
        report(OK, 1, f"关键样式齐备（共 {len(ids)} 个样式）")

    # 页眉页脚校名残留（通用模板应清空）
    with zipfile.ZipFile(p) as z:
        hdr = "".join(
            z.read(n).decode("utf-8", "ignore")
            for n in z.namelist()
            if re.search(r"word/(header|footer)\d+\.xml$", n)
        )
    if "江苏大学" in hdr or "论文题目" in hdr:
        report(WARN, 1, "页眉页脚仍有校名或题目占位；若是本校模板可忽略，通用模板应清空")
    else:
        report(OK, 1, "页眉页脚无校名／题目占位残留")


def check_bib(root):
    section("B. 文献层")
    bibs = []
    for p in root.rglob("*.bib"):
        rel = p.relative_to(root).parts
        if any(x in {"_book", ".git", "_freeze", "site_libs"} for x in rel):
            continue
        bibs.append(p)
    if not bibs:
        report(WARN, 7, "未找到 .bib 文件，跳过文献类型码检查")
        return

    counts = {}
    misc_no_url = 0
    for p in bibs:
        text = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"@(\w+)\s*\{", text):
            counts[m.group(1).lower()] = counts.get(m.group(1).lower(), 0) + 1
        # 按花括号配平截取 @misc 条目，避免在 author={...} 的首个 } 处截断误报
        for m in re.finditer(r"@misc\s*\{", text, flags=re.I):
            depth, i = 1, m.end()
            while i < len(text) and depth:
                depth += {"{": 1, "}": -1}.get(text[i], 0)
                i += 1
            if not re.search(r"url\s*=", text[m.start():i], flags=re.I):
                misc_no_url += 1

    known = {"article": "[J]", "book": "[M]", "thesis": "[D]",
             "phdthesis": "[D]", "mastersthesis": "[D]",
             "inproceedings": "[C]", "techreport": "[R]",
             "incollection": "[M]", "patent": "[P]",
             "online": "[EB/OL]", "misc": "[Z/OL]", "standard": "[A]（经 .bib）"}
    mapping = "、".join(f"@{k}→{v}" for k, v in known.items())
    report(OK, 7, f"共 {sum(counts.values())} 条文献：{mapping}")
    if counts.get("standard"):
        report(WARN, 7, f"{counts['standard']} 条 @standard 经 .bib 会输出 [A] 而非 [S]；"
                        '要 [S] 须改走 CSL-JSON "type": "standard"（教材 8.6）')
    unknown = [k for k in counts
               if k not in known and k not in {"string", "preamble", "comment"}]
    if unknown:
        report(WARN, 7, f"非常见类型 {'、'.join('@' + k for k in unknown)}，请核对国标标识")
    if misc_no_url:
        report(WARN, 7, f"{misc_no_url} 条 @misc 无 url 字段，会落成 [Z] 而非 [Z/OL]")

    # 示例文献是否被当真实引用（排除行内代码）
    examples = ["wang2023satisfaction", "ke2019reading"]
    used = []
    for p in list(root.rglob("*.qmd")):
        rel = p.relative_to(root).parts
        if any(x in {"_book", ".git", "_freeze"} for x in rel):
            continue
        text = strip_code(p.read_text(encoding="utf-8", errors="ignore"))
        for key in examples:
            if re.search(r"\[[^\]]*@" + re.escape(key) + r"[^\]]*\]", text):
                used.append(f"{p.name}: {key}")
    if used:
        report(FAIL, 10, "教学示例文献出现在真实引用中：" + "；".join(used))
    else:
        report(OK, 10, "教学示例文献未混入正文引用")


def check_qmd(root):
    section("D. 输出层（源码侧）")
    qmds = [
        p for p in root.rglob("*.qmd")
        if not any(x in {"_book", ".git", "_freeze", "site_libs"}
                   for x in p.relative_to(root).parts)
    ]
    if not qmds:
        report(WARN, 14, "未找到 .qmd 文件")
        return

    handwritten, naked = [], []
    for p in qmds:
        text = strip_code(p.read_text(encoding="utf-8", errors="ignore"))
        if re.search(r"［\s*\d+\s*］", text):
            handwritten.append(p.name)
        # 合法引用组 [@key] / [@a; @b] / [-@key] 不算裸 @
        no_cites = re.sub(r"\[[^\]]*@[^\]]*\]", "", text)
        for m in re.finditer(r"(?<![\w])@([A-Za-z][\w:.-]*)", no_cites):
            key = m.group(1)
            if key.startswith(("fig-", "tbl-", "eq-", "lst-")):
                continue
            naked.append(f"{p.name}: @{key}")

    if handwritten:
        report(WARN, 9, f"出现［数字］固定编号：{'、'.join(handwritten[:5])}"
               "（若为讲解引文写法的例句可忽略；论文正文应改用 [@key]）")
    else:
        report(OK, 9, "正文未发现手写固定编号")

    if naked:
        report(FAIL, 14, f"发现 {len(naked)} 处裸 @（会被 citeproc 当引用键）："
               + "；".join(naked[:5]))
    else:
        report(OK, 14, "未发现裸 @ 引用键")


def main():
    ap = argparse.ArgumentParser(description="Quarto 学位论文一键自检")
    ap.add_argument("project", nargs="?", default=".", help="Quarto 项目根目录")
    args = ap.parse_args()
    root = Path(args.project).resolve()

    print("=== Quarto 学位论文一键自检 ===")
    print(f"项目目录：{root}")
    print("⚠️  只判定技术条件是否具备，不判定论文是否合规。")

    if not root.is_dir():
        print(f"错误：目录不存在：{root}")
        return 2

    yaml_path = root / "_quarto.yml"
    lines = yaml_path.read_text(encoding="utf-8", errors="ignore").splitlines() \
        if yaml_path.exists() else []
    entries = yaml_entries(lines)

    check_yaml(root, entries, yaml_path if yaml_path.exists() else None)
    check_reference_doc(root, entries)
    check_bib(root)
    check_qmd(root)

    n_fail = sum(1 for c, _, _ in results if c == FAIL)
    n_warn = sum(1 for c, _, _ in results if c == WARN)
    print("\n=== 汇总 ===")
    print(f"通过 {sum(1 for c, _, _ in results if c == OK)} 项，"
          f"警告 {n_warn} 项，失败 {n_fail} 项，跳过 "
          f"{sum(1 for c, _, _ in results if c == SKIP)} 项。")
    print("失败项须修正；警告项请人工判断；人眼项见 checklist.md。")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
