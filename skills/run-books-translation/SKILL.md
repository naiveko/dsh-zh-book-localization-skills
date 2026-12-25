---
name: run-books-translation
description: 用于翻译、续译、修订和校订跑步、马拉松、力量与体能训练类英文 EPUB 书籍（如 80/20 Running、Daniels' Running Formula、Hansons 系列、Running to the Top、The MAF Method、Starting Strength、Practical Programming for Strength Training 等），包括拆分原书段落、锁定统一译名表、按现代汉语标准逐段翻译、沿原书版式重建中文 EPUB、校验段落与术语一致性、清理推广外链。用户提到“翻译跑步书”“力量训练 EPUB 翻译”“继续译某章”“锁定译名”“构建中文 EPUB”或给出此类英文 EPUB 时使用。
---

# 跑步与力量训练类书籍翻译

## 定位

这是跑步、马拉松、力量训练、杠铃训练、耐力训练类英文 EPUB 的通用翻译与交付流程，不是某一本书的专用技能。目标：以现代简体中文完整重译，锁定统一译名，输出保留原书结构、图表与样式的可验收中文 EPUB。通用翻译办法与遣词造语硬标准沿用成熟 EPUB 翻译流程；罗马史类书籍的双版本专名体系、头衔考据等专用规则不在此列。

## 不可违反的规则

### 1. 译名一次锁定

- 每个项目先读 `glossary.tsv`，不要凭记忆或上下文临时改译名。
- 字段固定：`original / zh / category / note / forbidden`。
  - `original`：原文词条；`zh`：锁定的中文译名；`category`：动作/指标/生理/解剖/训练法/装备/营养/伤病/人名/书名/机构；`note`：依据与使用限制；`forbidden`：禁用或误译写法（用 `;` 分隔，供 lint 拦截）。
- 已锁定条目不得在后续章节改动；新术语只能新增行。确需改译，在《翻译要求与问题记录.md》写明理由，全书统一替换后重建。
- 有国内官方中文版且可查证的，优先采用官方译名（如《力量训练基础》的“力量翻”、《丹尼尔斯经典跑步训练法》的“乳酸门槛跑”）；无官方译名的，查证专业资料或通行译法后锁定，不凭语感直译。
- 缩写首次出现写“中文全称（原文缩写）”，后文统一用缩写；允许留在译文里的拉丁字母（单位、缩写、区间字母 E/M/T/I/R 等）登记到 `allow_latin.txt`。
- 每次术语更新后同步重建中文 EPUB，不手改成品。

### 2. 交付物

- 默认交付单语全译本：`epub_work/build/<中文书名>.epub`。
- 保留原书全部正文、前言、附录、注释、表格、图注、图片、目录与样式；不删节、不缩写、不改写。
- 原书如有多种版式或双语对照需求，另按项目要求增加版本，并在问题记录中写明差异规则。
- **默认只交付 EPUB**；本地化图片留在 `epub_work/images/zh/` 供回填与复查，除非用户明确要求，不另存图片文件夹、不打包图片 zip。

### 3. 只许现代汉语

- 只写现代简体中文；禁止文言文、半文半白、仿古腔、史论腔。
- 禁止电报体、名词串、压缩句、缺主语、缺谓语、缺连接词。
- 禁止英文式“他／她”；禁止同一段用“这位教练／那位博士／这位专家”轮换指同一人；同一段里称呼稳定。
- 允许调整英文语序，不逐句直译；句子完整、自然，符合 21 世纪简体中文读者习惯。
- 禁止四字格堆砌；禁止“其、之、乃、遂、亦、矣、焉、哉、曰”等文言虚词残留（`乃至`、`几乎`、`既遂` 等现代词除外）。
- 详细硬标准、体育类遣词用字细则与错误例句见 `references/style-guide.md`，动笔前必读。

### 4. 术语、动作名与数字必须准确完整

- 动作名、肌群、指标、训练法按 glossary 锁定译名写全称，不能只译一半：`hamstrings` 是“腘绳肌”不是“腿后侧”，`glute` 是“臀肌”不是“臀部”，`tempo run` 是“节奏跑”不是“速度跑”。
- 首次出现且读者可能不熟的动作名、训练法，写“中文名（English）”；后文统一中文。
- 原文数字、配速、心率、组次、百分比照录，不四舍五入、不改写；单位换算规则见 `references/style-guide.md`：默认英制照录、需要时括注公制；用户明确要求“英制全部换算公制”时，把正文英制单位换算为公制数值（换算后保留合理精度，可在问题记录里列换算依据），不改数字本身。
- 训练计划的周次、日次、组数、次数、强度区间必须与原文逐格一致，不得“顺手优化”。

### 5. 段落与结构

- 原文按 EPUB spine 文档提取到 `epub_work/source_txt/*.txt`，标记协议如下（每块一行）：
  - `[[TITLE]]` 章标题（h1）；`[[HEADING]]` 小节标题（h2–h6）
  - `[[P1]]…[[Pn]]` 正文段落（p，以及无块级子元素的 div、blockquote、dt、dd）
  - `[[LI1]]…` 列表项；`[[CELL1]]…` 表格单元格（td/th 直接含文本时）；`[[CAP1]]…` 图注表注
  - `[[TABLE]]`、`[[ROW]]`、`[[/TABLE]]` 为表格结构提示行，不含译文；单元格内嵌 p 时，行内出现的是 `[[P]]` 编号块
- 译文写到 `epub_work/translated/<同名>.txt`：标记类型、序号、顺序与原文一一对应；不得删段、并段、漏译、增段。
- 表格逐格翻译，不合并单元格、不调整行列；纯数字、符号单元格原样照抄。
- 注释、脚注、图注、表注、引文同样处理；`manifest.json` 记录每篇文档的标记序列，是重建与 QA 的唯一依据。

### 6. 清理推广与外链

- 删除原文中的下载站、推广页、来源站名和外部链接文本；不得出现 `z-library`、`z-lib`、`1lib` 等站点名。
- 保留 EPUB 内部目录、导航、样式、字体和本地资源引用。

### 7. 内容边界

- 翻译不是改编：不改动训练建议、动作要领、安全警示、免责声明的原意与强度。
- 原文没有的医学、营养、训练建议一律不添加；原文免责声明照译。
- 疑似原文排印错误：能确认是笔误的按上下文译出并在问题记录登记；不能确认的照译，不擅自改数字。

### 8. 字体、排版与颜色（多类别书）

- 用户要求保留原书文字颜色时，**不得覆盖**原书的 `color`、`background-color`；只追加字体规则，修改前后逐本核对颜色声明数量与取值。
- 中文正文用开源宋体 `Noto Serif SC`，标题、章题/节题、图注、表注、图表编号、目录、表格、索引、术语表、注释等用开源黑体 `Noto Sans SC`；**每族每字重嵌入 1 个完整 TTF，共 4 个，禁止按 `unicode-range` 拆子集**（子集拆分会导致个别字笔画粗细不一致）。**复用前作字体时必须按当前成品全部可见字符重算 cmap 覆盖，缺字必须为 0**：前作合并 TTF 可能只覆盖前作字符集（半马复用第二本字体时缺 145 字，会回退系统字体造成局部笔画粗细不一）；有缺字就按当前全书字符重抓并合并，不能只在 CSS 里去掉 `unicode-range` 就当作完整字体。FRR 实测连 `master_fonts/` 2953 字母版仍缺 41 字、直接复制四 TTF 缺 318 字（含版权声明固定字“译”），**不要依赖 `add_colophon_badge.py --master-epub` 自动兜底**：对成品全部可见字符（含 OPF/NCX、封面/书名页标题、参考文献 ASCII、版权固定字串）重算 `getBestCmap()`，按缺失字符向 Google Fonts `text=` 分块拉取后用 `fontTools.merge.Merger([当前 TTF, 缺失块])` 逐个合并，再验缺字 0。
- `body` **不设固定字号**，正文继承阅读器字号；正文用相对单位，段首缩进必须写 `2em`，不要写 `text-indent: 24px`、固定 `px`/`pt` 字号；标题字号用 `em`。
- 正文段落用普通 `<p>`，不写行内 `style` 与行内 `font-family`；字体、行距、段距、缩进统一由 CSS 控制。章标题统一选择器（如 `.chapter-title h1`），节标题统一 `h2`/`.section h2`，不逐章另设字号。
- **纯文学书的一套 `h1/h2/p` 模板不够用**：训练书还有不同等级标题、图注、表注、图例编号、目录、表格、索引、术语表、注释；必须按原书实际 class 分组做层级区分，保留原 CSS 颜色与版式，在 CSS 末尾追加字体映射，不要整份替换原样式。**参考文献表**若原书 class/span 混排导致字号不一、justify 把短行单词拉散：将所有非空条目统一为 `p.ref-entry`，CSS 设 `font-size:0.9em; line-height:1.55; text-align:left; text-align-last:left; text-indent:-1.2em; margin:0.32em 0 0.32em 1.2em` 并让 `.ref-entry span{font-size:inherit}`；只改 class/CSS，不动文字、id 与链接，并写进项目 postprocess 以便重建复现（详见 `references/font-and-typography.md`）。
- **纯文字表格/低清表图优先改原生 HTML `<table>`（FRR 更新）**：含精确数字的训练计划、配速表、成绩表、附录数据表，若原图 PPI 低、字小模糊、列密或阅读器无法重排/搜索，**不要死磕 Pillow 修图**，直接用 OCR/原表结构整理成数据脚本，生成原生 HTML `<table>` 并放弃原表格图片。图块替换为 `.table-block`（外层保留原 `calibre_pb_*` ID 与表号锚点 `tX.Y`/`fX.Y`），表题 `.table-caption` + `.table-num`/`.table-title`，表内 `table.data-table` / `table.schedule-table` / `.appendix-table`，表注 `.table-note`；表格字体、字号（`em`）、边框、`tabular-nums`、`page-break-inside:avoid` 统一写进合并后的 `book.css`，不写行内样式。**数据里原始 `<`/`&` 必须实体化为 `&lt;`/`&amp;`**（如 `<76`、`<70%`），注入后先逐篇 `ET.fromstring` 验证 XML。生成后专项检查：HTML 表格数量、旧表格图片引用/文件为 0、原 ID 全保留、内部链接 0 断链、全部正文 XHTML 只引用 `book.css`。
- **HTML 表格注入后 QA 口径要分开**：`qa_epub.py` 会把新增的 `td/th` 计为大量 leaf block，最终成品不再适用于旧的块数/译文块对齐校验。验收必须先在注入表格前的 `_pretables.epub` 上跑 `qa_epub.py` 达到 errors 0 / warnings 0，再对最终成品另跑结构/XML、ID/锚点与内部链接、字体 cmap、CSS 引用、HTML 表格数量、旧表图零引用、`.project-colophon` 唯一性审计；不能声称注表后的最终成品本身通过了旧 `qa_epub.py` 块数校验。
- **AFR 实测补充（2026-12-22）**：密集表图转为原生 HTML 后，除了正文不再引用旧表图，还必须从 `content.opf` 的 `<manifest>` 与 zip 包内一并删除旧表图文件（本轮 16 张表图全部删除）；同时在转换前保存 `epub_work/build/<成品>_pretables.epub`，最终审计直接对比 `_pretables.epub` 与成品的每个文档 `id` 集合和 `href` 列表，要求完全一致、内部链接 0 断链、NCX/manifest 目标全部存在。表图 HTML 化会引入译文正文没有的新字（本轮表格“蚌式”引入“蚌”字，四款字体最初全缺），因此**字体 cmap 复核必须放在所有 HTML 表格、colophon、元数据和 CSS 改动完成之后**，不能只在 build 后查一次。
- **多层级 CSS 的最后一公里（AFR 实测）**：原书常用 `<p class="noindent1"><b>小标题</b></p>` 而非 `<h2>` 表示小节，统一正文样式前要把“仅含单个 `<b>` 且全文等于该 `<b>` 文本、长度较短”的段落提升为 `class="noindent1 subhead"`，CSS 给 `.subhead` 黑体加粗 + 左竖线；否则小节标题会被 `2em` 正文缩进吃掉。AFR 层级为：`h2.h2a` 章编号（2.05em）、`h2.h2` 章标题（1.62em）、`p.titlea/p.subhead` 节标题（1.24em）、`p.noindent2a` 测试项目（1.08em）、`p.caption/p.captiona` 图注（0.88em 黑体）、`p.table-title` 表题（1.02em 黑体）、`table.data-table` 表体（0.82em 黑体，`.rowhead`/`.section-row`/`.phase1`/`.phase2` 区分列与内容类型）、`p.hanging1.ref-entry` 参考文献（0.9em 宋体、1.65 行高、左对齐、悬挂缩进 2em）；版权页 `p.cpy1/cpy2` 0.86em。表题、图注、表格、参考文献必须各自有独立 selector，不能用一条 `p` 规则吞掉。
- **重建 OPF 的属性前缀以成品实际 XML 为准**：`build_epub.py` 用 ElementTree 重写 OPF 后，原 `opf:file-as`/`opf:role` 可能被序列化为无前缀的 `file-as`/`role`；后处理若再写 `opf:` 前缀而根节点未声明 `xmlns:opf` 会报 `unbound prefix`。不要假设前缀，读取并沿用成品实际属性写法，改完 `ET.fromstring` 验证。
- **删除推广页的引用断言**：若先拼全部 XHTML 再做“推广图仍被引用”检查，会因待删的 `part0027.html` 自身引用 `images/00184.jpeg` 而假失败；验证剩余资源引用时应排除待删文档自身，再从 OPF manifest/spine 与 zip 同步移除。
- 所有正文 XHTML 必须通过 `<link rel="stylesheet" href="..."/>` 引用 CSS，并检查 CSS 实际打包在 EPUB 内、`@font-face` URL 可解析、OPF manifest 已登记 4 个 TTF。纯图片封面/书名页若原书无 CSS 链接可保留并在记录说明。
- **合并原 CSS 与新增排版 CSS 时**：`@charset "utf-8";` 只能出现在合并后文件最开头一次，不能随追加段落在中途重复；追加段注释里不要出现 `unicode-range` 字样（自动检查按文本命中会误报）。清理旧 CSS 的 OPF manifest 项，确认所有正文 XHTML（含 `titlepage.xhtml`）都只引用合并后的有效样式表；另需把 `titlepage.xhtml` 的 `<title>Cover</title>` 单独改为“封面”（`toc_map.tsv` 的 `Cover Page→封面` 键匹配不到该原文件标题）。
- **任何字体/排版/CSS 修改后都要复核页码锚点与内部超链接**：原书页码锚点（`page_*` / `pg_*`）分布正确时保留锚点与 `href` 不改，逐文档比较源/成品 ID、内部链接数、顺序与断链；重建或后处理丢失的空锚点/目录/索引链接按块对齐恢复。**索引原本无链接或旧锚点已错位时，按后文“卷尾索引重构”指向当前 EPUB 正文并重建锚点，不能机械保留坏链。** 详见 `references/font-and-typography.md`。

### 9. 版权页项目声明区（之前与之后所有成果每本必加一次）

- 每本成品 EPUB 都要在**版权页剩余空白区域**加入唯一一个 `.project-colophon` 区块，固定四行：`License` / `译文授权见随书许可声明。` / `翻译：Deepseek V4.1 Flash-1214` / `powered_by-dsh.png` 图标；不得重复，不得改文案。无独立版权页时选标题页/前置页版权文字末尾并在问题记录说明。
- 用 `scripts/add_colophon_badge.py` 后处理添加：`python <skill>\scripts\add_colophon_badge.py --epub <成品.epub> [--doc <版权文档>] [--container-id/--container-class ...] [--inline-para-contains ...] [--master-epub <参考EPUB>] [--backup-dir <目录>]`；脚本幂等，第二次运行会显示 `ALREADY PRESENT` 并跳过。图标直接使用随 skill 打包的 `scripts/assets/powered_by-dsh.png`（由用户提供的 `powered_by-dsh-4D6BFE.svg` 按 4 倍光栅化，484×80，避免老阅读器不识别 SVG）。
- 排版由 CSS 的 `.project-colophon` 控制，禁止行内字体/字号：`Noto Sans SC` 400、`font-size:0.85em`、`line-height:1.5`、左对齐、`text-indent:0`、上下边距用小 `em`；不写 `color`/`background`，不改原书颜色声明。图标 `width:9.075em;height:1.5em`（保持 121:20 比例）。
- **不得改变现有块序号**：版权页独立时把 `div.project-colophon`（内部 4 个 `<p>`）追加到版权容器/ body 末尾；如果版权页与目录/正文共用一个 spine 文档，或后面紧跟带 `id` 的分页 `div`（如《力量训练计划》《跑步的科学》），改用 `--inline-para-contains` 把 `span.project-colophon` 追加在版权页最后一个 `<p>` 内，避免新增块导致后续 `id` 的 block ordinal 位移。
- **字体必须先补齐**：声明区固定用字纳入每本 TTF 的 cmap 检查（尤其“译／权／随／许”等书内未出现过的字）；缺字时先按全书字符用 Google Fonts `text=` 拉缺失块并与当前 4 个 TTF 用 `fontTools.merge.Merger([当前字体, 缺失块])` 合并（FRR 实测 `--master-epub` 的 2953 字体仍缺 41 字，不能只靠母版兜底）；`--master-epub` 仅作补充，合并后复核 cmap 覆盖全书可见字符；新书构字体时也把 `License译文授权见随书许可声明。翻译：Deepseek V4.1 Flash-1214` 纳入字符集。
- `scripts/qa_epub.py` 已自动剥离 `.project-colophon` 再做块数/文本比对，因此声明区不会误报；仍须重跑 QA 与 `audit_links_anchors.py`（对比加声明前/后备份：`ids missing=0`、`ids block-position changed=0`、`broken=0`、内部链接顺序与页码锚点不变）。

### 10. 双格式 MOBI/KF8 无损转 EPUB（AFR 经验）

- 只有 `.mobi` 且本机无 `ebook-convert`/`kindleunpack` 时，用 Python 标准库直接解析 PalmDB：找 `BOUNDARY` 记录，其后一条即 KF8 的 PalmDOC/MOBI 头；本文件 MOBI6+KF8 双版本，KINDLE 用的封面/图片资源在共享区（record 116 起），KF8 文本从 record 310 开始（record 309 只含 16 字节头 + MOBI 头 + EXTH + 书名）。
- **KF8 文本记录不能一律只去掉末 1 字节**：每条 4096 字节记录的结尾 1 字节低 4 位（`& 0x0F`）是跨记录 UTF-8 重叠字节数；重建时把上一条记录末尾的 overlap 字节跳过再拼接下一条开头，否则在多字节字符边界 `UnicodeDecodeError`（本例 record 327/342/343/349）。校验拼接后 `len == 4096 × 记录数`（AFR：127×4096=520192）。
- KF8 正文是“空骨架 + 片段”：21 个 `<html><head>...</head><body aid="..."></body></html>` 之后紧跟该文档片段直到下一个 `<!DOCTYPE html>`；把片段塞进对应 `body`，删除 `aid` 等 Kindle 专有属性，改写 `href`/`src`，分别输出 21 个 XHTML。最后一个附录后的 `body { margin:0.5em; }` 起到独立 record 437（末尾去 `\x00`）才是完整 CSS（8551 字符，原样保留再加 `img{height:auto}`）。
- 资源映射：`kindle:embed:XXXX?mime=image/jpg` 的 XXXX 是**四位 base-32（0-9A-V）**，不是十六进制！`record = 115 + int(XXXX, 32)`（0001→record 116 封面，000G 是合法 ID）。AFR 实得 294 个图片引用、188 张唯一 JPEG（逐字节保留），封面为 record 116；TOC 的 16 个 `kindle:pos:fid:...:off:0000000000` 按顺序指向 skeleton 5..20（Preface→doc06 … Appendix D→doc21），`href` 必须写同目录相对文件名（`doc06.xhtml`，不是 `text/doc06.xhtml`）。
- 生成 EPUB2：`mimetype` 首项 STORED、`META-INF/container.xml`、OPF manifest/spine/guide、NCX 16 个 navPoint、`<meta name="cover" content="cover-image"/>`；XHTML 序列化前 `ET.register_namespace("", XHTML_NS)`，否则出现 `<html:html>` 前缀导致 CSS/链接解析异常。验收：zip 完整、24 个 XML 0 失败、16 内链 / 294 img 引用 0 断链、0 个 `kindle:` 残留、21/21 文档纯文本与 KF8 片段归一化后完全一致、Edge headless 打开封面/目录/章节/附录截图正常。

## 项目目录约定

```text
<项目目录>/
├── <原书>.epub
├── glossary.tsv
├── allow_latin.txt
├── toc_map.tsv               # 可选：原文目录标签→译文（本地化 nav/NCX）
├── 翻译要求与问题记录.md
└── epub_work/
    ├── manifest.json
    ├── source_txt/             # 提取出的原文块
    ├── translated/             # 译文块（与 source_txt 同名）
    └── build/<中文书名>.epub    # 成品
```

脚本位于本 skill 目录下的 `scripts/`。下文 `<skill>` 指当前 workspace 的 `.user_skills\run-books-translation`，`<python>` 用系统 `python`。

首次使用先安装脚本依赖（仅 `add_colophon_badge.py` / `epub_polish_lib.py` 需要 `lxml` 与 `fonttools`，其余脚本只用 Python 标准库）：

```powershell
python -m pip install -r <skill>\requirements.txt
```

## 工作流

1. **核对现状**
   - 查看项目目录、`epub_work/`、`glossary.tsv` 行数、《翻译要求与问题记录.md》与已有译文；不要覆盖未确认的文件。
   - 续译时先比对 `source_txt` 与 `translated`，确认缺哪些文件、哪些是旧稿。
2. **提取原文**（首次或换底本时）
   ```powershell
   python <skill>\scripts\extract_epub.py --epub <原书.epub> --out epub_work\source_txt --manifest epub_work\manifest.json
   ```
   - 生成 `source_txt/NN_名称.txt` 与 `manifest.json`；核对文档数与总块数。
3. **建/补译名表**
   - 通读目录与术语密集章节，对照 `references/run-strength-terminology.md` 基线逐条查证，写入 `glossary.tsv`（填好 `forbidden`）；把允许保留的拉丁字母与单位写入 `allow_latin.txt`（每行一个或空格分隔）。
4. **逐文件翻译**
   - 顺序：前置页 → 正文各章 → 附录/注释。每个文件先通读整节英文，再逐块写自然中文。
   - 保持标记与序号，写入 `epub_work/translated/`。
5. **自检与 lint**
   ```powershell
   python <skill>\scripts\lint_translation.py --translated epub_work\translated --glossary glossary.tsv --allow-file allow_latin.txt --manifest epub_work\manifest.json [--verbatim 21_sec21.txt]
   ```
   - error 必须为 0；warning 逐条人工复核（目录两字条目、“）。”短句等为已知误报，在问题记录写明即可）。
   - lint 会拦截中文与拉丁字母/数字/百分号间的空格、`a) 后接中文的空格`、未登记拉丁词、禁用译法、混合人称等；可先跑 `python <skill>\scripts\fix_typography.py --translated epub_work\translated --apply` 自动清除空格类问题（默认 dry-run，改前自动备份；术语连写如 `MAF 180`→`MAF180` 用 `--join "MAF 180=MAF180"` 并登记 `allow_latin.txt`）。
   - 参考文献（文献表）按学术惯例保留原文时，把该文件名传给 `--verbatim`（可多个）：`--verbatim 21_sec21.txt`；这些文件跳过拉丁残留/链接/文风/空格检查，仍校验标记序列与编号。只译参考文献的小标题与说明句。
   - `allow_latin.txt` 支持 `#` 注释，但注释内容不进入白名单（旧版脚本曾误把注释里的字当白名单，已修复）；单字母维生素 B/C/D/E、连写术语（MAF180）等容易漏登记，要逐个显式列出。
6. **重建 EPUB**
   ```powershell
   python <skill>\scripts\build_epub.py --source <原书.epub> --manifest epub_work\manifest.json --translated epub_work\translated --out epub_work\build\<中文书名>.epub --lang zh-CN --title "<中文书名>" [--toc-map toc_map.tsv]
   ```
   - 任何缺文件、标记不匹配会直接失败并列出问题，修好再建。
   - `--toc-map toc_map.tsv`（两列：原文目录标签 `<TAB>` 译文标签）用于本地化不在 spine 里的 `nav.xhtml` 与 `toc.ncx`；书里有独立导航文档时必传，否则阅读器目录仍是英文。构建会保留块内包住整段文字的单个 `<a>/<b>/<i>` 内联标签（结语链接、章节标题的 overpass-bold 字体等）；重建后检查 OPF 首选行不是 `ns0:package`。`build_epub.py` 现已同步本地化每个 XHTML 的 `<head><title>`：有 `TITLE` 块取全部章号＋章名，中段分段取首个 `HEADING`，纯图片文档按 `toc_map.tsv` 查表（`Cover`→封面）；验收时除 NCX 外也要抽查 `<title>`，不要留英文。
   - **重建以原书为模板**：其它资源（图片、CSS、字体）均从原书复制，之前回填过的本地化图片与 CSS 覆盖会在重新 build 后失效，必须按第 7 步重跑 `fix_image_layout.py`（若项目使用）和 `replace_images.py`；改了 `--title` 或文件名后要删除旧版成品，只留最新文件。
   - **版权页声明区必须在 build 之后、最终 QA 之前加入**：`python <skill>\scripts\add_colophon_badge.py --epub <成品> --doc <版权文档> [--master-epub <参考EPUB>] [--backup-dir <项目>/epub_work/backup_pre_colophon]`；重建会覆盖成品，每次重跑后都要确认 `.project-colophon` 仍存在且只有一份（见第 9 条规则）。
7. **结构 QA**
   ```powershell
   python <skill>\scripts\qa_epub.py --epub epub_work\build\<中文书名>.epub --manifest epub_work\manifest.json --translated epub_work\translated
   ```
   - 验收：exit 0；mimetype 正确；全部 XML 可解析；标记序列与 manifest 一致；成品文本块与译文一致；无新增缺失本地引用；进度统计与实际相符。
   - **图内文字本地化（用户要求时）**：解出 `OEBPS/images/*`，逐张查看分类；纯数字徽标与 logo 保持原样。有英文文字的图表/封面用 `image_edit` 按原版式重译为中文（prompt 用中文引号“”写译文；生成尺寸常与要求不符，须用 Pillow 缩回原图像素尺寸，`cover.jpg` 必须存 JPEG；逐张人工目检错字、截断、术语）；**含精确数字的表格不要用图像模型写数字**：先判断是否该直接做原生 HTML `<table>`——低清/模糊、列密字小、纯数字训练计划/配速表/成绩表/附录数据表一律优先 OCR 整理数据并生成 HTML 表格（放弃原表图，写法与验收见上文第 8 节；FRR 80 张表图全部这样替换）；只有确需保留原版式、图像本身清晰、单元格简单且不适合重排的少量表图才用 Pillow 按原图重绘（系统字体 `C:\Windows\Fonts\msyh.ttc`／`msyhbd.ttc`），换算公式与数值写进脚本和问题记录；英制按项目单位规则换算；图内译名与 glossary 一致。**带数字坐标轴的曲线图也不要让图像模型重画刻度**（实测把 `.80/.90` 改成重复的 `.70`）；优先用 Pillow 保留原曲线与刻度、仅覆盖中文标签；横向插值覆盖框边缘碰到曲线会被拉成黑条纹时改平涂底色并手动收缩/调整坐标框避让曲线；OCR 表头框 `pad` 不得压住首行数字或表格横线；`image_edit` 单独成品要在批量 Pillow 脚本中排除，防止重跑覆盖。
   - **图表中文化路线的 AFR 实测结论（2026-12-22）**：示意图、曲线图、带照片背景的标注图优先逐张调用 `image_edit`（`seedream_5.5`），prompt 固定写“只翻译并替换图中英文为简体中文，严格保持原曲线/坐标数字/颜色/人物照片/图标/构图不变，不重绘、不增删元素”，并逐条列出各标签的精确中文译文；输出统一用 Pillow 缩回原图像素尺寸、存 JPEG，再对本地化图片做 OCR 残留拉丁检查（允许 F.A.T.S.、NSAIDs、TVA、FFX 等已登记术语/品牌缩写）。Pillow + OCR 坐标覆盖只适合封面固定文字、极简单行标签、竖排/旋转标签或必须保留原曲线刻度的图；多行段落、彩色底框、竖排文字、轴线旁标签用 Pillow 容易留下英文残片、底框盖住原图或文字溢出，AFR 实测 36 张 Pillow 图中有 20 张需改用 `image_edit` 重做。封面中文化后还要对成品封面单独 OCR，确认英文书名、副标题、作者与认证头衔均已消失；数值表图仍然禁止交给图像模型写数字。
   - **原生 HTML 表格的样式模板（AFR 16 表经验）**：外层 `.table-wrap`，表题 `p.table-title`（Noto Sans SC 700、1.02em、居中、`text-indent:0`），表体 `table.data-table`（Noto Sans SC 400、0.82em、`width:100%`、`border-collapse:collapse`、`table-layout:fixed`）；单元格 `th/td` 加边框与 `padding:0.38em 0.45em; vertical-align:top; text-indent:0; overflow-wrap:anywhere; word-break:break-word`，表头浅绿底 700 居中，首列 `.rowhead` 粗体浅底，跨列分组行 `.section-row`，分阶段颜色列 `.phase1` 蓝、`.phase2` 深红。表题与表注之间不得插入空块级元素，表注仍用黑体 0.82–0.88em 左对齐。
   - **连续表图版式（第二本书踩坑）**：同一张跨页表格由多张图拼成时，所有分图必须统一画布宽度和竖线横坐标（不是只改各自原图宽度），否则阅读器按 100% 显示时仍会一张大一张小、列线错位；跨列阶段行（如基础期／巅峰期／减量期）重绘时去掉内部竖线，只保留外框和上下横线。原书 CSS 常对 `div.w100`／`img.w100` 设 `max-height:100%`，分页阅读器会因页面剩余高度不足把表图等比缩小；build 后先跑 `python <skill>\scripts\fix_image_layout.py --epub <成品> --class-name <图片类名> --container-class <容器类名>`（默认 `w100`；如第三本书为 `--class-name imgclr --container-class art`）追加容器内 `max-height:none; width:100%; height:auto; display:block` 覆盖规则，再回填图片。**规则必须限定在整页图容器内**：不要对全书 `img.<类名>` 一律设 `width:100%!important`，否则版权页 `<p>` 内 26×25 小 logo 会被拉成整页宽，顶乱版权信息。容器若不是 `div`（如《丹尼尔斯经典跑步训练法》的表图在 `<figure class="img-tab-*">` 内，CSS 只有 `img.img1{width:100%;max-height:100%}`），用新增的 `--container-selector figure --class-name img1`（任意 CSS 容器选择器，优先于 `--container-class`），生成 `figure img.img1{...}`，避免误伤正文行内图。
   - **HTML 表格注入流水线（FRR 经验）**：把表格数据拆成 `table_data_chapter.py`、`table_data_appendix.py`、`schedule_data_*.py` 等纯数据脚本，生成器统一输出表题/表注/`thead`/`tbody` 片段并写 `anchor_map.json`；后处理脚本按原图块位置只替换一次，保留 `calibre_pb_*` 外层 ID、表号锚点（`tX.Y`/`fX.Y`）和文档顺序，不整篇重写。表格数据中的 `<`、`&` 在生成阶段实体化，注入后立刻 `ET.fromstring` 全量校验；注入后跑最终专项审计（80 张 HTML 表、旧表图 0、原 ID 522/522、内链 94 条 0 断链、仅引用 `book.css`、4 字体缺字 0、`.project-colophon` 唯一）。保留注表前 `_pretables.epub` 作为 `qa_epub.py` 通过基线；最终成品不套用旧 leaf-block 块数校验。
   - **版权/计划表的 `.tbl1` 阅读版式**：原书常用同一 `table.tbl1` 做版权页和训练计划表，且只给 `td.left1{width:30%}`、表宽 auto，导致标签列空出 30% 版面、周计划表列宽漂移。build 后用项目脚本统一 `width:100%;table-layout:fixed`，标签列窄固定宽（计划表约 `5.2em`）、计划表加细分隔线并 `page-break-inside:avoid`、`h3{page-break-after:avoid}`；同一星期多行备选（空 `<td class="left1"/>`）合并 `rowspan`；版权页单独 `.credit` 类（约 `6.4em`、无分隔线、“封面照片”跨行 `rowspan=2`）。
   - **图片目录与附录整页数据表（第三本书踩坑，2026-12-22 已改为原生 HTML）**：图片不一定在 `OEBPS/images/`，也可能在 `OPS/images/`（第三本《Running to the Top》）；`replace_images.py` 现按任意 `*/images/`、`*/image/` 目录匹配，不再写死 OEBPS。附录数据表若原本是整页扫描图（body size / oxygen intake / classification tables），优先直接整理为原生 HTML 表格，不要停在 Pillow 覆写表头：第三本 `img010–img032` 共23张图实际含35张表（`img021–img032` 每图上下两表），全部改为 `.table-block` + `.table-caption` + `.table-note` + `table.appendix-table`，旧图和 manifest 项清零。表格分三层字号：体型 0.8em、成绩分级表 0.68em、17列摄氧量表 `.wide` 0.58em；原表三角截断/空白保留并注明“空白单元格为原表未列出的数据。”；`img025` 为“小时:分钟:秒”、`img032` 下表为“小时:分钟”，其余分级表默认“分钟:秒”，分别写进 `.table-note`。原表列内明显印刷/OCR错值用同列等差梯度复核校正后集中写入清洗脚本，保留合法四舍五入差异。
   - **多张数字表图批量本地化（《丹尼尔斯经典跑步训练法》踩坑）**：原书第5—7章与附录共20张纯数字表图，可用 RapidOCR 坐标 + Pillow 只覆写英文标题、表头、跨页“（续）”、表注与 `sec`/`ml` 单位，数字矩阵不动（脚本样例 `epub_work/localize_tables.py`）。注意：① OCR 框常漏掉顶部 1—2px 字形，覆写框要外扩，但扩到表格线会切断横线/竖线，覆写后用原图网格线掩模回贴（形态学长核至少 100×1 与 1×80，太短会把字母竖笔误当网格线）；② 数据行有灰白交替底色时先采样邻近底色，不要一律填白；③ OCR 常漏 `°F`/`°C` 等小符号，逐张目检并补人工坐标盒；④ 表注版权行可能被拆成两个 OCR 框，按同一基线合并覆写；⑤ 版权页末尾的二维码调查图（如 `NewTitleNPS.jpg`）不是文本块而是图片，容易漏译，渲染版权页截图检查。
- **问卷／自打印表单类图片要中文化（《丹尼尔斯经典跑步训练法》补充）**：用户明确区分“调查问卷／自打印表格”（Table2-1 压力表、Table16-9 最后12周马拉松训练计划、Figure3-8 跑者档案问卷、Figure4-5 各类训练得分表、Figure9-2 恢复VDOT估算表）与“力量训练那种手写＋曲线图”。前者即使大量空白栏、问卷题或非纯数字文本也要用 Pillow 重绘中文：优先检测原图横竖线坐标、行高与底色重建，保留空栏填写线、数字、Q1/Q2 与 E/M/T/I/R/FR 代号；文字按列宽自动换行，输出 1.5 倍分辨率保持清晰，完成后逐项目检字段和数字（脚本样例 `epub_work/localize_forms.py`）。照片、手写＋曲线图、纯示意图不重制。
   - **表格批量翻译脚本复查**：生成训练计划后必须检查 `××`（前缀规则与通用 `by N times` 规则叠加）、`100 ×4/6次`（原书省略 metres 时丢“米”）、中文间半角逗号（`, ` 未转 `，`）等格式残留；脚本规则修好后重跑并重新 lint，不要只手改生成文件。另见下条。
- **训练计划表自动翻译与数字校验（《力量训练计划》踩坑）**：`x→×` 只能匹配数字两侧，避免把 `max` 变成 `ma×`；多词动作名先长后短（`DB Front Squat` 先于 `Front Squat`，`CG Bench` 要显式映射）；`PR sets of 5` 是“5次个人纪录组”不是“推举组”；`Mon - Heavy` 等带空格星期组合先映射；改括号顺序时不能丢百分比。拼装后逐块比对原文/译文阿拉伯数字多重集合，查缺失的百分比、重量、组次和 `（...）` 内英文，再查半角括号与括号配对。
- **跑步表格规则顺序（《丹尼尔斯经典跑步训练法》踩坑）**：`cell_tr.py`/合并脚本必须“精确整句 → 长短语 → 短词/正则”，如 `at I pace` 先于 `I pace`、`L = lesser of ... & 2.5 hr` 先于 `2.5 hr`；`forbidden` 子串不要用过短词（如“迈”“水合”“平均跑”会误伤）；复合训练码 `TIR/TL/MT/ME/EM` 要展开成 `T/I/R`、`T+L（E）` 等。改规则后重跑 merge → fix_typography → lint，不能只改生成文件。
- **术语表与白名单施工安全**：`glossary.tsv` 必须保持 5 列和表头；批量改写用“读入→写临时文件→`os.replace`”，禁止先 `open(...,'w')` 再处理；行尾多余 tab 会让 `csv.DictWriter` 中途报错并截断文件。`forbidden` 严禁放会跨词误伤的短串（如“早安式”命中“早安式体前屈”、“过训”命中“受过训练”、“高翻”命中“提高翻铃”、“工作量”命中正常语境）；发现误报先判断译文问题还是词表过宽，收窄词表而不是改坏译文。
- **同系列配套书交叉统一（《力量训练计划》与《力量训练基础》）**：开新书先复制上一本 `glossary.tsv` 作基线再追加，不覆盖上一本；新书确定的专名/书名要反查上一本并同步（配套书名统一《力量训练计划》，著作名《够强了吗？》《刻薄的老头重力》，“早安式体前屈”写全，“美国国家体能协会”“威奇托福尔斯体育俱乐部”“力量训练基础：基本杠铃训练”），改前备份 `translated/`，改后两本都重跑 lint、build、封面回填、QA，并在两本问题记录登记。交叉统一只改译名用词，不改数字和结构。
- **索引自动翻译与卷尾索引重构（强制，2026-12 更新）**：索引先翻译条目文字；同时必须审计每个带页码条目是否可点击跳转到**当前 EPUB 的正文位置**。旧 Kindle/印刷版页码索引说明已过时，必须删除或改为“点击页码可直接跳转到正文对应位置。”，并同步改 `epub_work/translated/` 对应文本（不增删块，保持 QA 对齐）。`VDOT140` 等无空格串拆成 `VDOT 140`（全角空格）；A—Z 分节、`f`/`t` 的“页图／页表”格式按原书保留。
  - **情形 A：原书已有可靠 `page_N` 锚点（按文档分布正确）**：保留条目显示的原书页码，把每个页码/页码范围 token（含 `表`/`图` 后缀）包成 `<a class="index-link" href="同目录文档#page_N">`；范围链接到起始页；重写条目段落时**必须保留段落内原有空 `<a id="page_...">` 并清空其 `tail`**，否则会丢锚点或重复正文文本；CSS 追加 `p.index* a.index-link{color:inherit;text-decoration:none;border-bottom:1px dotted #8a6d3b}`（按原 class 适配）。汉森半马案例：483 条目 / 1304 个页码 token / 246 个目标页、0 断链，QA PASS；丹尼尔斯、汉森首马、汉森全马索引已有可用链接只需验 0 断链；MAF 的 `sec4-index.xhtml` 只是目录不是索引。
  - **情形 B：原书排版后旧锚点已失效或错位（80/20 案例）**：不要机械复用旧 `pageMap_*`（80/20 缺 82、153、154、222–224、240–252 无锚点，后段与索引页码错位约 28–30 页，末尾锚点还在索引自身）。按索引词条在当前正文块中语义定位：归一化去括号、去“与/和/及/的”等前导、去国名/大学/研究所后缀、人名分段、父词回退、子条目限父词所在文档；维护译名别名（如 琼·贝努瓦→本诺伊特、奥多米尼恩大学→奥尔德多米宁大学、乔→圣迭戈的乔）。为每个命中的正文块插入新独立 `<span id="idx..."></span>` 锚点，再把每个页码/范围 token 包装成指向该锚点的 `<a class="index-link">`；范围 token 链接到对应起始命中。80/20 结果：412/412 条目、794 个页码 token、398 个新锚点、0 断链、旧说明已替换，QA PASS。
  - **验收**：脚本先 dry-run，`unresolved` 必须为 0 才写入；写入前备份 `epub_work/backup_pre_index/`；改后验 zip `mimetype` 首项 STORED、全部 XML 可解析、索引链接数、0 断链、无 self-link、旧说明不存在、QA PASS；索引链接样式用 `color:inherit` + 棕金色点状下划线，避免阅读器默认蓝色链接。另一个项目脚本模板见 `references/pitfalls-and-fixes.md` 第 10 节。
- **TEU 实测补充（2026-12-22，多类别训练书 + 日程/海拔图密集图）**：
  - **标题/图注/表格/索引各自建 selector，不能一条 `p` 吞掉**：TEU 原 CSS 大量 `font-size:small/x-small`，后处理必须在合并 CSS 末尾用同等或更高 specificity 覆盖回 `1em`（正文）与相对 `em`（标题/图注/表注），同时**绝不写 `color`/`background-color`**（原书 `span.color/colork/grey/white`、`div.box/box1/box2` 颜色必须原样保留）。TEU 实测映射：章号 `p.h2c` 1.05em 黑体、章题 `p.h2c1` 2.05em、章末/参考/索引大标题 `p.h2a/h2a1` 1.55em、节标题 `p.h3c-k` 1.3em / `p.h3c` 1.24em / `p.h3c1` 1.16em / `p.h3c2` 1.15em / `p.h3ca` 1.06em、框标题 `p.boxhead` 1.35em / `p.boxhead1/2` 1.08em、图注 `p.caption/caption1` 0.88em、来源注 `p.src/srca/srct1/src-c/boxsrc*` 0.78em、目录 `p.toc*` 0.95em、索引 `p.index*` 0.86em、版权 `p.copy*` 0.82em、参考文献 0.9em 悬挂；正文 `p.bodytext*/normal*/normalst*` 宋体 1em 2em 缩进；`p.indentbullet*/boxbullet*/boxnumber*` 保留原悬挂缩进只换字体与行高；框内 `p.boxbodytext*` 0.95em 且正文缩进 2em。索引链接统一 `color:inherit;text-decoration:none;border-bottom:1px dotted #8a6d3b`。
  - **参考文献条目 class 统一**：References.html 中 `p.hanging1`/`p.hanging` 统一追加 `ref-entry`（185 条），只改 class 与 CSS，不动文字/id/链接；`p.ref-entry span/i/b{font-size:inherit}`。
  - **HTML 表注入后的审计基线分两层**：对 `_pretables.epub` 跑 `qa_epub.py`（块数/文本），对**注表后**的 `_tables.epub` 跑 `audit_links_anchors.py`（ID/href/页码锚点）并作为最终成品对照基线；对 `_pretables.epub` 直接跑链接审计会因 `td/th` 改变 leaf block 序号而报大量 `block-position changed` 与锚点 path 差异，不是成品错误。TEU 最终：13 张 HTML 表、旧表图引用/文件 0、ID missing 0、945 条内部链接顺序一致、351 page 锚点/682 页码链接不变、0 断链。
  - **字体复制后必须重跑后处理再封包**：从前作复制 4 个 TTF 后，TEU 全书仍缺 620 字（含表格/图内新词与版权固定字），用 `workspace/fonts/missing_chunks` 分族拉取 `text=` 并用 `Merger` 合并后四个 TTF cmap 均达 2662 字、可见字缺 0；**扩字是把新 TTF 写回项目 `fonts/ttf`，已生成 EPUB 里仍是旧拷贝，必须重跑一次 postprocess 把新字体重新写进 zip，再跑 colophon**。cmap 检查要过滤 `\u200b`（原书 XHTML 中不可见零宽空格），它不算缺字。
  - **`image_edit` 翻译日历/计划表与密集标注海拔图的高风险点**：模型容易改错月份表头（如 2/5/6 月全写成“一月至六月”）、整体错行或标题被裁切；输出必须逐格核对表头/日期/周次与关键数字，错了在 prompt 里写“从左到右六列必须严格依次为一月、二月、三月、四月、五月、六月，每格只写一个月”重做。海拔剖面图的多行注释要明确要求“注释水平横排、清晰可读、不留乱码”，竖排地名保持竖排；生成后抽查地名与注释。书名页底部出版社小 logo 易出现重复/乱码小字，必要时用 Pillow 覆写该小块或重做。
- **RRR 实测补充（2026-12-22，Running Rewired）**：
  - **译文漏行内标记导致批量丢交叉引用内链**：build 后内部链接 1028→840，27 篇文档共丢 188 条（练习页动作名链接到单动作页、正文“第N章/表8.1/图9.1”链接等）。不要只靠 QA 的 broken=0；必须跑 `audit_links_anchors.py 原书 成品` 对比内链数与顺序。恢复时用 `block_list` 按块序号对齐源/成品，将源 `<a>` 标签经 `glossary.tsv` + 章/表/图/练习编号规则映射为中文串，再用 `wrap_first_unlinked_label` 包裹译文首次出现；RRR 恢复 188 条、unresolved 0、内链 1028/1028 顺序一致。脚本模板见本项目 `restore_links_rrr.py`。
  - **参考文献本就统一 class 时不要硬加 `ref-entry`**：`audit_links_anchors.py` 的块签名含 class，RRR 给 80 条 `p.ref` 追加 `ref-entry` 会产生 5 条假性的 `ids block-position changed`；原书条目已同 class 时保留 `p.ref` 并在 CSS 写 `p.ref, p.ref-entry { ... }`，即可统一悬挂排版且审计 `block-position changed=0`。
  - **原书 NCX 非法嵌套**：RRR 原 `toc.ncx` 同样多出 `</navPoint>`，虽能被解析但层级错乱；后处理按 `toc_map.tsv` 重建合法扁平 27 节点、`dtb:depth=1`，逐条验证目标文档与锚点存在。
- **全库 HTML 表格统一版式规则（2026-12-23，14 本成品复查）**：
  - **巡检范围**：同类问题排查必须遍历全部成品 EPUB 的 XHTML，按 `table` 统计 class、`table-layout:fixed`、`colgroup`、`thead`、逐格边框、跨页规则与宽表 `nowrap`；不要只看最新两本，也不要给无 HTML 表的书（MAF、汉森首马、汉森全马）硬加表格。
  - **fixed 布局必须有 `<colgroup>` 显式列宽**：固定表格布局只认 `<col>` 与首行单元格宽度；写在后续 `tbody` 的 `td.rownum`、`td.rowhead` 或其他行单元格宽度在 fixed 下无效（《跑步的科学》`fast-table` 首列因此变成 50%，`plan-table` 8 列等宽）。补 `<colgroup><col class="wXX"/>` 并在 CSS 写列宽；列数必须按每张表的 `max(colspan)` 实测生成，不能假设同 class 同列数（《汉森半程》12 张 `pace-table` 实为 2/3/6 列三种，统一插 3 列会把 6 列表挤坏）。
  - **只有纯水平线且无 rowspan 的表才把边框移到 `tr`**：RRR 那类 `td{border-bottom}` 各列错位可改 `tr{border-bottom}`；但两列且含 `rowspan` 合并格的 `table.tbl1.sched`（《跑向巅峰》）逐格 `border-bottom` 是正确的，不能机械改 `tr` 切断合并格。全网格表（`border:1px solid`）不存在此问题，不要改。
  - **超宽表不要用 0.58em 硬挤**：≥11 列且 `white-space:nowrap` 的附录/成绩表（《跑向巅峰》11–18 列、FRR 13 列、TEU `grade-table` 15 列与 `plan-template` 13 列）必须横向滚动：CSS `.table-scroll{width:100%;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}`，表格 `min-width` 按列数实测（RttT cols-11/12=420px、13=540px、14=620px、16–18=600px；FRR=620px；TEU grade=620px、plan=560px）。**不要新增包裹 div**（会改块序号/锚点 path，TEU 实测直接链接审计 FAIL）；把 `table-scroll`/`cols-N` 类加到已有 `.table-block` 上（`class="table-block table-scroll cols-13"`），CSS 用 `.table-scroll > table.xxx{min-width:...}`。改后必须跑 `audit_links_anchors.py`，`ids block-position changed` 只允许 class 变化（同序号），出现 ordinal 位移就是插了块元素。
  - **转义 `<br/>` 文本**：FRR 实测 8 个文件 158 处单元格写成了 `&lt;br/&gt;` 字面文本，阅读器里显示 `<br/>`；全库扫 `&lt;br`，在表格片段内恢复成 `<br/>` 标签；文本比对前先剥掉备份里的 `<br/>` 字面串，其他文字必须逐字一致。
  - **长表跨页**：`thead{display:table-header-group}`、`tr{page-break-inside:avoid;break-inside:avoid;-webkit-column-break-inside:avoid}` 统一加；长表不要给整块 `break-inside:avoid`，否则整表移页留大空白。滚动容器（挂载在 `.table-block`）在 Chromium PDF 仍可按页拆分（RttT 56 行表 27 页末行存在），但需实测末行文字在 PDF 中。
  - **渲染验收**：写脚本解压 EPUB 注入测量 JS，用 Edge headless 在 360px 与 320px 各测一遍：每张表逐格 `scrollWidth<=clientWidth+1`、`body.scrollWidth<=根宽度`（注意 `bodySW-bodyCW` 的 16px 可能只是 body padding）、表格无列溢出；Edge 无头窗口最小宽度约 500px，注入 `html{width:360px!important;max-width:360px!important}body{max-width:100%!important}` 约束排版宽度。本轮实测 14 本中仅 5 本需改：汉森半马 12 表、跑步的科学 (15 plan+2 fiber+图片溢出)、FRR (3 附录滚动+43 schedule colgroup+158 处 br)、TEU (2 宽表滚动)、跑向巅峰 (35 附录滚动+121 tbl1 colgroup)；80/20、AFR、RRR、SS、Daniels、PP 复核无需改。
  - **纯图段落缩进导致图片溢出**：SciRun 原 Calibre CSS 给 `img.calibre24` 等写死 `width:372px`，且图片所在 `p.msonormal2` 有 `text-indent:0.5in`；只加 `img{max-width:100%;height:auto}` 仍溢出（100%图宽+缩进）。给仅含 `<img>` 且无文字的 `<p>` 批量加 `.image-para`，CSS `p.image-para{text-indent:0;text-align:center}` 后页面才 0 溢出（SciRun 14 文件 43 段）。完整细节与代码片段见 `references/pitfalls-and-fixes.md` 第十三节。
- **lint 短句误报判定（《丹尼尔斯经典跑步训练法》）**：表格单元格、目录词条与短标题会触发成批“疑似电报体短句”warning（几千条）；先按文件/文本定位，确认都来自这些场景后记入问题记录，只需保证非电报体 warning 与 error 为 0，不要为了消 warning 去改写词条或表格。
- **原书图片无 `max-width` 与 HTML 表格通栏（《力量训练计划》踩坑）**：原书 CSS 只有 `.image{width:auto;height:auto}` 时，1500px 图会溢出；`table.kf` 无 `width:100%` 时计划表列宽漂移、行跨页拆开。build 后跑项目 `fix_layout.py` 追加 `img.image{max-width:100%;width:auto;height:auto;display:block;margin:auto}` 与 `table.kf{width:100%;max-width:100%;table-layout:auto}`、`tr{page-break-inside:avoid}`（幂等，重复运行先删旧覆盖段）；顺序固定 build → fix_layout → replace_images → QA，并用 Edge headless 截图复核。
   - 替换图放 `epub_work/images/zh/`，用 `scripts/replace_images.py --epub <成品> --images epub_work/images/zh` 回填（脚本兼容任意 `images/` 或 `image/` 目录），逐文件 MD5 比对后重跑 QA。不要单独交付图片文件夹或图片 zip，除非用户明确要求。
   - **汉森系列三本通用规则**：用户明确要求该系列“图全都要求翻译成中文+英制单位换算成公制”。所有含文字的图（封面/半书名页/书名页、计划表、流程图、示意图、数据表、配速表/成绩表、营养表）都要中文化并统一公制；无文字动作线描、照片、logo、装饰小图标可保留原图，并建立完整图片清单逐张核对，避免遗漏。正文、目录、索引、OPF 简介和封面推荐语中的英里数也一并换算并记录。
   - **开源中文字体嵌入与颜色保留（汉森系列及六本前作经验）**：原 CSS 只追加字体规则、不改原有 `color`/`background-color` 与版式；正文 `Noto Serif SC`，标题/图注/表注/图例/目录/表格/索引/术语表/注释用 `Noto Sans SC`；**每族每字重嵌入一个完整 TTF（共 4 个），禁止 `unicode-range` 拆子集**，否则部分字会笔画偏粗。`body` 不设固定字号，标题用 `em`，正文缩进 `2em`，正文段落不写行内字体。删除旧字体（Overpass/Charis 等）及其 OPF manifest 项；4 个字体加入 manifest（`application/x-font-ttf`）并验证可见字符 cmap 全覆盖（缺字如 `⅛` 须扩展字体或等价改写并同步 `translated/`）。完整层级表、CSS 模板、排查步骤见 `references/font-and-typography.md`。
   - **原书 Cover.html 与新封面分辨率（《汉森首马训练法》踩坑）**：原书 `Cover.html` 不链接样式表，只给 717×1075 原图写 `style="height:100%"`（父级无固定高度时百分比失效）。若把封面替换成 1254×1880 高分图，WebKit/Edge 会按固有宽度显示并裁掉右侧和底部。build 后必须在后处理中把封面页改为单图自适应：`body` 内 `<p style="margin:0;padding:0;text-align:center"><img ... style="display:block;margin:0 auto;max-width:100%;max-height:100vh;width:auto;height:auto"/></p>`；并在 800×1200、窄屏各渲染一次确认完整不裁切。半书名页/书名页若原 HTML 固定 242×150、408×550，替换图保持同比例即可。
   - **原书 NCX 本身 XML 不合法（《汉森首马训练法》原书缺陷）**：原 `toc.ncx` 的 5 个 Part 级 `navPoint` 在 `<content/>` 后提前自闭合，后面却多出 `</navPoint></navPoint>`，导致 XML 解析失败、层级错乱；`patch_ncx` 的纯文本替换不会修标签。后处理脚本要按已翻译的 30 个标签重建合法 NCX：`dtb:depth=2`，Part 节点正确包裹所属章（6→7–8、9→10–11、12→13–16、17→18–23、24→25–27），其余顶层；修复后 `ET.fromstring` 验证、`docTitle/docAuthor` 全中文、无英文标签。类似原书结构缺陷写入《翻译要求与问题记录.md》，不要只改成品不修源转换。
   - **页码链接与锚点一致性验收（用户特别要求）**：凡原书 `page_*`/`pg_*` 锚点本身分布正确的书，英译中后不重新编号索引显示页码，保留原书印刷页码和 `#page_N`；并逐项比对原书与成品：`a href` 总数（外链清理后应等于原有减外链）、内部带片段链接数、598 个 `page_` 目标、312 个 `page_*` 锚点按文档分布完全一致、所有原 `id` 无丢失、全部内部链接 0 失效；索引保留 610 个 `<a>` 标签但 598 个是页码链接。正文翻译时若发现漏链，补回原 `href` 后再 build，不能改锚点名或把锚点移到相邻段落。目录链接文字改中文，`href` 指向的中文文档名与锚点保持原样。**例外：若原索引根本没有链接、旧锚点已错位，或仍是 Kindle/印刷版说明，按上一条“卷尾索引重构”改为指向当前 EPUB 正文位置的新链接，不要为了保留旧结构而保留坏锚点。**
   - **汉森首马图片与版式记录**：48 张内容图 = 17 张训练计划表（`localize_plans.py`）+ 11 张图表/决策树（`localize_textimg.py`）+ 17 张数据表/配速/成绩表（`localize_tables.py`）+ 封面/半书名页/书名页 3 张；44 张无字图保留。原书无 `max-height:100%`，但图片以 `width="550"/"500"/"499"/"497"/"496"/"410"/"402"/"400"` 固定宽度显示；不要全局设 `width:100%`，用属性选择器只放大这些 width≥400 的图表/表格图，排除 width≤150 的动作线描和作者照片。`f0051` 原书纵轴误标 `VO₂`，按图题/数据改为“血乳酸（毫摩尔/升）”；`f0163` 页脚“续下页”需留出底部空间（底边 1771），`f0230` 列宽 `[0,560,860,1355]` 防换行；成绩表 OCR 修正与时间末尾多余 `:00` 清理、`f0091` 配速换算都写入项目记录。
   - **同系列第二本《汉森马拉松训练法》踩坑**：① 直接继承首马 `glossary.tsv` 后逐条比对共有词条（本次 328 条差异 0），只追加本书条目并重清 `forbidden`，不要覆盖上一本；② 含行内装饰 `<img>` 的段落会被 `apply_block_text()` 剥离行内标记，导致该段 `<a>` 内链丢失（本书 Chapter08 两处 `Appendix03.html#app03` 消失），build 后必须逐文档比较源/成品 `<a href>` Counter，差集应只剩计划删除的外链，不能只看“内部链接 0 失效”；需要补链时在后处理脚本按上下文精确回插，不在成品手改；③ `image_edit` 生成的决策树/图常有英文残留或覆盖框压线，可用 Pillow 采样底色重绘覆盖框并目检（本书 `f0248-01.jpg` 两个灰框）；④ Cover 页后处理把 `Cover/Halftitle/Title` 的 `<title>` 与 `lang="zh-CN"` 逐一校正（`toc_map.tsv` 的键可能只有无版次书名，匹配不到 `Hansons Marathon Method, 2nd edition`）；⑤ 封面保留原书配色/人物并全中文重排，书名页“第2版”等小字要测像素框避免与“法”字重叠，裁取出版社 logo 用像素包围盒核对完整，不能目测裁掉底部三角；⑥ 正文每改一个用字都要重新核对 4 个完整 TTF 的 cmap 覆盖（如 `Hasegawa→长谷川` 新增“川”），缺字须补字形或处理；⑦ 原书 NCX 的 Part 节点数量与包裹关系每本不同，按实际节点重建（本书 29→28 节点：Part I→a10–a11、Part II→a13–a15、Part III→a17–a23），不要套用首马的 5 个 Part 映射；⑧ 原书 `img` 无 `height:auto` 时补 `img{height:auto;}` 防止按 HTML 固定 width/height 比例变形，但不全局写 `width:100%`。
   - **OPF 元数据全量本地化**：`build_epub.py` 的 `patch_opf` 只改 `dc:title`/`dc:language`；其余 `dc:creator/dc:publisher/dc:type/dc:format/dc:rights/dc:description`、guide 的 `Cover/Copyright/Contents/Title Page` 也要在后处理用 ElementTree 本地化（注册 OPF 默认命名空间与 `dc` 前缀，避免 `ns0:`），并把字体 manifest 项加入 OPF。改完检查 `dc:` 字段、guide、manifest 和 NCX 全部自洽。
   - **Edge headless 校验注意**：同一 `--user-data-dir` 会缓存旧 HTML；重渲染改过的页面要换 profile 目录或在 URL 加 `?v=N`，否则会误以为修改没生效。文件改完解包用 Python 内置 `http.server` 提供预览（需用完整 python.exe 路径启动 `Start-Process`），再 `msedge.exe --headless=new --disable-gpu --hide-scrollbars --window-size=800,1200 --screenshot=... URL`。
8. **更新记录**
   - 新术语、疑点、用户要求、原文错误写入《翻译要求与问题记录.md》；改术语后重跑第 5–7 步。

## 每章交付前自检清单

1. 抽读每章开头、结尾、最长段、表格前后段与对话段。
2. 搜 `他/她|他或她|她或他|他（她）|她（他）`。
3. 搜 `这位(教练|专家|博士|教授|作者|医生|运动员|跑者|选手|冠军)`。
4. 搜 `乃父|乃兄|(?<!高)乃(?!至)|(?<!既)遂|亦(?!即)|矣|焉|哉|曰`，排除现代词与专名后逐一改掉。
5. 确认 lint 报出的未登记拉丁词要么译成中文，要么入 `allow_latin.txt` 并说明理由。
6. 核对表格：行列数、组数×次数、配速、心率、百分比与原文一致。
7. 确认 glossary 新条目五列齐全、`forbidden` 有内容、`note` 有依据。
8. 搜中文与拉丁字母/数字间的空格、`[汉字]` 方括号占位符；核对 lint 无此类 error。
9. 重新构建并 QA 通过（有本地化图片则先跑 replace_images.py），抽查目录跳转、索引页码锚点（原书与成品 `page_*`/`pg_*` 锚点按文档分布一致、全部内部链接 0 失效，并逐文档比对 `<a href>` 数量，除已删除的外链外不得少链；含行内 `<img>` 的段落特别检查）、图片显示、字体与颜色层级（4 个完整 Noto TTF、无 `unicode-range`、`body` 无固定字号、图注/表注/图例/表格/索引有区分度）、封面不裁切、书名/导航文字；版权页 `.project-colophon` 仅 1 份、四行/图标齐全、字体无缺字且块序号无位移；随机打开成品 EPUB 或 Edge headless 截图确认。
10. 若把表图改成了原生 HTML 表格：确认注入前 `_pretables.epub` 已过 `qa_epub.py`，最终成品另验 HTML 表格数、旧表图引用/文件为 0、原 ID 与锚点全保留、内链 0 断链、全部 XHTML 引用 `book.css`、字体缺字 0；不要用旧 leaf-block 块数校验否定或放行最终成品。

## 本项目已知高风险点

- **近义术语错译**：pace 配速 ≠ speed 速度；stride 步幅 vs strides 加速跑练习；stride rate 步频；tempo run 节奏跑/乳酸门槛跑 ≠ 速度跑；repetition（跑步）重复训练 ≠ 次数；set 组 / rep 次 / work set 正式组 / failure 力竭；volume 训练量 / load 负荷 / intensity 强度；form 动作姿势；conditioning 体能训练；clean 翻铃/力量翻，不是“干净”。
- **官方译名差异**：`power clean` 在《力量训练基础》中作“力量翻”，社区常见“高翻”，以项目 glossary 为准；Daniels 的 T 强度官方简体版作“乳酸门槛跑”，不要写成“乳酸门槛训练”；作者名、书名统一按术语基线。
- **第二人称**：原文 you 统一译“你”，不用“您”；作者自称 we 译“我们”。
- **表格陷阱**：训练课表里大量缩写（Easy、Tempo、Long Run、Rest、Off、CT）必须按 glossary 统一；不要漏译表头与表注；不要动数字。
- **glossary 禁用词的子串误伤（第四本书踩坑）**：lint 按子串匹配 `forbidden`，严禁把正确译名或常用词的一部分写成禁用词，例如 `内收肌`（误伤“内收肌群”）、`四头肌`（误伤“股四头肌”）、`筋`（误伤“筋膜”）、`引体`（误伤“引体向上”）、`弯曲`、`臀部`、`反复`、`进步`、`清洁`、`重心`、`编程` 等；禁用词应是真正的错译（如“臀大肌群”“大腿后侧肌肉”“清洁杠”“质量中心”）。改完 glossary 必须重跑 lint，不要为了消灭误报去改正确译文。
- **根目录封面与 replace_images.py**：部分 EPUB 封面不在 `images/` 而在包根目录 `cover.jpeg`/`cover.jpg`；`replace_images.py` 已兼容根目录封面，回填前把该文件放进 `images/zh/`，同名即可（JPEG 格式、缩回原像素尺寸）。
- **PowerShell/Python 批量改文件**：禁止写 `open(p,'w').write(open(p).read().replace(...))`——外层 `open(p,'w')` 先求值会先把文件截断成空，再把空串写回；必须先 `s=open(p).read()`，替换后再 `open(p,'w').write(s)`，重要文件改前留分段备份。
- **连续表图与原书 HTML 表格**：跨页表格的多张图要统一画布宽度与竖线横坐标，阶段行等跨列单元格去掉内部竖线；原书 `max-height:100%` 要在 build 后用 `fix_image_layout.py --container-class ...` 覆盖，且满宽规则只作用于整页图容器，避免把版权页 `<p>` 内小 logo 拉大；`table.tbl1` 同时用于版权页与训练计划表时，按 `references/pitfalls-and-fixes.md` 第三节第6条固定列宽、拆分 `.credit`/`.sched` 样式并合并 `rowspan`。
- **目录扩展条目**：`toc_map.tsv` 不只覆盖 navMap 章节标签，还要检查 NCX 的 `<docAuthor>`、`pageList` 标题等非章节文字；纯数字/罗马数字页码保留原样。
- **单位残留复查**：即使已逐段换算，成稿前仍要用正则扫 `英里|磅|英尺|英寸|码|mph|lb|mi|feet|inches|yards`，区分历史赛事项目名（可保留并括注公里数）与遗漏单位（必须换算）。
- **单位**：默认英里/磅数值照录、换算只括注；mile pace 不要悄悄换成公里配速而不说明。用户明确要求“英制全部换算公制”时，正文、表格、图内文字统一换算并逐处记入问题记录（换算关系与取整规则），不留英制单位。
- **图片中的文字**：问卷、自打印表格、评分表、训练计划表等印刷表单默认重绘中文（第四本经验），照片、手写＋曲线图、纯示意图默认保留原图并登记；用户要求图内文字本地化时按工作流第 7 步与 `references/pitfalls-and-fixes.md` 第五节处理，不伪造替代文本、不改图片以外的 alt 结构。
- **排版空格**：中文与拉丁字母、阿拉伯数字之间不加空格（“吃B族维生素”“第1章”“系统1”“MAF训练法”“20世纪70年代”）；英文词组内部与数值和拉丁单位符号之间保留标准空格（`400 IU`）；不用 `[并]` 之类占位符式记号；改完用成品可见文本正则复查。
- **低清表图与 HTML 表格**：低 PPI/模糊表格图不要继续死磕 Pillow 重绘或局部覆盖，直接转为原生 HTML `<table>` 是首选；转换时保留原 ID/锚点、处理 `<`/`&` 实体化，并把 `qa_epub.py` 通过基线留在注表前的 `_pretables.epub`。`td/th` 会被旧 QA 计为 leaf block，最终成品改用专项结构/链接/字体/表格审计，不能虚报旧 QA PASS。
- **重建覆盖**：`build_epub.py` 以原书为模板，重建会还原图片、CSS 与任何对成品的后处理；交付前按“lint → build → fix_image_layout（含 `--container-class`）→ 项目后处理脚本（如 `fix_page_layout.py`、`postprocess_epub.py`）→ replace_images → QA → 清理旧文件”顺序走完，只留最新成品。汉森系列项目后处理还必须包含：嵌入开源中文字体并追加字体层级 CSS、OPF 元数据全量本地化、原书非法 NCX 重建、封面 `Cover.html` 自适应、宽图属性选择器；全部完成后再跑 QA/自建校验脚本。
- **字体、颜色与链接（汉森系列 + 六本前作修订经验）**：原 CSS 只追加不改色；4 个完整 TTF（Noto Serif SC 正文 + Noto Sans SC 标题/图注/表注/图例/目录/表格/索引），**不要按 `unicode-range` 拆子集**；`body` 不设固定字号，正文相对单位、缩进 `2em`，并验证全部可见字符被 cmap 覆盖。改字体/CSS 后必须核对页码锚点与内部链接：保留 `page_*`/`pg_*` 与原 `href`，比较源/成品 ID、链接数、顺序、断链为 0；缺失空锚点/目录/索引链接按块对齐恢复，不可重编号。原书 NCX 可能本身 XML 非法，需重建合法嵌套结构再 QA。完整规则见 `references/font-and-typography.md`。
- **封面与宽图**：`cover.jpg` 若原 `Cover.html` 无样式表且只写 `height:100%`，替换高分图会裁切，必须改为 `max-width:100%;max-height:100vh;width:auto;height:auto`；满宽图片规则不能全书 `img` 一刀切，按原 HTML 宽度属性（≥400）用属性选择器限定，避免把动作线描、作者照片拉大。
- **旧稿**：不要把旧摘要当现状；改动后一律重新提取/重建/QA；更详细的问题与处置见 `references/pitfalls-and-fixes.md`。

## 资源

- 文风硬标准、体育类遣词用字细则与正误例句：`references/style-guide.md`
- 跑步/力量训练术语基线与已确认官方中文版：`references/run-strength-terminology.md`
- 字体、排版层级、颜色保留、CSS 模板与锚点/链接回归验收：`references/font-and-typography.md`
- 常见问题与处置（重建、目录、参考文献、空格排版、单位换算、图片本地化、交付验收）：`references/pitfalls-and-fixes.md`
- 原文提取：`scripts/extract_epub.py`；重建：`scripts/build_epub.py`；结构 QA：`scripts/qa_epub.py`；文风与术语 lint：`scripts/lint_translation.py`；空格排版自动修复：`scripts/fix_typography.py`；图片回填：`scripts/replace_images.py`；图片版式 CSS 修复：`scripts/fix_image_layout.py`；版权页项目声明区：`scripts/add_colophon_badge.py`（图标素材 `scripts/assets/powered_by-dsh.png`）；链接/锚点审计：`scripts/audit_links_anchors.py`
- 公共函数：`scripts/_epub_common.py`（仅标准库）；字体/CSS/锚点后处理公共库：`scripts/epub_polish_lib.py`（`lxml` + `fonttools`，供项目后处理脚本导入 `patch_css_fonts`、字体嵌入与锚点/链接对比）

---

许可证：本文档采用 [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt)；代码使用 GPL-3.0-or-later，详见仓库根目录 LICENSE.md。
