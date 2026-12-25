# 字体、排版与颜色规范（跑步与力量训练类多类别 EPUB）

本文件适用于跑步、马拉松、力量与体能训练类 EPUB 的中文排版修订。核心目标：

1. 正文与标题保持原书的文字颜色、底色与版式结构。
2. 中英文混排时选用风格相近的开源中文字体，并以字体族、字重、字号层级做出区分度。
3. 正文使用相对单位并继承阅读器字号设置，不锁死字号。
4. 任何字体/CSS/排版修改之后，重新核对页码锚点与内部超链接，避免中文成品出现跳转错位或失效。

纯文学书通常只有“正文 + 一级标题 + 二级标题”三类；训练书、教材、工具书还有章题、节题、图注、表注、图例编号、目录、表格、索引、术语表、注释、资料来源等多类文本，**不能照搬一套简单的 `book.css` 后覆盖全书原样式**，必须按原书 class 体系做层级映射。

---

## 一、硬规则

- **颜色只保留，不覆盖**：不得用新 CSS 改写原书的 `color`、`background-color`。追加的字体规则里不要出现颜色声明；修改前后统计原 CSS 与成品的颜色声明数量与取值。
- **`body` 不设固定字号**：不要写 `body { font-size: 16px; }`、`font-size: 1rem` 之类锁死阅读器字号；让正文继承阅读器默认字号。
- **正文使用相对单位**：正文、图注、表注、标题字号用 `em`（标题），段首缩进用 `2em`，段距用 `em`；不得用 `text-indent: 24px`、`font-size: 12pt` 等固定值控制正文。
- **CSS 集中管理**：正文段落全部用普通 `<p>`，不要用 `<div>` / `<span>` 冒充段落；正文段落不写行内 `style`，字体、行距、缩进、段距统一由 CSS 控制。
- **XHTML 必须引用样式表**：正文 XHTML 都通过 `<link rel="stylesheet" href="..."/>` 引用 CSS；检查 CSS 实际打包在 EPUB 内且路径可解析。纯图片封面/书名页若原书本身无 CSS 链接且无正文，可保持原样并在问题记录说明。
- **标题选择器统一**：章标题用章标题类（如 `.chapter-title h1` 或原书章标题 class），节标题统一用 `h2` / `.section h2`；不要每章单独定义一套字号。
- **字体文件完整**：每个字族、每个字重用**一个完整 TTF**，不要按 `unicode-range` 拆成多个子集面。详见第二节。

---

## 二、字体方案：Noto Serif SC + Noto Sans SC

### 1. 两套字族与四个 TTF

| 角色 | 字族 | 字重文件 |
| --- | --- | --- |
| 正文、段落、列表、正文引文 | `Noto Serif SC`（思源宋体） | `NotoSerifSC-Regular.ttf`、`NotoSerifSC-Bold.ttf` |
| 标题、图注表注、图例编号、目录、表格、索引、术语表、注释 | `Noto Sans SC`（思源黑体） | `NotoSansSC-Regular.ttf`、`NotoSansSC-Bold.ttf` |

- 每个项目保留一个共享的 `master_fonts/` 目录，放上述 4 个完整 TTF；各本 EPUB 把副本嵌入自己的字体目录（如 `OEBPS/fonts/`、`fonts/`、`OPS/fonts/`），并逐个登记进 OPF manifest（`media-type="application/x-font-ttf"`）。
- **复用前作字体不等于覆盖新书字符**：上一轮合并出的“完整 TTF”只是当时各书字符集的并集（例如 8 本并集约 2953 字，复制给《汉森半程马拉松训练法》的版本只有 2075 字），新书仍可能有大量缺字（半马实测缺 145 字）。复制后必须按**当前成品全部可见字符**重算 4 个 TTF 的 cmap；缺字不为 0 时，用当前全书字符通过 Google Fonts `text=` 分块（每块 ≤450 字）分别拉取 Noto Serif SC / Noto Sans SC 的 400/700，再用 `fontTools.merge.Merger` 合并为每族每字重 1 个 TTF，重新核查到缺字 0 再嵌入。只把多个 TTF 合成一个、不写 `unicode-range` 还不够：缺字仍会回退系统字体，表现为个别字笔画明显偏粗或偏细。
- **FRR 实测补充**：即使复用 `Hansons Marathon Method/epub_work/master_fonts/` 的 2953 字母版，对《更快路跑》仍缺 41 字；直接复制前作 4 个 TTF 则缺 318 个可见字符（含版权声明固定字“译”，导致 `add_colophon_badge.py` 报四个字体均缺字）。可靠流程是**以当前成品为准**：收集全部 XHTML 可见文本（含英文参考文献、OPF/NCX、封面/书名页 `<title>`、版权固定字串 `License译文授权见随书许可声明。翻译：Deepseek V4.1 Flash-1214`、ASCII 可打印字符），`TTFont.getBestCmap()` 求并集差得出缺字，按码点向 Google Fonts `text=` 拉缺失块（FRR 1 块覆盖 318 字），对 4 个 TTF 分别 `fontTools.merge.Merger([当前 TTF, 缺失块])` 合并，再验 uncovered 0。`add_colophon_badge.py --master-epub` 只能合并母版已有字形，不能代替新书缺字流程。
- **在成品上查字符集，不只在译文 txt 上查**：成品里的 OPF 简介、NCX、封面/书名页 `<title>`、版权页、索引、恢复的 span 文本都可能引入新字（半马最终唯一字符 1911 个，而旧字体只覆盖其中 1766 个）；每次改文案/元数据/后处理后都要重跑 `TTFont.getBestCmap()` 全覆盖检查。
- CSS 里写 4 个 `@font-face`，每个 `@font-face` 对应一个字族的一个字重，**不写 `unicode-range`**：

```css
@font-face { font-family: 'Noto Serif SC'; font-style: normal; font-weight: 400; font-display: swap; src: url('../fonts/NotoSerifSC-Regular.ttf') format('truetype'); }
@font-face { font-family: 'Noto Serif SC'; font-style: normal; font-weight: 700; font-display: swap; src: url('../fonts/NotoSerifSC-Bold.ttf') format('truetype'); }
@font-face { font-family: 'Noto Sans SC'; font-style: normal; font-weight: 400; font-display: swap; src: url('../fonts/NotoSansSC-Regular.ttf') format('truetype'); }
@font-face { font-family: 'Noto Sans SC'; font-style: normal; font-weight: 700; font-display: swap; src: url('../fonts/NotoSansSC-Bold.ttf') format('truetype'); }
```

- `@font-face` 的 `url()` 是**相对 CSS 文件所在目录**的：`OEBPS/css/style.css` 用 `../fonts/...`，根目录 `stylesheet.css` 用 `fonts/...`。修改后逐条把 CSS URL 解析成 zip 内目标路径，必须全部存在。
- 移除原书旧字体：删除旧 `@font-face`、旧字体文件（如 Overpass、Charis）以及 OPF 里对应的旧 `<item>`，避免旧字体条目残留或与新字体冲突。

### 2. 为什么禁止按 `unicode-range` 拆子集

《汉森马拉松训练法》曾把每族每字重拆成 5 个 `unicode-range` 子集。用户反馈第 153 页“精英计划训练日志示例”的“英计训”三字明显比其他字粗；排查发现这三字恰好都落在 `NotoSansSC-700-04.ttf` 一个子集，其余字分属 01/02/03。各子集 OS/2 字重与 PIL 墨迹厚度都正常，问题出在部分阅读器对多子集 `@font-face` 的处理差异。

处理：

- 用 `fontTools.merge.Merger` 把同族同字重的多个 TTF 合并成一个完整 TTF。
- 验证合并前后 cmap 并集一致，再删除旧子集，CSS 改成 4 个不带 `unicode-range` 的完整 `@font-face`。
- 每个完整 TTF 约 1.1—1.5 MB，四个文件约 5 MB；EPUB 体积增长通常可接受。
- 后续同系列书、前作修订都必须直接使用 4 个完整 TTF，不要再用 Google Fonts `text=` 分块拉取多面子集后直接嵌入。

**排查口诀**：同一句话里个别字笔画明显偏粗/偏细，先查 `@font-face` 是否有多个 `unicode-range` 子集，再查是否有旧字体残留或 CSS `!important` 覆盖；不要先怀疑译文内容。

### 3. 字符覆盖与缺字

- 用 `fontTools.ttLib.TTFont(fn).getBestCmap()` 取四个 TTF 的 cmap 并集，覆盖成品全部可见字符，缺字必须为 0。
- 字符集要包含：`translated/` 全文、`toc_map.tsv`、`glossary.tsv`、OPF 中文元数据（`dc:description` 等）、封面/书名页文字、ASCII 可打印字符、中文标点、NBSP（`\u00a0`）与书名号/引号等。
- **任何正文用字变化都要重新检查字符覆盖**。例如《汉森马拉松训练法》把 `Hasegawa` 统一为“长谷川”后新增“川”字，旧子集立刻漏字。
- 常见漏字：`⅛`（U+215B）、下标数字 `₀₁₂₃`、BOM `\ufeff` 等。可见的 `1⅛英寸` 在字体子集无 U+215B 时会回退系统字体、造成局部字形不一致：优先扩展字体覆盖；若保持 4 个既有 TTF，可把 `1⅛英寸` 等价写成 `1.125英寸`，并**同步修改 `epub_work/translated/` 对应文件**，否则 `qa_epub.py` 的译文一致性检查会失败。
- 不可见的 `\ufeff`/BOM 不算可见缺字；不能把仅不可见字符未覆盖当作排版失败，但可见字符缺字不能忽略。

---

## 三、多类别字体层级映射

有原书 CSS 时，**保留原书 primary CSS，只在其末尾追加** `@font-face`、`body` 字体族和按原 selector 派生的 `font-family`/`font-weight`/`tabular-nums` 规则；不要重写/删掉原书 class 与版式。以下表格用于确定层级方向与新建样式表时的基线。

| 类别 | 常见 selector（按原书实际 class 取并集） | 字族与字重 | 版式基线 |
| --- | --- | --- | --- |
| 正文、段落、列表正文 | `body`、`p`、`li`、`dd`、普通 `div` 文本 | Noto Serif SC 400 | `body` 不设 `font-size`；`line-height: 1.75`；`p { margin: 0.45em 0; text-indent: 2em; text-align: justify; }` |
| 章标题 | `.chapter-title h1`、`h1`、原书章题 class（如 `.h2f/.h2fa/.h2cn`） | Noto Sans SC 700 | 居中；`2.1em`；`letter-spacing: 0.08em`；不逐章另设字号 |
| 节标题 | `.section h2`、`h2`、原书节题 class（如 `.h3/.h4`） | Noto Sans SC 700 | 左对齐；`1.25em`；左侧 `4px solid #8a6d3b` 竖线；`line-height: 1.45` |
| 三级以下标题 | `h3`–`h6`、原书小标题 class | Noto Sans SC 700 | 按级别递减：1.1em / 1.05em / 1em / 0.95em |
| 章副标题 | `.chapter-title .subtitle` | Noto Sans SC 400 | `1.05em`；居中；`text-indent: 0`；`color: #4a4a4a` |
| 正文引文/诗句 | `blockquote.verse`、`blockquote p` | Noto Serif SC 400 | 左右缩进 `1.8em`；左边线 `3px solid #b7a17a`；浅底色 `#faf8f2`；`p { text-indent: 0; text-align: left; }` |
| 图注、表注、照片说明 | `.crtf`、`.tt`、`.cap`、`.tabcaption`、`.fig-caption*`、`figcaption`、`caption` | Noto Sans SC 400（可给编号加 700） | `0.88–0.92em`；`text-indent: 0`；按原书居中/左对齐；保留原颜色 |
| 图例编号、图表号 | `.num`、`.num0`、`.tnum`、`.fig*`、`.tab*`、`.key*` | Noto Sans SC 700 | `font-variant-numeric: tabular-nums;`；可与图注同字号 |
| 目录 | `.toc*`、`.tocp`、`.tocf*`、`.tocc`、`nav` | Noto Sans SC 400/700 | 目录项与页码拉开层级；页码 `tabular-nums` |
| HTML 表格 | `table`、`th`、`td`、`.tb*`、`.tch*`、`.th*`、`.kf` | Noto Sans SC 400；`th` 700 | `tabular-nums`；`page-break-inside: avoid`；固定列宽/通栏按项目既有脚本处理 |
| 索引 | `.ix`、`.ixs`、`.ixa`、`.txni-index`、`.index*` | Noto Sans SC 400 | `0.84em`；保留悬挂缩进；条目与页码间全角空格；页码用 `tabular-nums` |
| 参考文献（保留英文原文） | 原书 `.msonormalcxsp*`/`.authlist*`/`.authors`/`.reference` 等混杂 class | Noto Serif SC 400 | 统一为单一 `p.ref-entry`；`0.9em`；`line-height:1.55`；`text-align:left; text-align-last:left`；`text-indent:-1.2em; margin:0.32em 0 0.32em 1.2em`；内部 `span` 继承字号 |
| 术语表 | `.gl`、`table.gl` | Noto Sans SC 400 | `0.84em`；固定表格布局；保留原有词条/译文列结构 |
| 注释、资料来源、版权小字 | `.copy*`、`.sou*`、`.note*`、`.hang1` | Noto Sans SC 400 | `0.85em` 左右；保留原书缩进与颜色 |
| 版权页项目声明区 | `.project-colophon`、`.project-colophon p`、`.project-colophon .colophon-line`、`.colophon-icon` | Noto Sans SC 400 | `0.85em`；`line-height:1.5`；左对齐、`text-indent:0`；四行含图标；见第九节 |
| 英文代码/公式等宽内容 | 仅原书确有 `monospace` 语义的 class | 保留 `monospace` 或 Noto Sans Mono | 不要强行把代码/表格符号改成宋体 |

要点：

- `body` 字体族写 `'Noto Serif SC', 'Songti SC', 'SimSun', serif`；黑体组写 `'Noto Sans SC', 'Heiti SC', 'SimHei', sans-serif`。
- `derive_font_overrides` 可以从原 CSS 的 `font-family` 声明反推哪些 selector 原本是 sans/serif，再统一映射到两套 Noto；遇到原书粗体类（如 `p.calibre21`、`.calibre3`）要显式补丁，避免正文误用黑体或粗细混杂。
- 表格、图注、目录、索引里的数字加 `font-variant-numeric: tabular-nums`，使页码、配速、时间列对齐。
- 原有 CSS 里可能有 `font-family: X !important;`；追加规则前先扫描 `font-family...!important` 与行内 `style="...font-family..."`，否则新字体不会生效或局部不统一。
- 不改原书字号、行距、边距与颜色声明；以上数值是**新建或纯文本重建时的基线**，不是覆盖已有版式的命令。
- **参考文献混排（《跑步的科学》经验）**：不要只追加 `p { text-align:left }`，原书同一文献表里 `msonormalcxsp*`/`authlist*`/`authors`/`reference`/`rprtbody` 混用、部分包 `span.calibre61`（0.75em），高优先级 class 会继续造成字号不一；`text-align:justify` 还会把短行单词拉散。把所有非空条目统一设 `class="ref-entry"`，CSS 同时写 `p.ref-entry` 与 `p.ref-entry span { font-size:inherit }`；只改 class/CSS，不动文字、id 与链接；写入项目 postprocess 脚本保证重建后可复现。
- **FRR 原生 HTML 表格层级**：表题 `.table-caption` 用 Noto Sans SC 400、`0.9em`、居中、`text-indent:0`、`page-break-after:avoid`；表号 `.table-num` 与表题可用 `span`，编号不改文本；表注 `.table-note` 用黑体 `0.82–0.85em`、左对齐、`text-indent:0`。表体 `table.data-table` / `table.schedule-table` 用黑体、`font-size:0.78em`（附录密表 `0.68em`，周计划 `table-layout:fixed`、`0.72em`）、`border-collapse:collapse`、`width:100%`、`font-variant-numeric:tabular-nums`、`page-break-inside:avoid`；单元格 `padding:0.3em 0.4em; vertical-align:top; text-align:left; text-indent:0; overflow-wrap:anywhere; word-break:break-word`，表头 700、下边框 2px 实线。所有表格样式写进 `book.css`，不在 `<table>`/`<td>` 上写行内样式；外层 `.table-block`/`.table-outer` 只负责边距与 `page-break-inside:auto`。
- **合并 CSS 的 `@charset` 与注释**：把原 `stylesheet.css`/`page_styles.css` 与新增 typography CSS 拼成一个 `book.css` 时，`@charset "utf-8";` 只保留文件最开头一次，不能随追加段重复；追加段即使注释也不要出现 `unicode-range` 字面串（自动验收按全文匹配会误报），改写为 “single face per family/weight”。

---

## 四、CSS 模板（新建/纯文本重建用）

仅在项目没有既有版式 CSS，或需要按用户要求重建一个通用 `book.css` 时使用。路径按 EPUB 结构放 `OEBPS/book.css`，所有正文 XHTML 用 `<link rel="stylesheet" href="book.css"/>` 引用。

```css
@charset "utf-8";
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; max-width: 100%; }

@font-face { font-family: 'Noto Serif SC'; font-style: normal; font-weight: 400; font-display: swap; src: url('fonts/NotoSerifSC-Regular.ttf') format('truetype'); }
@font-face { font-family: 'Noto Serif SC'; font-style: normal; font-weight: 700; font-display: swap; src: url('fonts/NotoSerifSC-Bold.ttf') format('truetype'); }
@font-face { font-family: 'Noto Sans SC'; font-style: normal; font-weight: 400; font-display: swap; src: url('fonts/NotoSansSC-Regular.ttf') format('truetype'); }
@font-face { font-family: 'Noto Sans SC'; font-style: normal; font-weight: 700; font-display: swap; src: url('fonts/NotoSansSC-Bold.ttf') format('truetype'); }

html, body { margin: 0; padding: 0; max-width: 100%; }

body {
  font-family: "Noto Serif SC", "Songti SC", "Source Han Serif SC", "SimSun", serif;
  line-height: 1.75;
  color: #1b1b1b;
}

p {
  margin: 0.45em 0;
  text-indent: 2em;
  text-align: justify;
}

h1, h2, h3, h4, h5, h6 {
  font-family: "Noto Sans SC", "Heiti SC", "SimHei", sans-serif;
  font-weight: 700;
}

h1 { font-size: 1.55em; margin: 1.2em 0 0.8em; text-align: center; }
h2 { font-size: 1.25em; margin: 1.1em 0 0.7em; line-height: 1.45; }

.section h2 {
  text-align: left;
  padding-left: 0.3em;
  border-left: 4px solid #8a6d3b;
}

.chapter-title { text-align: center; padding-top: 2.2em; }
.chapter-title h1 { font-size: 2.1em; letter-spacing: 0.08em; margin-bottom: 0.4em; }
.chapter-title .subtitle { font-size: 1.05em; text-align: center; text-indent: 0; color: #4a4a4a; margin-top: 0.6em; }

blockquote.verse {
  margin: 1em 1.8em;
  padding: 0.6em 1em;
  border-left: 3px solid #b7a17a;
  background: #faf8f2;
}
blockquote.verse p { text-indent: 0; margin: 0.25em 0; text-align: left; }

/* 多类别书必须补下面这些层级，不能只有 h1/h2 + p */
figure figcaption, .fig-caption, .crtf, .tt, .cap, caption {
  font-family: "Noto Sans SC", "Heiti SC", "SimHei", sans-serif;
  font-size: 0.9em;
  text-indent: 0;
}

table, th, td, .toc, .tocp, .tocf, .tocc, .ix, .gl {
  font-family: "Noto Sans SC", "Heiti SC", "SimHei", sans-serif;
}
table, td, th, .num, .tnum, .ixs { font-variant-numeric: tabular-nums; }
/* 卷尾索引页码链接：保留原色，改用棕金色点状下划线，不出现阅读器默认蓝/紫 */
p.Index a.index-link, p.Index-sub a.index-link, p.Index-sub-1 a.index-link,
p.indexmain a.index-link, p.indexsub a.index-link, p.indexmain1 a.index-link {
  color: inherit;
  text-decoration: none;
  border-bottom: 1px dotted #8a6d3b;
}
```

注意：无论使用模板还是追加到原 CSS，以下三类文件/规则组合都要按上面的层级表补齐：**图注/表注、图表编号、目录/表格/索引**。不要因为模板只列了 `h1, h2, p` 就遗漏这些类别。

---

## 五、验证与验收清单

### 1. 结构与 CSS

- `zipfile` / 解包检查：CSS 文件实际在 EPUB 包内；正文 XHTML 的 `<link rel="stylesheet" href="..."/>` 指向存在文件；`OEBPS/book.css` 若使用，确认 manifest/spine 也正确登记。合并 CSS 时检查 `@charset` 只出现于文件首行一次，全文无 `unicode-range` 字面串（注释也不行）。
- 统计 `@font-face` 数量 = 4（或按实际字族/字重 = 4），且每个 `url()` 解析到 zip 内存在的 `.ttf`；OPF `<manifest>` 中 4 个字体条目齐全，旧字体文件与旧 `<item>` 已清理。
- 若注入原生 HTML 表格：检查 HTML `<table>` 数量与目标一致、旧表格图片在 XHTML/OPF/zip 中均为 0、原 `id` 与表号锚点全保留、内部链接 0 断链；记录注表前 `_pretables.epub` 的 `qa_epub.py` PASS 作为块对齐基线，最终成品另做专项审计（`td/th` 会导致旧 QA leaf-block 计数不匹配，不能据此误判或虚报 PASS）。
- `body` 规则不得含 `font-size`；正文 `p` 不得含行内 `style` 与 `font-family`；不得出现 `text-indent: Npx`；公众号/正文里不能有固定 `px`/`pt` 正文字号。
- 原有颜色声明数量与取值与源书一致；追加 CSS 中不应出现新的颜色覆盖（除非用户明确要求重设主题）。

### 2. 字形与渲染

- 用 `fontTools` 验证 4 个 TTF 的 cmap 并集覆盖成品全部可见字符，缺字 0；同时确认每个字族 400/700 两个文件都存在。
- 抽检章题、节题、正文、图注、表注、图表号、目录、表格、索引各页：正文字体为宋体、标题/表格/图注为黑体、图注字号小于正文、编号和表格数字等宽对齐。
- 用 Edge headless 截图校验时换新 `--user-data-dir` 或在 URL 加 `?v=N`，避免旧缓存；至少看一页正文、一页表格/图注、目录页和封面。
- 发现同一句个别字笔画粗/细不一致：检查是否还存在 `unicode-range` 子集、旧 `@font-face`、`font-family ... !important` 或行内字体；恢复到“4 个完整 TTF + 无 `unicode-range`”。

### 3. 锚点与内部超链接回归（每次改 CSS/字体后都做）

CSS 修改本身不应改 `href`/`id`，但任何重建/后处理都可能丢锚点，交付前固定执行：

```powershell
python <skill>\scripts\qa_epub.py --epub <成品.epub> --manifest epub_work\manifest.json --translated epub_work\translated --source <原书.epub>
python <skill>\scripts\audit_links_anchors.py <原书.epub> <成品.epub>
```

并补充检查：

- 源/成品每个文档的 `id` 集合一致，内部 `href` 计数与顺序一致，断链为 0。
- 页码锚点按前缀实际统计：有的书用 `page_*`，有的用 `pg_*`，不要只认 `page_`；原书锚点分布正确时保留锚点与显示页码，不重新编号。若索引原本没有页码链接、旧 `pageMap_*` 错位或仍带 Kindle/印刷版说明，按 `references/pitfalls-and-fixes.md` 第 10 节“索引重构”重新定位当前正文块并插入新锚点（80/20：398 个 `idx8020refNNN`；汉森半马：复用 293 个 `page_N`，1304 个链接），旧说明删除/替换。
- URL 编码路径先 `urllib.parse.unquote()`：如文件名含 `%21` 对应 `!`，不解码会假报大量 broken。
- 缺失锚点恢复要按源/成品块对齐（`align_blocks` + `node_path(el, root)`），不要把锚点移到相邻段落；目录 `li`、索引 `li` 与正文链接逐块对齐恢复，保留已有空锚点的 `id` 与属性。
- 若此前版式重排导致块序号偏移（如版权页表格重排），不能只看块序号，要核对对应块文本；若译文主动合并同段重复图号（“图中/表中/如图所示”）而不重复挂链，需在问题记录说明并确认 `broken == 0`。
- 外部推广链接前序清理造成的外链减少（如 19→1、20→1）不算内部链接回归，内部链接与外部链接分开统计。

### 4. 记录

- 在《翻译要求与问题记录.md》登记：字体文件与字族映射、层级 selector 分组、颜色声明核对数、锚点/内链恢复数量与例外、QA/审计结果。
- 新踩坑同步更新本文件与本 skill 的 `references/pitfalls-and-fixes.md`。

---

## 六、常见问题与处置

| 现象 | 根因 | 处置 |
| --- | --- | --- |
| 同一标题里个别字特别粗/细（如“英计训”） | 同字族同字重被拆成多个带 `unicode-range` 的 TTF 子集，阅读器对子集处理不一致 | 用 `fontTools.merge.Merger` 合并为 4 个完整 TTF，去掉 `unicode-range`；核对 cmap 并集 |
| 已改成 4 个单文件 TTF 后，新书仍有部分字偏粗/细 | 复用了前作合并字体，其 cmap 只覆盖前作字符集；新书缺字回退系统字体 | 对当前成品全字符重算 cmap，缺字必须 0；按当前全书字符重抓分块并合并 4 个单文件 TTF |
| 阅读器改字号无效，正文大小不动 | `body` 或正文 class 写了固定 `px`/`pt`/`rem` 字号 | 删除 `body font-size`，正文继承阅读器字号；仅标题用 `em` |
| 正文首行缩进写死成 `24px` | 照搬固定像素模板 | 改为 `text-indent: 2em` |
| 部分页面仍是旧字体/西文字体 | 旧 `@font-face`、旧字体 manifest 项未删，或原 CSS 有 `font-family ... !important` / 行内样式 | 清理旧字体文件与 OPF 项；扫描 `!important` 与 `style=`；把追加规则放在 CSS 末尾 |
| 标题和正文全都变成同一字体 | 只追加了 `body { font-family }`，没有按原 class 映射标题/图注/表格 | 用 `derive_font_overrides` 或显式 selector 分组，按第三节层级表补齐 |
| 文字颜色被改掉 | 新模板覆盖原书 `color/background-color` | 只追加字体规则；逐本核对原 CSS 颜色声明的数量与取值 |
| 图表号/表格数字不对齐 | 未设等宽数字 | 图表号、表格单元格、目录/索引页码加 `font-variant-numeric: tabular-nums` |
| 个别符号/分数缺字回退 | 字体子集无 U+215B 等字形 | 扩展字体或等价改写（如 `1⅛`→`1.125`），同步 `translated/` 后重跑 QA |
| 改字体后目录/索引跳转异常或变少 | 后处理丢空 `<a id>`、目录/索引重写清掉属性、`href` 未对准 | 用块对齐恢复缺失锚点与链接；保留 `li` 原有 `attrib`；修复后重跑 `audit_links_anchors.py` |
| 审计显示大量 broken 但实际链接存在 | 文档名含 `%21` 等 percent-encoding 未解码 | 审计前 `urlparse.unquote` |
| 索引跳转“页码不对”或索引完全没有链接 | 把旧印刷页码/旧 `pageMap_*` 当跳转目标；索引原本是纯文本 | 现成 `page_N` 分布正确时保留显示页码并包 `<a class="index-link" href="Doc#page_N">`；旧锚点错位/缺失时按词条在当前正文块语义定位、插入新锚点再包装；删除 Kindle/印刷版旧说明，改“点击页码可直接跳转到正文对应位置。”；验收 0 断链 |
| 只有封面/书名页没引用 CSS | 纯图片页原书本身没有 `<link>`，无正文可排版 | 可保持原样并在问题记录说明；正文 XHTML 必须全部引用 CSS |
| 低清表图字小模糊、手机阅读器放不大 | 原图 PPI 低或列密，Pillow 重绘仍是固定位图 | 整理数据生成原生 HTML `<table>` 替换原图块，保留 ID/锚点；验 XML、旧图引用 0、内链 0 断链、字体缺字 0 |
| 注表后 `qa_epub.py` 报块数/译文块大量不一致 | 新增 `td/th` 被计为 leaf block，旧块对齐口径失效 | 对注表前 `_pretables.epub` 跑 QA 必须 PASS；最终成品另跑结构/XML/链接/字体/表格/版权专项审计，不宣称最终成品过旧 QA |

---

## 七、工具与函数接口

位置：`scripts/epub_polish_lib.py`。

- `read_epub(path)` / `write_epub(path, order, payload, meta)`：直接读写 zip 成员，保持 mimetype 首项 STORED。
- `patch_css_fonts(payload, css_path, opf_path, font_dir, master_dir, remove_font_item_markers=(), extra_css='', skip_override_selectors=())`：
  - 向指定 CSS 末尾追加 4 个 `@font-face`、`body` 字体族与按原 CSS 派生的映射规则；
  - 复制 4 个 TTF 到 `font_dir`，更新 OPF manifest（移除旧字体项并登记 `noto-cjk-01..04`）；
  - 追加的 CSS 以 `/* Embedded open-source CJK fonts:` 起头，便于重复运行时先截断旧段再重建，保证幂等；
  - `remove_font_item_markers` 传旧字体文件名/id 片段（如 `Overpass`、`Charis`），清理旧 OPF 字体项；
  - `extra_css` 放项目-specific 的 selector 分组（标题、图注、表注、图例、目录、表格、索引等）；`skip_override_selectors` 排除不应被改映射的 selector。
- `derive_font_overrides(css_text, skip_substrings=())`：从原 CSS 的 `font-family` 声明自动区分 serif/sans 并生成 Noto 映射；过滤 `monospace`/`dingbat` 等。
- `font_face_css(css_rel_to_fonts, files=...)`：生成 4 个完整 TTF 的 `@font-face`。
- `align_blocks(src_root, out_root)` / `align_get(amap, src_root, el)` / `node_path(el, root)`：结构路径块对齐；**`node_path` 必须传两个参数 `(el, root)`**。
- `restore_anchors_aligned(src_root, out_root)`：按对齐块恢复缺失空锚点；注意图片邻接启发式可能把锚点落到图块，逐项目审计。
- `restore_inline_anchors`、`restore_full_block_links`、`wrap_first_unlinked_label`：用于按块恢复内联锚点与整块/局部链接。

验收脚本：

- `scripts/qa_epub.py`：结构/XML/引用/译文一致性，要求 errors 0、warnings 0、XML 解析失败 0。
- `scripts/audit_links_anchors.py <源> <成品>`：ID、块位置、内部链接顺序、页码锚点与断链审计。注意它只按 `page_` 前缀统计页码锚点，使用 `pg_*` 的书页锚点统计为 0 是口径问题，仍需看 ids missing 与 broken。
- 项目级 `epub_work/build/audit_all_polish.py`（示例实现）：可统一检查 zip/mimetype、XML、全部 ID、内部链接（含 URL 解码）、颜色声明、4 个 TTF、可见字符 cmap 覆盖、CSS link 与 body 字体规则。

## 八、《跑步的科学》补充（Word 转换书）
- Word 转来的 EPUB 节标题常是普通 `<p class="msonormal*"><strong>…</strong></p>`，改标签为 `<h2>` 会让锚点审计报 block-position changed；可保留原 `<p>`，给节标题加 `id="toc-sec-N"` 并用 `p[id^="toc-sec-"]` 在 CSS 中做黑体 1.25em/左竖线层级，锚点位置不变。
- 原书 `body` 可能残留 calibre 生成的 `font-size: 1.29167em`；追加 `body { font-size: inherit; line-height:1.75; }` 覆盖，否则阅读器字号被锁死。
- 目录本身残缺时，按译文目录清单重建 TOC 页并为每条生成 `partXXXX.html#anchor`；原 14 个 TOC 链接保留，其他章用 h1 现有 id，节用新 `toc-sec-N`。NCX 同步重建合法 2 层结构。`audit_links_anchors.py` 会因目录链接数量/顺序变化报 AUDIT FAIL，应单列“目录重建预期差异”，以 ids missing=0、broken=0 为准。
- 含精确数字的训练计划表（每周计划表/成绩表）不要交给图像生成模型翻译，模型会改数字。**低清/模糊表图优先改原生 HTML `<table>`**（FRR 80 张训练计划、配速表、附录表全部转为中文 HTML 表格，原表图与引用清零）；只有清晰、结构简单或确需保留原版式的少量表图才用 Pillow 网格/OCR 重绘。文字框、流程图、示意图可批量 image_edit 后 Pillow 缩回原像素尺寸再 `replace_images.py`。表格数据中的 `<`/`&` 必须在生成阶段写成 `&lt;`/`&amp;`，注入后逐篇 `ET.fromstring` 验证。

## 九、版权页项目声明区（之前与之后所有成果统一）

每本成品 EPUB 的版权页空白区域都要出现且只出现一次 `.project-colophon`，四行固定内容：

1. `License`
2. `译文授权见随书许可声明。`
3. `翻译：Deepseek V4.1 Flash-1214`
4. 图标 `powered_by-dsh.png`（随 skill 打包在 `scripts/assets/powered_by-dsh.png`，484×80 PNG；由用户提供的 `powered_by-dsh-4D6BFE.svg` 按 4 倍光栅化；不直接用 SVG，避免旧阅读器不识别）

使用 `scripts/add_colophon_badge.py` 后处理（幂等；详情见 `SKILL.md` 第 9 条）。脚本默认把 `div.project-colophon` 追加在版权容器或 `body` 末尾；若版权页与目录/正文共用 spine 文档或后面有带 `id` 的分页 div，必须用 `--inline-para-contains` 把 `span.project-colophon` 追加到版权页最后一个 `<p>` 内，避免新增块导致 `audit_links_anchors.py` 报 `ids block-position changed`。

CSS 追加在原样式表末尾（`project-colophon-badge:start/end` 标记之间，不写 `color` / `background`，不改原书颜色声明）：

```css
/* project-colophon-badge:start */
.project-colophon {
  display: block;
  margin: 1.4em 0 1em;
  padding: 0;
  font-family: "Noto Sans SC", "Heiti SC", "SimHei", sans-serif;
  font-size: 0.85em;
  font-weight: 400;
  font-style: normal;
  line-height: 1.5;
  text-align: left;
  text-indent: 0;
  page-break-inside: avoid;
  break-inside: avoid;
}
.project-colophon p,
.project-colophon .colophon-line {
  display: block;
  margin: 0.15em 0;
  padding: 0;
  font-family: inherit;
  font-size: inherit;
  font-weight: inherit;
  font-style: inherit;
  line-height: inherit;
  text-align: left;
  text-indent: 0;
}
.project-colophon p:first-child,
.project-colophon .colophon-line:first-child { margin-top: 0; }
.project-colophon .colophon-icon { display: block; margin: 0.35em 0 0; padding: 0; line-height: 1; text-indent: 0; }
.project-colophon img { display: block; width: 9.075em; height: 1.5em; max-width: 100%; margin: 0; padding: 0; border: 0; }
/* project-colophon-badge:end */
```

硬要求：

- XHTML 中不写行内 `style` / `font-family` / 固定像素字号；字体、字号、行距全部由上述 CSS 控制。
- 字体 cmap 必须覆盖声明固定字串（重点检查“私”“授”“译”等可能在原书正文中没出现过的字）。缺字时用 `--master-epub` 指向含完整 Noto 字体的参考 EPUB，脚本会把当前字体与母版用 `fontTools.merge.Merger([当前字体, 母版字体])` 合并，保留原书专有字形并补齐缺字；合并后逐字族复核全书可见字符缺字为 0。
- 声明区不能改变现有块的序号：优先追加在版权容器末尾；共享 spine 文档/后面有带 `id` 块的情况用内联 `span.project-colophon` 追加到最后一个版权 `<p>` 内。
- `qa_epub.py` 已在块数/文本比对前剥离 `.project-colophon`；加完声明区后仍需跑 `qa_epub.py` 与 `audit_links_anchors.py <加声明前备份> <成品>`，要求 `ids missing=0`、`ids block-position changed=0`、`broken internal=0`、内部链接顺序与页码锚点不变。
- 之后新书在 `build_epub.py` 之后、最终 QA 之前执行 `add_colophon_badge.py`；重建会覆盖成品后处理，必须重新运行。脚本自带的图标素材在 `scripts/assets/powered_by-dsh.png`。

---

## 十、AFR 实测补充（2026-12-22）

1. **图表中文化优先 `image_edit`**：带人物照片/曲线/多色底框/多行标签的示意图，优先用 `image_edit`（seedream_5.5）整图重译，再 Pillow 缩回原像素尺寸存 JPEG；Pillow + OCR 框覆盖只用于封面排字、极简单行标签、竖排/旋转标签或必须锁死数字坐标轴的曲线图。每次模型输出逐张目检，完成后再 OCR 扫本地化图片中的拉丁字母残片，术语缩写（F.A.T.S.、NSAIDs、TVA、FFX 等）进白名单放行。封面中文化后单独 OCR 验收英文清零。
2. **表图转 HTML 后必须清理包内旧资产**：不仅 XHTML 不再引用旧表图，还要从 OPF manifest 和 zip 中删除旧表图文件；删除前把 `qa_epub.py` 通过的版本另存为 `<成品>_pretables.epub`，最终审计以它为基线逐文档比对 `id` 集合与 `href` 列表，要求完全一致、0 断链、NCX 导航目标存在。
3. **cmap 复查时点后移**：HTML 表格、colophon、标题/元数据都可能引入译文 txt 中没有的新字（AFR 表格引入“蚌”字，四个初始 TTF 全缺），字体覆盖检查必须放在**所有最终文本改动之后**；按缺失字符从 Google Fonts 拉单字/块并用 `fontTools.merge.Merger` 合入四个完整 TTF，再验缺字 0。
4. **多层级 CSS 最低集合**：章编号、章标题、节标题、小节/测试项目、图注、表题、表注、表格本体、表格行头、参考文献必须各自有 selector。原书 `<p class="noindent1"><b>短标题</b></p>` 要在 postprocess 中判定后加 `.subhead` 提升为黑体加粗 + 左竖线，避免被正文缩进吞掉。AFR 实测层级：章编号 2.05em、章题 1.62em、节题 1.24em、测试项目 1.08em、图注 0.88em、表题 1.02em、表格 0.82em、参考文献 0.9em/1.65/悬挂 2em、版权页 0.86em。
5. **HTML 表格样式基线**：`.table-wrap` 外层 + `p.table-title` + `table.data-table`（`width:100%; border-collapse:collapse; table-layout:fixed; font-size:0.82em`）；`th/td` 加边框、`padding:0.38em 0.45em; vertical-align:top; text-indent:0; overflow-wrap:anywhere; word-break:break-word`；`.rowhead` 首列粗体浅底，`.section-row` 跨列分组行，`.phase1/.phase2` 区分阶段列。所有样式写进合并 CSS，不写行内样式。
6. **参考文献防拉散**：原书短行出现单词被两端对齐拉散时，统一左对齐 + `text-align-last:left` + 悬挂缩进，并让子 `span` 继承字号；只改 class/CSS，不动文字、id 与链接。

---

## 十一、TEU 实测补充（2026-12-22）

- TEU 是多类别训练书（章号/章题/节标题三级、框标题、图注、来源注、目录、索引、版权、参考文献、表格），原 CSS 自带 `small/x-small/large` 与颜色类；后处理只在合并 CSS 末尾追加同名 selector 覆盖字体与相对字号，**不写 color/background-color**，保留 `span.color/colork/grey/white` 与 `div.box/box1/box2` 原色。
- 追加规则必须覆盖原 `font-size:small/x-small`：正文 `1em` 与 `line-height:1.75`；标题全 `em`；`p.ref-entry`（含原 `hanging/hanging1`）0.9em、1.55、左对齐、悬挂 1.2em；索引 `p.index*` 0.86em，链接 `color:inherit + 1px dotted #8a6d3b`。
- 四个 Noto TTF 从前作复制后仍缺 620 字；`build_fonts` 分族拉取并合并后 cmap 2662、可见字缺 0。注意：字体扩字后必须重跑 postprocess 重新写入成品 zip，再执行 `add_colophon_badge.py`。cmap 复核排除 `\u200b`。
- 最终审计：`audit_links_anchors.py _tables.epub 成品` 必须 PASS（TEU：945 内部链接顺序一致、351 page 锚点、682 页码链接、0 断链、ID missing 0）；`_pretables.epub` 仅用于 `qa_epub.py`。

---

许可证：本文档采用 [CC BY-SA 4.0](../../../LICENSES/CC-BY-SA-4.0.txt)；代码使用 GPL-3.0-or-later，详见仓库根目录 LICENSE.md。
