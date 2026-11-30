# Quarto 学位论文通用模板脚手架

面向国内高校学位论文写作的一组**中性起点文件**：一份通用 Word `reference-doc` 参考模板、一份国标 GB/T 7714-2015 顺序编码 CSL 样式、一份自检清单与一个一键自检脚本。

配套教材：《Quarto 学位论文写作》（`Ruienzi/quarto-thesis-writing`）。教材第 7 章讲 `reference-doc` 的操作、第 8 章讲 CSL、附录 C 给出精简清单，本仓库提供可直接取用的文件母本。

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

把 `reference-generic.docx` 和 `gb-t-7714-2015-numeric.csl` 放进你的 Quarto 项目，建议放 `templates/` 目录。

### 2. 三格式都声明 CSL

在 `_quarto.yml` 的 `html`、`pdf`、`docx` 三个 format 下**各写一行**（漏一个就会出现三格式著录不一致）：

```yaml
format:
  html:
    csl: templates/gb-t-7714-2015-numeric.csl
  pdf:
    csl: templates/gb-t-7714-2015-numeric.csl
  docx:
    csl: templates/gb-t-7714-2015-numeric.csl
    reference-doc: templates/reference-generic.docx
```

`bibliography: references.bib` 写在 `_quarto.yml` 顶层，三个格式共用。

### 3. 把模板改成你学校的

用 Word 打开 `reference-generic.docx`，按本校规定改这几处：

- **页边距与纸张**：当前是 A4、四边 25.4 mm，按本校要求改；
- **样式字体字号**：改「正文」「标题 1／2／3」「题注」「参考文献」样式的字体字号，不要逐段手动刷格式——直接格式不受 `reference-doc` 控制；
- **标题编号**：若 YAML 里 `number-sections: true`，模板的标题样式**不要**绑自动编号，否则双重编号；
- **封面**：学校封面（双页封面、填空下划线、原创声明、授权页）不在正文流里，单独留成 Word，正文由 Quarto 生成后再拼接。

### 4. 一键自检

在你的 Quarto 项目根目录运行：

```bash
python check.py .
```

脚本会扫 `_quarto.yml` 的 CSL 三格式声明、`.bib` 文献类型码、`reference-doc` 指向与 `.docx` 样式齐备性，逐项给勾或叉。人眼项（封面、学校模板一致性、三线表观感等）仍按 `checklist.md` 手工核对。

## 文献类型码速查

| BibTeX 类型 | 国标文献类型标识 |
|---|---|
| `@article` | `[J]` 期刊 |
| `@book` | `[M]` 专著 |
| `@thesis` | `[D]` 学位论文 |
| `@standard` | `[S]` 标准 |
| `@online` | `[EB/OL]` 网上文献 |
| `@misc` + URL | `[Z/OL]` 其他／联机 |

如果渲染后落成 `[Z]` 或 `[A]`，先查 `.bib` 里的类型码是否写错——**通常不是 CSL 坏了**。

## 许可

- 本仓库自有文件（`reference-generic.docx`、`README.md`、`checklist.md`、`check.py`）：CC BY-SA 4.0。
- `gb-t-7714-2015-numeric.csl`：Zotero 社区样式，CC BY-SA 3.0，署名牛耕田、Zeping Lee，原样保留。
- 教材正文的授权另行决定，不在本仓库范围。
