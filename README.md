# Quarto 学位论文通用模板脚手架

面向国内高校学位论文写作的一组**中性起点文件**：一份通用 Word `reference-doc` 参考模板、一份国标 GB/T 7714-2015 顺序编码 CSL 样式、一份自检清单与一个一键自检脚本。

配套教材：《Quarto 学位论文写作》（随书发行）。教材第 7 章讲 `reference-doc` 的操作、第 8 章讲 CSL、附录 C 给出精简清单，本仓库提供可直接取用的文件母本。

**前置要求**：Quarto ≥ 1.11（教材以 1.11.9 验证）、Python ≥ 3.8（仅 `check.py` 需要，标准库零依赖）。命令中的 `python3` 在 Windows 上通常写作 `python`。

完整示例见配套仓库 [`quarto-thesis-examples`](https://github.com/Ruienzi/quarto-thesis-examples)：四关递进的可运行工程（最小文档、骨架、数据图表、语义链）。本仓库只提供通用模板与自检工具，**不复制示例**；示例仓库也**不复制本仓库文件**，只给链接，避免版本漂移。

## ⚠️ 先读三条边界

1. **通用脚手架不是学校模板。** 它只提供中性的版式骨架与改造起点，最终版式以你所在学校的规定为准。交稿前必须用本校模板复核；不要把本仓库的文件直接当作学校指定模板提交。
2. **CSL 是社区作品，许可必须保留。** `gb-t-7714-2015-numeric.csl` 原样取自 Zotero 社区样式库（作者：牛耕田、Zeping Lee；2024-01-22 更新；CC BY-SA 3.0），文件名简化但**头部作者、许可、更新信息一字未改**。再分发请保留这些信息。
3. **清单是自检，不是裁决。** 勾选通过只说明技术条件齐备，不证明论文合规或学术质量。判定权在校方、盲审专家与答辩委员会。

## 文件清单

| 文件 | 用途 |
|---|---|
| `reference-generic.docx` | 中性 Word 参考模板：50 个 Quarto 所需样式齐备，A4，四边页边距 1440 twips（25.4 mm），页眉已清空校名与题目占位 |
| `gb-t-7714-2015-numeric.csl` | GB/T 7714-2015 顺序编码制参考文献样式（原样复制，保留社区署名与许可） |
| `checklist.md` | 20 项一键检查清单，五组，逐项给出「查什么／怎么查／不通过的表现」 |
| `check.py` | 一键自检脚本，机器可判定的部分自动扫，人眼项回落到 `checklist.md` |

## 快速上手

### 1. 取文件

先把本仓库弄到本地（二选一）：

```bash
git clone https://github.com/Ruienzi/quarto-thesis-template.git
```

或在 GitHub 页面点 Code → Download ZIP 后解压。然后在**你的论文项目根目录**执行：

```bash
mkdir -p templates
cp /path/to/quarto-thesis-template/reference-generic.docx templates/
cp /path/to/quarto-thesis-template/gb-t-7714-2015-numeric.csl templates/
cp /path/to/quarto-thesis-template/check.py /path/to/quarto-thesis-template/checklist.md .
```

即两个母本文件放 `templates/`，`check.py` 与 `checklist.md` 放项目根目录。

### 2. 声明 CSL 与中文题注

`_quarto.yml` 顶层先声明语言与中文交叉引用标签（缺了它，图表题注与目录会是英文 Figure/Table）：

```yaml
lang: zh
bibliography: references.bib
crossref:
  fig-title: "图"
  tbl-title: "表"
  fig-prefix: "图"
  tbl-prefix: "表"
  eq-prefix: "公式"
  chapters: true   # 按章编号，如图 2.1；不需要则删去此行
```

CSL 两种写法等价，任选其一：**顶层一处声明、三格式共用**（教材写法），或在 `html`、`pdf`、`docx` 三个 format 下各写一行（漏一个就会出现三格式著录不一致）。顶层写法：

```yaml
csl: templates/gb-t-7714-2015-numeric.csl
format:
  html:
    toc: true
  pdf:
    toc: true
    lof: true   # 图目录；不需要可删
    lot: true   # 表目录；不需要可删
  docx:
    toc: true
    reference-doc: templates/reference-generic.docx
```

`toc`（目录）、`lof`/`lot`（图/表目录）按本校要求取舍；`number-sections: true` 若启用，模板标题样式不要再绑自动编号（见第 3 步）。

### 3. 把模板改成你学校的

用 Word 打开 `reference-generic.docx`，按本校规定改这几处：

- **页边距与纸张**：当前是 A4、四边 25.4 mm，按本校要求改；
- **样式字体字号**：改「正文」「标题 1／2／3」「题注」「参考文献」样式的字体字号，不要逐段手动刷格式——直接格式不受 `reference-doc` 控制。样式在文件内是英文名（Normal、Heading 1/2/3、Caption、Bibliography），中文 Word 界面显示为中文名，对照着找。注意 DOCX 中图题与表题**共用 `ImageCaption` 样式**，改 `TableCaption` 对表题无效（教材 7.2）；
- **标题编号**：若 YAML 里 `number-sections: true`，模板的标题样式**不要**绑自动编号，否则双重编号；
- **封面**：学校封面（双页封面、填空下划线、原创声明、授权页）不在正文流里，单独留成 Word，正文由 Quarto 生成后再拼接。

### 4. 一键自检

在你的 Quarto 项目根目录运行：

```bash
python3 check.py .   # Windows 上通常是 python check.py .
```

脚本会扫 `_quarto.yml` 的 CSL 声明（顶层或分格式均可）、中文 crossref、`.bib` 文献类型码、`reference-doc` 指向与 `.docx` 样式齐备性，逐项给勾或叉。人眼项（封面、学校模板一致性、三线表观感等）仍按 `checklist.md` 手工核对。请在你的论文项目根目录运行，不要在模板仓克隆目录内运行。

### 5. 渲染

```bash
quarto render --to html
quarto render --to docx
quarto render --to pdf    # 需 TinyTeX/TeX，中文排版配置见教材 7.6
```

注意：分格式渲染会清理 `_book/` 中其他格式的产物；要三格式产物并存，用不带 `--to` 的 `quarto render` 一次出齐（前提是三格式都声明且 PDF 环境就绪）。

## 文献类型码速查

| BibTeX 类型 | 国标文献类型标识 |
|---|---|
| `@article` | `[J]` 期刊 |
| `@book` | `[M]` 专著 |
| `@thesis`、`@phdthesis`、`@mastersthesis` | `[D]` 学位论文 |
| `@inproceedings` | `[C]` 会议论文 |
| `@techreport` | `[R]` 报告 |
| `@incollection` | `[M]` 专著析出文献 |
| `@patent` | `[P]` 专利 |
| `@online` | `[EB/OL]` 网上文献 |
| `@misc` + URL | `[Z/OL]` 其他／联机 |
| `@standard`（经 `.bib`） | `[A]`——见下注 |

**标准文献注意**：`.bib` 里的 `@standard` 经 Pandoc 映射为 CSL 的 `legislation`，输出 `[A]` 而非国标的 `[S]`，错不在 CSL（教材 8.6）。要得到 `[S]`，该条目须改走 CSL-JSON，写 `"type": "standard"`。

除标准条目外，如果渲染后落成 `[Z]` 或 `[A]`，先查 `.bib` 里的类型码是否写错——**通常不是 CSL 坏了**。

## 许可

- 本仓库自有文件（`reference-generic.docx`、`README.md`、`checklist.md`、`check.py`）：CC BY-SA 4.0。
- `gb-t-7714-2015-numeric.csl`：Zotero 社区样式，CC BY-SA 3.0，署名牛耕田、Zeping Lee，原样保留。
- 教材正文的授权另行决定，不在本仓库范围。
