# 常见问题与处置（踩坑清单）

本文件整理自《The MAF Method》项目（`run-books-translation` 首次实战），后续同类书动工前先读一遍。每条按“现象—原因—处理—验收”记录，避免重复踩坑。

## 目录

1. 原书结构与重建
2. 参考文献与拉丁字母保留
3. 术语、文风与排版
4. 英制换算公制
5. 图片提取与图内文字本地化
6. 工具脚本
7. 交付与验收

---

## 一、原书结构与重建

### 1. 目录（nav.xhtml / toc.ncx）没有本地化

- **现象**：正文与标题已全译，但阅读器目录仍是英文；`epub_work/manifest.json` 里也找不到 nav/NCX 的文本块。
- **原因**：`nav.xhtml` 与 `toc.ncx` 不在 spine 内，`extract_epub.py` 不会把它们列为文档，`build_epub.py` 默认原样复制。
- **处理**：建 `toc_map.tsv`（两列：原文标签 `<TAB>` 译文标签），覆盖章节、封面、书名页、目录、结语、参考文献和 `beginning` 等全部条目；重建时传 `--toc-map toc_map.tsv`；注意原文弯引号 `’` 与直引号 `'` 两种写法都要列（脚本会把 `’` 归一成 `'` 查表）。
- **扩展条目（《80/20 Running》踩坑）**：NCX 里除 `navMap` 章节标签外，还可能含 `<docAuthor>`（如 `Matt Fitzgerald`）和 `<pageList>` 的标题（如 `Page mapping for 8020 Running`）。这些 `<text>` 不在正文目录里，容易漏译；在 `toc_map.tsv` 补上作者名与页码对照标题即可，`i`、`ii`、`1`、`2` 等纯数字/罗马数字页码保持原样。构建输出只打印 `localized ncx` 而没有 `localized nav` 是正常现象（EPUB2 只有 NCX）。
- **验收**：打开成品解出 `OEBPS/nav.xhtml` 与 `OEBPS/toc.ncx`，确认标签全为中文且与正文标题一致；特别核对第 4 章这类“MAF180”等特殊写法，以及 `<docAuthor>` 与 `pageList` 标题。

### 2. 块内包住整段文字的内联标签被清掉

- **现象**：结语的 `<p class="marketing-link"><a href="https://philmaffetone.com/method/">Click here to start!</a></p>` 重建后只剩纯文本，链接消失；标题 `<h2><b class="overpass-bold">…</b></h2>` 的字体包裹也没了。
- **原因**：早期 `apply_block_text` 直接清空子元素并写 `el.text`，没有保留整段包裹标签。
- **处理**：`build_epub.py` 已支持 `WRAPPER_TAGS = ("a","b","strong","i","em","span")`：当块内只有一个包裹元素且其文本等于全块文本时，保留该元素并把译文写进它。前提是块里没有 `<img>`/`<svg>`。
- **验收**：重建后检查结语链接的 `href` 仍在、标题的 `overpass-bold`/`overpass-italic` class 仍在。对于原文是真实官网功能链接（非推广外链）的，要保留并在问题记录说明。

### 3. OPF 出现 `ns0:` 命名空间前缀

- **现象**：`package.opf` 被 ElementTree 重新序列化后变成 `<ns0:package xmlns:ns0="...">`，部分阅读器对 OPF 兼容差。
- **处理**：`patch_opf` 在 `ET.tostring` 前 `ET.register_namespace("", OPF_NS)`，输出后再注册回 XHTML 默认命名空间。
- **验收**：解出 OPF 看首行是否为 `<package xmlns="http://www.idpf.org/2007/opf" ...>`，`dc:` 前缀正常。

### 4. 重建会覆盖之前对成品做的修改

- **现象**：图片中文本地化后已用替换脚本回填，下一次 `build_epub.py` 重新生成后，图片又变回英文版；`--title`、目录等也按本次参数重新计算。
- **原因**：`build_epub.py` 以原书 EPUB 为模板，只重建 spine 文本块和 nav/NCX/OPF，其它资源（图片、CSS、字体）都从原书复制。
- **处理**：每次重新 build 后必须重跑 `scripts/replace_images.py --epub <成品> --images epub_work/images/zh`，再跑 `scripts/qa_epub.py`；不要手改成品后当作最终版。
- **验收**：成品内所有图片与 `epub_work/images/zh/` 逐文件 MD5 一致；QA PASS。

### 5. QA 进度不是 100%，不等于漏译

- **现象**：QA 显示 342/362 或 344/362（94.5%～95.0%），`docs not fully translated` 列出 `21_sec21.txt: 5/23`。
- **原因**：进度统计的是“成品文本块与原文不同”的数量。以下内容有意与原文相同或近似：参考文献 18 条保留英文、目录/章标题“MAF180”等与原文相同或只差空格的块、纯数字表格。
- **处理**：逐个查看 `pending_docs`，确认未译块都属于计划内保留（参考 `--verbatim`）；不要为凑进度而重译文献。
- **验收**：QA exit 0，errors 0，warnings 0；未译块可在问题记录中逐条说明。

### 6. 纯图片文档没有文本块

- **现象**：原书 spine 有两个文档（如 `coverPage.xhtml`、`sec11.xhtml`）没有对应 txt，manifest 里 `txt` 为空。
- **处理**：正常现象，不要硬造译文；QA/build 只处理有 `txt` 的 spine 文档，图片由图片替换流程负责。

### 7. XHTML `<head><title>` 仍是英文（《丹尼尔斯经典跑步训练法》踩坑）

- **现象**：正文、NCX 目录都已中文化，但阅读器工具栏和单章 XHTML 的 `<head><title>` 仍显示 `Cover`、`CHAPTER 1` 等英文。
- **处理**：`build_epub.py` 已补：对每个有译文文档，用 `TITLE` 块拼接（或首个 `HEADING`）写入 `<title>`；纯图片文档用 `toc_map.tsv` 查原 `<title>` 映射。`toc_map` 加载已提前到文档循环前。
- **验收**：解包抽查 `cover.xhtml`、`titlepage.xhtml`、`title.xhtml`、章节首段与中段分段、附录的 `<title>`，应为中文。

---

## 二、参考文献与拉丁字母保留

### 1. 参考文献表保留原文

- **做法**：文献条目的作者、篇名、期刊、年卷、DOI/URL 原样保留；只译小标题与首尾说明句。
- **工具**：lint 传 `--verbatim 21_sec21.txt`（可多个文件）；这些文件仍校验标记序列、编号与空块，但跳过拉丁残留/链接/文风检查。
- **问题记录**：写明哪些文件、哪几条、为什么（学术惯例，避免二次转写造成引用错误）。

### 2. 允许保留的拉丁字母与白名单

- 在 `allow_latin.txt` 每行写一个词条（或多词用空格分隔，会按词匹配）；`#` 开头为注释，行尾 `#` 后也算注释。
- 容易漏登记：单字母维生素 `B`、`C`、`D`、`E`（要显式各占一行）；合写术语 `MAF180`、`H1N1`、`COVID-19`（实际切成 `COVID` 与数字，登记 `COVID` 即可）、`VO2max`、`1RM`、`RPE`、`IU` 等。
- **注意**：旧版 lint 按空白分切整份文件，注释里的 `b`、`d` 曾被误加入白名单，导致未登记的 `维生素 B` 也能通过；现已改为按行去掉 `#` 注释后再分词，注释不能当白名单用。
- 缩写首次出现写“中文全称（缩写）”，后文统一用缩写；拉丁格言（如 `Primum Non Nocere`）保留原文并加中文释义。
- 允许保留拉丁字母不代表可以不译术语；lint 报出的未登记拉丁词必须逐个处理：译成中文或登记并写明理由。

---

## 三、术语、文风与排版

### 1. 近义术语不要混

- `health` 与 `fitness`：本书作者把 fitness 定义为“身体活动（含锻炼与运动）的质量”，全书统一“健康与体能”，不译“健康与健身”“体适能”。
- `overfat` ≠ `overweight`（超重）/ `obese`（肥胖）：统一“体脂超标”，指体脂过量到足以损害健康，包含体重正常者；`overfat pandemic` 作“体脂超标大流行”。
- `maximum aerobic function` / MAF → “最大有氧能力（MAF）”；`MAF Test` → “MAF测试”；`MAF HR` → “MAF心率”；`180 Formula` → “180公式”；新版官方书名作《…MAF180 训练法…》，正文合写“MAF180”，不写“MAF 180”。
- 新术语、新禁译及时写入 `glossary.tsv` 的 `forbidden` 列，重跑 lint。

### 2. 中文与拉丁字母、数字之间不要空格（用户明确要求）

- 规则：中文汉字与拉丁字母、阿拉伯数字、百分号之间**不加空格**：`吃B族维生素`、`维生素D`、`MAF训练法`、`第1章`、`系统1`、`20世纪70年代`、`125–135次/分`、`50%的`、`COVID-19的`、`H1N1流感`、`93平方米`、`4茶匙`。
- 序号 `a)`、`b)`、`d)` 后接中文也不加空格：`a)或b)`、`b)类的`。
- **保留的空格**：英文词组/拉丁格言/参考文献内部（`maximum aerobic function`、`Primum Non Nocere`）；数值与拉丁单位符号之间（`400 IU`，全篇统一）；序数列表编号后（`1. 为什么MAF有效`，点号与数字不是汉字）；版权行 `© 2020菲利普·马费通`。
- **自动修复**：`scripts/fix_typography.py --translated epub_work/translated --apply`（默认先预览，自动备份到 `translated_before_typography/`）；术语连写用 `--join "MAF 180=MAF180"`，并在 `allow_latin.txt` 登记连写后的词。
- **lint 拦截**：`lint_translation.py` 已将“中文与拉丁/数字/百分号间空格”“a) 后接中文的空格”设为 error，把 `[并]` 这类方括号单/双字记号为 warning；`--verbatim` 文件跳过这些检查。
- **不要用占位符式记号**：原文引文中的编辑插入方括号 `[and]` 译成中文时直接去掉方括号写“并”，不要保留 `[并]` 这种观感。

### 3. 书名、标题与文件名联动

- 排版规则变化涉及书名时（如《MAF 训练法》→《MAF训练法》），要同步：`01_sec1-titlePage.txt` 书名行、`04_sec4-index.txt` 目录、`toc_map.tsv`、`build_epub.py --title`、输出文件名；删除旧版 build 文件，避免交付过期版本。
- 封面图片中的标题排版单独检查：原封面按两行排“MAF／训练法”，不涉及中拉空格；若图内标题带空格则按同一规则重绘。

### 4. lint 的假阳性

- 目录里的两字短条目（“引言”“参考文献”）会触发“疑似电报体短句”；以“）。”结尾的段落会触发 `'）'` 短句；结语“恭喜你！”也会触发。逐条复核，确属正常则在问题记录写明，不必为消 warning 改坏文气。

### 5. 标点与数字

- 中文弯引号、全角标点；`125–135次/分` 用 en dash，不用连字符；`7–9小时` 同理；数字范围、百分比、心率、周次、组次照录不改写；`4 teaspoons → 4茶匙（约16克）` 这类换算后括注原意，不反向改数。

### 6. 原书 HTML 表格版式错位（《Running to the Top》版权页与训练计划表）

- **现象**：第2页“版权与制作信息”标签与值之间空出 30% 版面；第64页起第12–13章上百张周计划表右侧内容起始位置漂移、标签列留白过大；同一星期多行备选在左列留下横线。用户会描述为“部分内容错位，可能是原文件带来问题”。
- **原因**：原书把同一个 `table.tbl1` 既用于版权页又用于训练计划表，CSS 只有 `td.left1{width:30%}`、表宽 auto、无固定布局；原书还用空 `<td class="left1"/>` 表示同一星期的后续备选项（XHTML 空单元格），视觉上形成多行单列拼行。
- **处理**：写项目级后处理脚本（如 `epub_work/fix_page_layout.py`），在 build 后执行，给两类表拆分样式并改写结构：
  - 基础：`table.tbl1{width:100%!important;table-layout:fixed;border-collapse:collapse}`；标签列固定窄宽、`vertical-align:top`；改完两列起点在所有表中一致。
  - 训练计划表加 `.sched` 类：标签列约 `5.2em`、粗体；字号 95%、行高 1.55；`td{border-bottom:0.5pt solid #d8d8d8}`、末行去线；`table/tr{page-break-inside:avoid;break-inside:avoid}`；`h3{page-break-after:avoid;break-after:avoid}` 防止星期表标题与表分离。
  - 同一星期多行备选：把后续行的空 `<td class="left1"/>` 删掉，并给首行标签加 `rowspan="N"`，左列自然没有内部横线，右列各备选行仍可分隔。
  - 版权页单独加 `.credit` 类：标签列约 `6.4em`、字号 100%、行高 1.65、不加分隔线；“封面照片”占两行 → 首行 `rowspan="2"`，次行只留右侧值单元格。
- **验收**：构建后逐页渲染（Edge headless 截图或阅读器打开）确认：版权页标签/值对齐、无 30% 空白；计划表星期列窄而齐、同日多行合并；版权页小 logo 未被图片规则误伤；附录表图仍满宽。改动只写入项目后处理脚本，不手改成品，重建后必须重跑。

### 7. 训练计划表批量翻译与数字校验（《Practical Programming》踩坑）

- **表格自动翻译的高频误伤**：
  - 把 `x` 批量替换为 `×` 时会命中 `max` 里的 `x`，产生 `ma×`；必须先把 `max` 译为“最大重量”或使用 `(?<=数字)x(?=数字)` 限定。
  - 多词动作名要先长后短：`DB Front Squat` 必须在 `Front Squat` 之前替换，否则留下 `DB 前蹲`；`CG Bench` 要显式映射“窄握卧推”；`PR sets of 5` 是“5次个人纪录组”，不能把 `PR` 一律当 Press（推举）。
  - `Mon - Heavy` 这类带空格的“星期—强度”组合要在去空格前统一成“周一——重”；日期别名、`Deload`、`MEET` 等表头/短标签单独建映射。
  - 清理括号时不要用简单替换改写顺序，容易丢掉 `90%` 或留下 `（周一)`；语义应保持“（训练量日推举的90%—95%）”这种中文顺序，不能省百分比。
- **验收**：拼装后先跑结构与块数校验，再逐块比对原文与译文的阿拉伯数字多重集合（忽略年份、`90,000→9万`、英文数词转中文数词等合法转换），任何缺失的百分比/重量/组次都要回到原块逐行修；同时检查全角括号配对、`（...）` 内英文残留。
- **术语表批处理**：写 `glossary.tsv` 前先校验每行恰好 5 列，用“读入内存→写临时文件→`os.replace`”替换，严禁先 `open(path,'w')` 再处理（一旦中途异常会把整表截断）。本次曾因行尾多余 tab 导致 `DictWriter` 报 `None` 键并截断文件，只能从上一本基线重建再补新术语；重写后要确认表头 `original/zh/category/note/forbidden` 仍在。
- **forbidden 子串误伤**：禁止把会跨词命中的常见词放进 `forbidden`，例如“早安式”命中“早安式体前屈”、“过训”命中“受过训练”、“高翻”命中“提高翻铃”、“工作量”命中正常语境；禁用项必须是真正的错译。发现误报先判断是译文问题还是词表过宽，必要时收窄词表，不要为了消错改坏正确译文。

### 8. 同一系列配套书的交叉统一（《力量训练计划》+《力量训练基础》）

- 续译同一作者的配套书时，把上一本的 `glossary.tsv` 当基线并在动工前复制到新项目，先跑一遍旧术语表，新增术语追加到副本；不要覆盖上一本。
- 第二本翻译中确定更规范的专名/书名后，反查上一本译稿并同步：配套书名（《力量训练计划》，不写《力量训练实用计划（第二版）》）、作者著作名（《够强了吗？》《刻薄的老头重力》）、动作全称（“早安式体前屈”不简写“早安式”）、机构名（“美国国家体能协会”）、出版社与作者机构（“威奇托福尔斯体育俱乐部”）。改完上一本后重跑 lint、build、封面回填与 QA，并在两本《翻译要求与问题记录.md》都登记。
- 交叉统一只改译名与用词，不改数字、组次和结构；改前备份上一本 `translated/`（如 `translated_pre_consistency/`），便于回溯。
- 新书 `forbidden` 里不要放容易子串误伤的短词（如“迈”“水合”“平均跑”“速度跑”会命中正确译名或正常语境）；改完两本都重跑 lint、build、replace_images、QA，并各自写问题记录。

### 9. 跑步训练表格的规则顺序与复合训练码（《丹尼尔斯经典跑步训练法》）

- `cell_tr.py` 必须“精确整句 → 长短语 → 短词/正则”按序匹配：`at I pace` 先于 `I pace`；`L = lesser of ... & 2.5 hr` 先于 `2.5 hr`。否则条件句会被短规则截断。
- 复合训练码 `TIR/TL/MT/ME/EM` 展开为 `T/I/R`、`T+L（E）`、`M+T`、`M+E`；`Q1/Q2/Q3` 保留；删除会误改时间表的宽泛规则（如 `steady (\d+) T` 不能只改一半）。
- `to` 范围转“至”，`km`→“公里”，`×` 两侧空格清理；`forbidden` 不放过短词以免子串误伤。
- 改规则后重跑 merge → `fix_typography.py --apply` → lint；数字矩阵与原文多重集合比对，不能只手改生成文件。

### 10. 索引自动翻译与卷尾索引重构（丹尼尔斯 / 80/20 / 汉森半马）

- 索引条目多、重复率高：写项目脚本用术语映射 + 中英交叉表翻译，保留 A—Z 字母分节与显示页码；`f`/`t` 页码改“页图／页表”，`VDOT140` 拆成 `VDOT 140`；英文专名登记白名单。
- **旧 Kindle/印刷版索引说明全部过时**：删除或替换为“点击页码可直接跳转到正文对应位置。”，并同步改 `translated/` 对应行（不增删段落块，否则 QA 文本块比对失败）。旧说明包括“本索引页码指本书印刷版……使用搜索功能”“本书印刷版的索引页码与电子书页码并不完全对应……点击页码可以跳转”等。
- **先审计哪些书真的需要重构**：遍历所有成品 EPUB，定位文件名含 `index` 的文档并统计 `<a>`；80/20 索引 `OEBPS/9780698165847_EPUB-33.xhtml` 有 423 个条目段落但 0 个页码链接；汉森半马 `OEBPS/xhtml/Index.html` 仅 1 个指向 Contents 的链接，其余页码均为纯文本；丹尼尔斯 `OEBPS/index.xhtml` 1003 链接、汉森首马 `OEBPS/xhtml/Index.html` 610、汉森全马 847，均已可用，只需 0 断链验证；MAF 的 `sec4-index.xhtml` 只是目录不是索引；其余书无索引。审计时注意 URL 编码路径要 `urllib.parse.unquote`，否则 Starting Strength 的 `%21` 会假报 177 条 broken。
- **情形 A：用现成 `page_N` 锚点重链（汉森半马）**：483 个条目段落拆成尾部纯页码 token（含 `11–12`、`113表`、`208图` 等，范围链接到起始页 `#page_N`），逐个包成 `<a class="index-link" href="Chapter7.html#page_169">`；`page_1..page_284` 共 293 个锚点无缺号，1304 个链接 0 断链。**重写条目段落时必须保留段落内原有 `<a id="page_278">` 等空锚点并清空其 tail（原锚点 tail 可能带着整段原文，直接保留会重复文本）**；否则 `page_` 锚点从 295 变 291、QA 报错。CSS 追加 `p.indexmain/.indexsub/.indexmain1 a.index-link{color:inherit;text-decoration:none;border-bottom:1px dotted #8a6d3b}`。
- **情形 B：旧 `pageMap_*` 锚点不可信时，别硬链旧锚点（80/20）**：全书 247 个 `pageMap_*` 缺 82、153、154、222–224，240–252 无锚点，pageMap_226–235 在索引自身、236–237 在作者简介，与索引页码错位约 28–30 页（如“食欲，234”正文最近 pageMap_205，“临界速度测试，242–43”最近 215，“越野滑雪，245”最近 217）。做法：按 spine 顺序收集正文叶块（`p/li/td/th/h1-h6/dt/dd`，排除索引），归一化词条（去括号、去前导“与/和/及/的”、去国名/大学/研究所后缀、人名分段、父词回退、子条目优先限定在含父词的文档）；维护别名：`琼·贝努瓦→本诺伊特/琼·本诺伊特`、`奥多米尼恩大学→奥尔德多米宁大学`、`乔（跑者）→圣迭戈的乔`。为命中正文块插入 `<span id="idx8020refNNN"></span>`，每个页码/范围 token 按命中序号分位映射（单 token 命中多取首个，多 token 取分位）；最终 412/412 条目、794 个链接 token、398 个新锚点、0 断链、0 self-link。脚本模板在 `80-20 Running/epub_work/tools/rebuild_8020_index.py`，汉森半马模板在 `Hansons Half-Marathon Method/epub_work/tools/rebuild_hhalf_index.py`。
- **验收**：先 dry-run 到 `unresolved 0`；备份到 `epub_work/backup_pre_index/`；改后用检查脚本确认 `mimetype` 首项 STORED、XML 全过、索引链接数、0 断链、旧说明不存在、新说明存在、QA PASS；若改动正文/索引文本同步 `translated/`。索引链接 CSS 用 `color:inherit` + 棕金色点下划线，避免默认蓝色。

### 11. lint 的“电报体短句”成批误报（《丹尼尔斯经典跑步训练法》）

- **现象**：7026 块全稿 lint 报 2804 条 warning，全部是“疑似电报体短句”，来自表格短单元格、目录短条目、图题与短标题（如“训练课”“总时长”“75分钟”）。
- **处理**：按来源确认属于表格/词条/短标题后不逐个改；只要求非电报体 warning 与 error 为 0，把该已知误报写进问题记录。不要为了消 warning 把表格词条改成长句或删标题。


---

## 四、英制换算公制

- **触发条件**：用户明确要求“英制单位全部换算成公制单位”。未要求时按 style-guide 默认“英制照录、必要时括注”。一旦要求，正文、表格、图内文字全部统一公制，不留“mi”“lb”“inches”“sq ft”“°F”等英制单位（`km` 等公制单位可在 allow_latin 登记后保留）。
- **换算依据要记入问题记录**，逐处写原值→新值→系数：
  - 1 英里 = 1.609344 km；1 平方英尺 = 0.0929 m²；1 茶匙砂糖约 4 g；1 英寸 = 2.54 cm（若只给“用英寸或厘米测量”则译“以厘米测量即可”，不出现数值）。
  - 本项目的具体换算：`4 teaspoons of sugar` → 4茶匙（约16克）；`hundreds of miles` → 数百公里；`in inches or centimeters` → 以厘米为单位测量即可；`1,000 square feet` → 93平方米；`bpm` → 次/分。
- **不换算的东西**：年龄、心率、百分比、周次、组数、次数、配速写法中的分秒（仅换距离单位时同步换配速口径并说明）。
- **图片/表格里的英制**：同样要换算；先把每一格的原值、换算公式、取整规则写进问题记录，再用脚本生成图或表。
- **成稿前残留扫描（《80/20 Running》踩坑）**：逐段换算后仍可能漏掉“195磅（88.45公斤）”“4.5英里/小时（7.24公里/小时）”“每英里快1秒”“480码”这类混写或漏网项；用正则 `英里|磅|英尺|英寸|码|mph|kph|\blb\b|\bmi\b|miles?|pounds?|feet|inches|yards?` 扫全部译文，逐条判断：历史赛事项目名（the mile → “1英里赛（约1.61公里）”）可保留，其余一律改成纯公制；配速差换算用“每英里差 1 秒 ÷ 1.609344 ≈ 每公里差 0.62 秒”，并用换算值替换原值。

---

## 五、图片提取与图内文字本地化

### 1. 先分类再动手

- 从成品解出 `OEBPS/images/*` 存到 `epub_work/images/original/`，逐张查看。
- 纯数字章节徽标（`ch-number1..12.png`）与图形 logo（`logo.png`）无英文文字，**保持原样**；有英文文字的封面与图表才本地化。本项目 20 张里 7 张有字（`cover.jpg`、`image1..6.png`）。
- 记住每张图属于哪个正文块（如系统 1/2 对比图属决策章、MAF 测试表属 180 公式章）；图内术语按项目 glossary 统一（体脂超标、最大有氧能力、HPA轴、系统1/2 等）。

### 2. 普通图表与封面用 `image_edit` 重绘

- 先把原图上传取得 URL（本地路径不能直接给 image_edit），逐个请求改图；prompt 中用中文引号“”标注要生成的文字，明确“保持原版式、配色、图标，只替换英文文字为中文”。
- 生成结果尺寸和原图往往不一致（如 2431×970、1439×1638、3312×712），不要直接放入 EPUB：用 Pillow 缩回**原图像素尺寸**（对齐原版式，避免撑破页面或模糊）。
- 输出格式以 EPUB 内实际扩展名为准：`cover.jpg` 必须存为 JPEG（image_edit 可能返回 PNG）；其余 `.png` 用 optimize 保存。
- 逐张人工目检：文字是否缺字/错字/截断、术语是否正确、左右栏是否对应；不要只看缩略图。
- **照片封面与书名页（《80/20 Running》经验）**：照片类封面可把原图上传后交给 `image_edit`，prompt 明确“保持人物、背景、构图、配色不变，只把所有英文替换为指定中文”，生成图常为原图 2 倍像素，须缩回原像素并保存为 JPEG；封面圆形徽章、作者名、副标题等小字必须逐字核对。纯文字书名页可用 Pillow 重排（`arialbi.ttf` 排“80/20”、`msyhbd.ttc` 排中文书名/副标题/作者），原出版社图标可裁出保留，旁边社名译成中文（如“新美国图书馆”）；作者照片、纯装饰剪影、机构 logo 等无英文正文的图原样复制。作者简介中仅作标识的英文书名若暂无官方中译本，可暂译并在问题记录登记。

### 3. 含精确数字的图表用 Pillow 重绘，不让图像模型写数字

- **踩坑**：MAF 测试表（image2）是 4 个月 × 5 段的配速表，让图像模型重写极易改错数字；改用 Pillow 按原表复刻版式。
- 字体：Windows 可用 `C:\Windows\Fonts\msyh.ttc`（常规）、`msyhbd.ttc`（粗体）、`simhei.ttf`；`pip install Pillow` 即可。
- 换算示例（英里配速→公里配速）：原表 Mile 1–5、每英里用时；改为“第1–5段 · 1.61/3.22/4.83/6.44/8.05 km”，单元格 = 每英里用时秒数 ÷ 1.609344，四舍五入到秒；4 列月份顺序不变，表头与副标题用中文说明“每公里配速（分:秒）；行首为各段累计距离”。
- 重绘脚本留在 `epub_work/` 并可复跑；图内数值人工复核一遍。
- 其他常见图：流程图、循环图、层级图、腰高比示意图，全部按中文版术语与版式逐项核对。
- **连续表图必须统一网格几何（《80/20 Running》踩坑）**：原书把一张跨页表拆成多张截图（如 `Tables_Page_179-1`、`179-2`），各图宽度常在 857—887px 间浮动、左右白边不一致。只按各自原尺寸重绘，阅读器套用 `width:100%` 后第二张仍会显得更小、列线错位。做法：同一类表统一画布宽度（如 93 张跑步计划表统一 880px）和全部竖线横坐标（如 `[16,58,158,256,355,454,552,652,758,864]`；8 列铁人三项表统一 867px、`[8,80,192,302,414,525,636,747,858]`），行高可各图独立；这样连续图片按相同宽度显示时列线逐像素对齐。
- **跨列合并行去掉内部竖线**：OCR 按列切格会把“BASEPHASE／PEAKPHASE／TAPERPHASE”阶段行切成多个格。重绘时识别阶段行，文字整行居中，竖线绘制跳过该行内部（只画左右外框），横线保留上下边框，才能呈现真正的整行合并单元格，而不是多列单行拼成。
- **附录整页数据表（《Running to the Top》，2026-12-22 已升级为原生 HTML）**：第三本书 34 张图放在 `OPS/images/`，其中 `img010–img032` 原为附录整页数据表；早期用 Pillow 覆盖英文表头，现按用户“HTML 组优先”要求全部改为原生中文 HTML 表格（共35张表），旧图及 manifest 清零。数字矩阵/空白/截断均保留；表名、表头、总题“成绩分级表”、时间格式说明均由 `.table-caption`/`.table-group-title`/`.table-note` 控制。封面仍可用 `image_edit`，但需擦干净残留英文（如 `TO THE TOP`）并 OCR/目检确认。
- **表格批量翻译脚本的格式残留（《Running to the Top》踩坑）**：前缀规则（如 `100-metre windsprints every 200 metres by 6/10 times`→`每200米做100米风冲刺×`）再叠加通用 `by N times`→`×N次` 会生成 `××`；原书 `Relaxed striding 100 by`、`Repetitions 800 by` 省略 metres，只按通用规则会丢“米”；`and` 替换后的中文间会留下半角逗号。生成后必须 grep `××|\\d+ ×|[\\u4e00-\\u9fff],`，修脚本规则再重跑，不要只手改产物。
- **`max-height:100%` 导致分页阅读器等比缩小（《80/20 Running》二次踩坑）**：原书 CSS 常见 `div.w100{max-height:100%}`、`img.w100{width:100%;max-height:100%}`；连续表图挤在页面剩余高度不足时，会按高度上限等比缩小，即使图片本身同宽也没用。build 后运行 `scripts/fix_image_layout.py --epub <成品>` 追加覆盖：`div.w100{max-height:none;line-height:0}`、`div.w100 img.w100{width:100%;height:auto;max-height:none;display:block;page-break-inside:avoid}`，让表图始终满宽、自然分页；其他书类名可能不同（如《Running to the Top》是 `--class-name imgclr --container-class art`）。首次暴露问题的常是第二张图（如“121页第二张图变小”），实为高度钳制，不要只反复改图片像素。
- **满宽图片规则必须限定容器（《Running to the Top》版权页踩坑）**：若全书对所有 `img.<class>` 一律 `width:100%!important`，版权页正文里的 26×25 小 logo（`<p class="copypc"><img class="imgclr" .../>`）会被拉成整页宽，把后面机构与版权信息顶到页底。`fix_image_layout.py` 须用 `--container-class` 把规则限制在整页图容器内（如 `--class-name imgclr --container-class art`，生成 `div.art img.imgclr{width:100%!important;...}`），不要命中 `<p>` 内联小图；修复后回归附录表图和版权页。版权页与训练计划表的 HTML 表格错位另见第三节第6条。

### 4. 原书图片没有响应式约束与 HTML 表格通栏（《Practical Programming》踩坑）

- **现象**：原书 `stylesheet.css` 只有 `.image{width:auto;height:auto}`，1500px 宽的扫描/图表在窄屏或阅读器里会溢出；`table.kf` 没有 `width:100%`，长训练计划表列宽随内容漂移、行跨页断开。
- **处理**：build 后跑项目级 `fix_layout.py`，向 `stylesheet.css` 追加：
  - `img.image{max-width:100%;width:auto;height:auto;display:block;margin-left:auto;margin-right:auto}`（小 logo 仍按原尺寸居中，不会像 `width:100%!important` 那样拉大）；
  - `table.kf{width:100%;max-width:100%;margin:.8em 0;table-layout:auto}`、`td{padding:4px 6px;vertical-align:top}`、`tr{page-break-inside:avoid;break-inside:avoid}`。
- **验收**：解包后用 Edge headless 截图（900px 和窄屏各一次）检查图片不溢出、封面小 logo 不变形、训练计划表列对齐且行不被拆散；脚本幂等（重复运行先移除旧覆盖段），构建后顺序固定为 build → fix_layout → replace_images → QA。
- **配套书封面**：`image_edit` 重绘中文封面后要缩回原像素（1497×1937）保存 JPEG；图内坐标轴/阶段/作者名逐项核对，封面标题与正文书名、OPF `dc:title`、NCX `docTitle` 一致。

### 5. 回填与验收

- 把统一好的全部图片（中文重绘 + 原样复制的无字图）放 `epub_work/images/zh/`，重建顺序固定为：`build_epub.py` → `fix_image_layout.py --class-name <图片类> --container-class <容器类>`（若存在 `div.w100`/`img.w100` 高度限制）→ 项目版式后处理脚本（若有，如 `fix_page_layout.py` 修 `.tbl1` 版权页/训练表）→ `scripts/replace_images.py --epub <成品> --images epub_work/images/zh` → `qa_epub.py`。
- 逐文件 MD5 比对成品内图片与 `zh/`；Pillow 检查格式/尺寸（封面、书名页必须缩回原像素并保存 JPEG；跑步计划表检查是否全部统一为同一宽度）；重跑 QA 必须 PASS。
- **默认只交付 EPUB**：本地化图片留在 `epub_work/images/zh/` 作为工作资源即可，不再另存用户可见图片文件夹、不再打包图片 zip；只有用户明确要求单独图片包时才另存并压缩。回复正文不直接贴本地图片路径；若需展示预览，图片只能通过 `<RichMediaCard>`（每标签 ≤6 张，绝对路径需 JSON 转义），EPUB 走 `present_files`。
- 图片 `alt` 是无障碍属性，不伪造替代文本、不改结构；如需要可在问题记录说明未改。

### 6. 多张数字表图批量 OCR 覆写与网格线恢复（《丹尼尔斯经典跑步训练法》踩坑）

- **现象**：书中 20 张纯数字表图（第5—7章、附录）需要本地化标题、表头、表注和单位，但不能改动数字矩阵；逐张重绘成本高，让图像模型写数字容易出错。
- **处理**：脚本 `epub_work/localize_tables.py` 读取 RapidOCR 坐标（`ocr_tables.json`），只对标题、表头、`（续）`、表注和带单位的数据项绘制中文；标题居中按原字体大小重排，表头框宽度扣掉空隙避免压线。数据行灰白交替时先采样原底色再覆盖单位（`bg_near()`），不要一律白底。
- **网格线恢复**：覆写框外扩会吃掉 1—2px 表格横线/竖线，绘制完后用原图形态学长核（水平 ≥100px、垂直 ≥80px）提取网格掩模并回贴；**不要用 22px 短垂直核**，会把字母竖笔认成竖线、还原英文残影。OCR 常漏 `°F`/`°C` 之类小符号，逐张放大目检后补人工坐标框；表注版权行若被拆成两框，按同一基线合并。
- **漏网检查**：`extract_epub.py` 只抽文本块，版权页末尾的二维码调查图（如 `NewTitleNPS.jpg`）不会出现在 txt 里；渲染版权页截图可见整段英文。用 Pillow 保留左侧二维码，右侧重排中文调查说明；封面小字（如销量徽章）也要逐字核对，`image_edit` 可能多写逗号，必要时采样底色重画修正。

### 7. 图片容器是 `figure` 而不是 `div`（《丹尼尔斯经典跑步训练法》踩坑）

- **现象**：原书表图在 `<figure class="img-tab-*">` 内，图片类名 `.img1`，原 CSS 是 `width:100%; max-height:100%`；`fix_image_layout.py` 旧版只支持 `div` 容器，生成的规则不命中，分页阅读器仍把表图按页高等比缩小。
- **处理**：`fix_image_layout.py` 新增 `--container-selector <CSS选择器>`（优先于 `--container-class`），例如 `--class-name img1 --container-selector figure` 生成 `figure img.img1{width:100%!important;height:auto!important;max-height:none!important;display:block!important;page-break-inside:avoid}`。仍要限定容器，避免把正文行内图拉成满宽。
- **验收**：重建后解包确认样式含该规则；Edge headless 渲染附录表与跨页表，检查横竖线完整、表图占满栏宽。

### 7.1 曲线图与数据表覆盖的坐标保护（《力量训练基础》《力量训练计划》经验）

- **带刻度数字的曲线图不要轻易交给 `image_edit`**：中文标签可能很干净，但坐标刻度会被改错/重复。实测速度曲线图把横轴 `.80/.90` 改成重复的 `.70`，中文完全正确但图已失真。含数字坐标轴的图必须逐项核对刻度；优先用 Pillow 保留原图曲线与刻度、只覆盖文字。无数字轴的功率曲线/适应曲线可用 `image_edit`，生成后缩回原图像素并核对箭头、曲线与数字（本例 00367、00672 成功）。
- **`paint_bg()` 横向插值会被曲线/网格拉出条纹**：OCR 框边缘一旦碰到黑色曲线，左右插值会把曲线颜色横拉成整条黑带。白底曲线图改用平涂底（采样框边中位色），并手动收缩/覆盖 OCR 框避让曲线（本例 00434、00679、00227）；覆盖框不要跨过坐标轴、曲线或表格横线。
- **表头覆盖框会压掉下一行数字或表格横线**：OCR 表头框常比字高多出 2—3px，再统一 `pad=2` 会盖住首行数字顶部（00678 的“45”被削顶）或顶部横线（手写“硬拉”框从 y228 开始会吃掉 y228 横线）。做法：先用原图逐行统计暗像素找空白带，表头框 `y2` 收到数字首行之前，手工框起点避开横线；覆盖后放大检查数字、横线与列对齐。
- **重跑脚本会覆盖 `image_edit` 成品**：用 `image_edit` 单独生成的图要放在批量 Pillow 脚本主循环之外，或在主循环排除该文件名，避免下一次重跑把它改回 OCR 覆盖版。

### 8. 问卷与自打印表单类图片（《丹尼尔斯经典跑步训练法》二次补充）

- **用户口径**：第29页 Table2.1 压力表、第115页 Table16.9 最后12周马拉松训练计划，以及 Figure3.8 跑者档案问卷、Figure4.5 各类训练得分表、Figure9.2 恢复VDOT估算表，都属于“调查问卷／自打印表格”类，必须翻译成中文；它们不同于力量训练书里“手写＋曲线图”，也不等于普通照片/示意图，不能以“文字密集、版式复杂”为由保留原图。
- **做法**：用 Pillow 从白底重绘（`epub_work/localize_forms.py`），不要用图像模型写数字。数值表（Table2-1、Table16-9）先从原图检测横竖线坐标与行高，保留原有行数、列宽、交替底色和空栏；问卷/工作表（Figure3-8、4-5、9-2）按原文顺序排字段、题目、公式、算例，用真实横线画填空处，保留 A/B/C/D 字母、空栏和数学公式。中文字体用 `msyh.ttc/msyhbd.ttc`，输出 1.5 倍分辨率 JPEG。
- **排版**：表格行高固定时，按列宽自动换行并确保每行块高度不超出单元格；如果出现“M”单独掉到下一行，缩小 0.5px 字号或加宽文本栏。表单页面要让内容分布到接近整页高度，避免下半页大片空白；输出前逐张预览，核对所有题目、字段、数字、单位与表格线无遗漏，除保留代号与 `Human Kinetics` 等白名单外无英文句子。
- **文件被阅读器占用**：Windows 上 SumatraPDF 打开成品会锁住 EPUB，`replace_images.py` 的 `os.replace` 报 `PermissionError [WinError 5]` 并留下 `.epub.tmp`（已是完成品）。不要强杀用户阅读器；把 `.tmp` 复制为带“修订版”后缀的新 EPUB，校验 MD5 与 QA 后交付新文件，并在问题记录写明旧文件被占用。

### 9. 中文字体嵌入、NCX 修复、链接锚点与封面裁切（《汉森首马训练法》踩坑）

- **需求**：正文文字颜色保持原书；原书无字体，需选取风格相近的开源中文字体并保留区分度；检查英译中后页码链接是否仍指向正确内容；汉森系列三本所有含文字图片必须中文化并全部换算公制。
- **字体方案**：原书无 `font-family`，原 CSS 的 25 处颜色/底色声明一字不改，只在末尾追加 CSS。正文 `body` 用 Noto Serif SC（思源宋体，400/700），标题/栏目题/图注/目录/表格用 Noto Sans SC（思源黑体，400/700），选择器要针对原书实际使用的无 h 标签类名（Hansons 原书用 `.h2f/.h2fa/.h2cn/.h2ct/.h2pn/.h3/.h30/.h4/.h4a/.h40/.h5/.h50/.bmh/.bxc*/.bxh*/.bxhq*/.bxha/.tocp/.tocf*/.tocc/.tabcaption` 与 `table/th/td`）。可用 Edge headless 渲染 `Chapter01.html` 观察正文衬线、标题黑体、`.blue` 青蓝、灰底块和 3 处行内 `.bigm`。
- **字体子集获取**：本机 GitHub raw、jsDelivr TLS/连接失败，`fonts.google.com/download` 超时；`https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;700&text=<编码字符>` 可用。请求带全部 2031 个字符会使 URL 长 17.6KB 并返回 HTTP 400；应按码点排序后每 500 字一块请求，返回 `format('truetype')` 的 Google Fonts URL，逐个下载并自己生成 `@font-face`（同一 family/weight 多个子集必须给每个 face 写 `unicode-range`，否则浏览器只取一个子集导致缺字）。字体字符集 = translated 全部 txt 字符 + `toc_map.tsv` 中文标签 + glossary 中文 + 中文简介/封面文字 + ASCII 可打印字符 + 中文标点与 NBSP；本次漏了简介中的“勾斐洛誉”4 字和 NBSP，补入后重抓并验证 0 未覆盖。20 个 TTF 约 2.65MB，OPF manifest 逐项登记 `media-type="application/x-font-ttf"`。
- **页码链接/锚点验收**：原书 728 个 `<a href>`，删 4 个外链后成品 724 个；内部带片段 677（598 个 `page_` + 14 个 `fig` + 65 个其他锚点）、同文档片段 22、无片段本地链接 47；源/成品均 312 个 `page_*` 锚点且按文档分布完全一致，所有原 `id` 无丢失、断链 0。索引 610 个 `<a>`（其中 598 个页码链接）不能改页码或重编号，只翻译标签并保留 `href`；之前译文漏掉的 23 处内链/图表锚点补回后再构建。
- **原书 NCX XML 非法**：`toc.ncx` 中 5 个 Part 级 `navPoint` 提前自闭合，后面却多出 `</navPoint></navPoint>`（Hansons 原书文件如此）；`build_epub.py` 只做正则文本替换不会修。后处理用 30 个已翻译标签重建合法 NCX：`dtb:depth=2`，Part 包裹对应章（6→7–8、9→10–11、12→13–16、17→18–23、24→25–27），`docTitle/docAuthor` 中文，`ET.fromstring` 验证通过；这类原书结构错误写入问题记录。
- **封面裁切**：原书 `Cover.html` 不链接 CSS，只给 717×1075 原图 `style="height:100%"`；替换为 1254×1880 高分图后，Edge/WebKit 按固有宽度渲染，只显示左上角（800×1200 视口下右侧与底部都被裁掉）。后处理把 body 改成单图自适应 `max-width:100%;max-height:100vh;width:auto;height:auto;display:block;margin:0 auto`；重渲染确认完整。先用 `cover_clean.jpg` 去字底图 + Pillow 排中文书名/推荐语/作者；书名页保留 VeloPress 标志并把 Boulder, Colorado 译为“美国科罗拉多州博尔德”。
- **宽图 CSS**：Hansons 原书无 `max-height:100%`，但图片用 HTML `width="550"` 等固定像素；不要全局 `img{width:100%!important}`。只在 `p.imaget/p.image0/p.imageb` 下按 `img[width="550"/"500"/...]` 属性选择器对 width≥400 的图表/表格图设满宽，保留 width≤150 的动作线描图和作者照片原尺寸；Edge 渲染 `Chapter07-2.html` 核对连续计划表列线对齐。
- **OPF 全量本地化**：`dc:creator`=卢克·汉弗莱、凯斯·汉森、凯文·汉森；`dc:publisher`=VeloPress（维洛出版社）；`dc:type`=文本；`dc:format`=313页；`dc:rights`=版权所有，保留一切权利；`dc:description` 中文；guide 的 Cover/Copyright/Contents/Title Page→封面/版权页/目录/书名页。ElementTree 序列化前注册默认 OPF 命名空间与 `dc`。
- **渲染缓存小坑**：Edge headless 复用同一 `--user-data-dir` 时可能缓存旧 HTML，截图与旧图字节数相同；换 profile 目录或 URL 加 `?v=N` 再验证。

### 10. 同系列第二本《汉森马拉松训练法》的补充踩坑（2026-12-22）

- **含行内图标的段落会吞掉内部链接**：`build_epub.py` 的 `apply_block_text()` 在块内有 `<img>`（如 `common.jpg` 小图标）时，走 `imgs[-1].tail = strip_inline_markup(text)`，该段里的 `⟦a:Appendix03.html#app03⟧` 会被剥成纯文本。本书 Chapter08 两处“附录C”链接因此在成品中变成 0 个，而 `verify_final.py` 只报“内部链接 broken 0”并不会发现少链。**处理**：构建后逐文档比较源/成品 `<a href>` Counter，差集应当只包含有意删除的外链；发现内链缺失时，在项目后处理脚本里按上下文用精确替换回插 `<a href="...">…</a>`，并断言该文档链接数恢复（如 `s8.count('Appendix03.html#app03') == 2`），再重跑完整构建链。不要把“0 失效”当成“链接完整”。
- **Pillow 表格自动换行丢字**：`localize_appendix_b.py` 的 `wrap()` 遇到超长不可断 token（如 `400—800—1200—1600—1200—800`）时用 `tok[:1]` 保留首字符，导致附录计划表某周只剩“阶梯跑：4”。**处理**：不可断词先试整词，超宽时逐字符拆行，绝不截断；空间狭窄的数字阶梯可显式改成多行短串（`400/800/1200/1600/1200/800米`），重绘后对照原表逐周核对；同时检查换行后的重音/数字串是否被切坏。类似表格重绘后要比较原图与输出文本字符集合/长度，不能只靠目检缩略图。
- **无正文文档的 `<title>` 仍英文**：`toc_map.tsv` 默认键只有 `Hansons Marathon Method`，而本书原书 Cover/Halftitle/Title 的 `<title>` 是 `Hansons Marathon Method, 2nd edition`，build 查表失败。**处理**：后处理逐一校正 `Cover.html`/`Halftitle.html`/`Title.html` 的 `<title>` 为“封面/半书名页/书名页”并补 `lang="zh-CN"`；不要只依赖 toc_map。
- **Series glossary 继承与反哺**：第二本汉森书直接复制首马 `glossary.tsv` 后，先比对两本共有 328 个 `original` 的中文列差异（应为 0），再追加本书条目并清理 `forbidden`；清理后不得改动正确译名（如 `内收肌`、`股四头肌`、`力量训练课`、`田径运动`、`慢缩肌纤维`、`跟腱炎`）。跨书统一：机构 `Running USA` 统一为“美国跑步数据统计机构Running USA”，队名统一“汉森-布鲁克斯长跑队”，`Hasegawa` 统一“长谷川”；术语统一只改译名/用词，不动数字和结构。
- **NCX 的 Part 映射每本不同**：首马有 5 个 Part 节点，这本（第2版）原书 NCX 共 29 个节点、3 个 Part（a9→a10–a11，a12→a13–a15，a16→a17–a23），并含推广页 a29。build 后按实际文档列表重建为 28 个合法嵌套 `navPoint`、`dtb:depth=2`，删除 Back 与 `f0291-01.jpg` 的 manifest/spine；不要硬套上一本的节点编号。
- **字体覆盖要重算**：构建后发现 `Hasegawa→长谷川` 新增“川”字，旧字体覆盖漏字；现在统一用 4 个完整 Noto TTF 的 `getBestCmap()` 并集检查全部可见字符，uncovered 必须为 0；若确实缺可见字形，扩展字体或等价处理并同步译文。后期任何正文用字改动都可能引入新字，改完都必须重跑字体字符集统计。
- **封面/书名页小字与 logo 裁切**：`image_edit` 生成的中文封面为 PNG 字节，需转真 JPEG；半书名页/书名页 Pillow 重绘后检查“第2版”与“法”字不重叠，从原扫描图裁 VeloPress logo 要用像素包围盒（避免目测裁掉底部三角形），地点行移到 logo 下方；`Cover.html` 用 `max-width:100%;max-height:100vh;width:auto;height:auto` 自适应。原书 CSS 无 `height:auto` 时在追加样式里补 `img{height:auto;}`，避免窄屏按 HTML 固定 height 变形；不要全局 `img{width:100%!important}`。
- **图片验收**：本书原书 110 张图，删除促销页 `f0291-01.jpg` 后回填 109 张，`replace_images.py` 输出 `replaced images: 109` 且逐文件 MD5 一致；原书 109 张中如附录A/B 整页表、决策树、代谢图、表5.1 等所有含文字图都要中文化并换成公制，图下图例缩写（动热1/动热2、轻拉、柔拉、自重、抗阻）必须与图内一致；`localize_appendix_b.py` 的 `wrap()` 修复后要重跑 f0268/f0270/f0272/f0274 并复核第7周、第14周等密集格。纯照片/动作线描/装饰图保留原图。
- **最终链接验收基线**：本书原书 `<a href>` 1016 个（外链 5：版权页邮箱、velopress.com，Chapter01 runningusa.org，Chapter09 mysportscience，Chapter12 hansonscoachingservices）；成品删 5 个外链后应为 1011 个，且逐文档后 1011 个内链全部保留；304 个 `page_*` 锚点按文档分布一致、原 `id` 零丢失、带片段内链 997 个 0 broken。任何这组数值的变化都要解释来源。
- **按 `unicode-range` 拆分的多字体子集可能造成同一标题内个别字笔画粗细不一致**：用户反馈“精英计划训练日志示例”的“英计训”三字明显偏粗，映射后发现这三字恰好全部落在 `NotoSansSC-700-04.ttf` 一个子集，其余字分属 01/02/03；各子集 OS/2 字重与 PIL 墨迹厚度均正常，说明是部分阅读器对多子集 `@font-face` 的处理差异。处理：用 `fontTools.merge.Merger` 把每族每字重 5 个子集合并为 1 个完整 TTF（验证合并前后 cmap 并集一致，每文件 2075 字），`fonts.css` 改为 4 个无 `unicode-range` 的 `@font-face`，旧子集移入 `fonts/subsets/`；`verify_final.py` 改为用 `TTFont(fn).getBestCmap()` 分别校验 400/700 全覆盖。**后续书法/体育书如仍用 Google Fonts `text=` 拉取，不要按 500 字拆分成多个网页字体面；宁可合并为单文件（约 1.1—1.5 MB/面，共 4 面约 5.4 MB，EPUB 增量约 1.6 MB）。**
- **多类别书的字体层级**：纯文学书只有 h1/h2 + 正文，可只设一套；Hansons 这类书有章题/节题/图注/表注/图例编号/目录/索引/注释/表格多类别，不能照搬通用 `book.css` 的简单 h1/h2 方案，也不要改掉原书 class 体系与颜色。应保留原 CSS 前缀与 66 条颜色声明，在末尾分组指定：正文 `Noto Serif SC`；标题类（含易漏的 `.h2f/.h2pa`）、图注表注与图例编号（`.fig-caption*/.tab-caption/.tabg*/.key*/.tab1`）、目录 `.toc*`、`table/th/td`、注释/资料来源/索引 `.sou*/.copy*/.index*` 用 `Noto Sans SC`；数字对齐类加 `font-variant-numeric: tabular-nums`；只加 `img{height:auto}`，不要全局 `img{width:100%!important}`。

- **同系列前作也要同步字体与层级修订**：《汉森首马训练法》此前同样是 20 个 `unicode-range` 子集，且只做了基础黑体分组。系列第二本修字体时要把首马一并合并为 4 个 TTF（本例每个 2030 字；备份 `汉森首马训练法.旧字体版.epub` 与 `fonts.css.bak`，旧子集移入 `fonts/subsets/`），按该书实际 class 补分组：标题 `.h2f/.h2fa/.h2cn/.h2ct/.h2pn/.h3/.h30/.h4/.h4a/.h40/.h5/.h50/.bmh/.bxc*/.bxh*/.bxha/.bxcentert`；表注/目录/编号 `.tabcaption/.num/.num0/.tocp/.tocf*/.tocc/table/th/td`；注释/索引 `.copy*/.hang1/.index*`。不要直接复制另一本的 `.fig-caption` 等不存在的 selector，先统计各书实际 class。
- **改 CSS/字体后要做“锚点落块 + 链接序列”审计**：只查 `broken == 0` 不够。用 `audit_links_anchors.py <src.epub> <out.epub>` 比对：所有 `id` 所在块序号/标签/class、`page_*` 序列、内部 `(doc, href)` 顺序、页码链接的 href 与显示数字、spine 顺序。Hansons 第二本结果：304/304 页码锚点落块一致、1011 条内链顺序一致、800 个页码链接 href 与数字未变；首马结果：312/312 页码锚点落块一致、724 条内链顺序一致、598 个页码链接未变、0 断链。若 `id` 的 DOM 子索引变化但所在块序号、标签、class 相同，属于 build 重排空白/行内图标位置，不代表跳转内容变了。

### 11. 批量重做前作 EPUB 的字体层级、颜色保留与锚点内链（2026-12-22）

> 字体、层级、CSS 模板与锚点/链接的完整规范见 `references/font-and-typography.md`，本节只记录实践踩坑。

- **直接修补成品，不重译重建**：前作已有图片中文化、单位换算、表格重排等成果，重新 build 会破坏这些成果。做法：先备份为 `epub_work/build/backup/<书名>.旧字体版.epub`，再写 `epub_work/build/polish_*.py`；脚本开头先 `shutil.copy2(bak, OUT)` 恢复备份，再执行字体/CSS/锚点/链接补丁，保证可重跑且不叠加补丁。共享逻辑放 `epub_polish_lib.py`，各项目只保留自己的文档清单、class 映射与人工链接表。
- **4 个完整 TTF，不要 unicode-range 子集**：每本嵌入 `NotoSerifSC-Regular/Bold` 与 `NotoSansSC-Regular/Bold`，清除旧字体文件及 OPF 里的旧字体 manifest 项；`@font-face` 每族每字重一个文件，不写 `unicode-range`。正文/正文段落用 Noto Serif SC，标题/章题/节题/图注/表注/图例编号/目录/表格/索引/术语表/注释用 Noto Sans SC；只追加 `font-family`/`font-weight`/数字 `tabular-nums` 等字体规则，不覆盖原书 `color`/`background-color`，不设置 `body font-size`，标题与正文的字号继承原样式或阅读器设置。原有 CSS 体系（`stylesheet.css`、`page_styles.css`、`css/...`）保持不变，只在其末尾追加并在 OPF 登记字体。
- **颜色与字符覆盖审计**：比较源/成品 CSS 的 `color`/`background-color` 声明数量与取值集合（只统计原 CSS，追加字体规则不含颜色）；用 4 个 TTF 的 `getBestCmap()` 并集检查全部可见字符，缺字必须为 0。
- **唯一缺字的处理**：`Starting Strength` 译文含 `1⅛英寸`，U+215B 不在 master 字体子集中；将译文与成品同步改为等值 `1.125英寸`，并同步 `translated/*.txt`，否则 `qa_epub.py` 的块文本一致检查会失败。改任何可见文字都要同步译文源文件。
- **`align_blocks` 的代理陷阱**：不能退回用 `id(el)` 做映射；必须按 `node_path(el, root)` 的结构路径映射。调用 `node_path` 需要两个参数，`node_path(ob)` 会报 `missing root`；统一用 `node_path(ob, root)`。插入空锚点时保留已有 `li` 的 `attrib`，重写目录/索引时保留已有空锚点（如 `pg_v`/`pg_vi`），避免恢复后又丢失。
- **缺失空锚点与链接恢复**：先统计源文档的 `id` 与内部链接，再按块对齐在成品对应块插入空 `<a id="...">`（Daniels 恢复 317 个），目录逐 `li` 对齐（补回 2 条），正文按 `cn_label` 映射后包裹首个未链接标签（Daniels 恢复 193 条），索引逐 `li` 处理页码与交叉引用（Daniels 恢复 965 条页码链接 + 38 条 crossref）。若译文把同段重复图号合并成“图中/表中/如图所示”或把“第48页”与“图3.8”合写，块内已有同 href 链接时不强行重复挂链，记录为“同目标重复合并”，并保持 `broken == 0`。不要把“broken 0”当完整，要比较源/成品链接计数并解释每条差异。
- **URL 编码路径必须解码**：`Starting Strength` 文件名含 `%21` 对应 `!`；审计本地 href 时先 `urllib.parse.unquote(doc)` 再拼接目标路径，否则会假报大量 broken。`audit_links_anchors.py` 只统计 `page_` 前缀，使用 `pg_*` 的书显示 page anchors 0 属正常，需看 ids missing/broken 等字段。
- **既有版式重排导致块序号偏移**：RunningTop 有 23 个 ID、Starting 有 56 个 ID 的块序号与源不同，来自此前版权页/表格重排；不能只凭序号判定错位，要核对对应块的文本内容，确认锚点仍落在同一语义块。
- **外链清理不算内链回归**：前作此前按清理规则删过推广外链（Practical 2→0、Starting 19→1、MAF 20→1、Daniels 5→0），审计时把 internal 与 external 分开计数；内链必须源/成品一致，外链差异在问题记录说明。
- **六本成果**：80-20（ids 358/358，内链 17/17，断链 0）、Practical（164/164，164/164，0）、RunningTop（164/164，23/23，0）、Starting（234/234，306/306，0）、MAF（25/25，42/42，0）、Daniels（539/539，内链 1226 vs 1222 仅 4 条同目标重复合并，断链 0）。六本均 `qa_epub.py` QA PASS、颜色一致、可见字符缺 0、4 个 Noto TTF 嵌入；图片类纯封面/书名页（80-20 CoverImage/GlobalBackad，Practical/Starting/Daniels titlepage）原书无 CSS 链接，其余正文 XHTML 全部引用样式表。

### 12. 同系列第三本《汉森半程马拉松训练法》的字体覆盖与链接恢复（2026-12-22）

- **复用第二本 4 个 TTF 仍有 145 个可见字缺字**：第二本病程里合并出的 4 个“完整 TTF”字符集只有 2075 字（前 8 本并集为 2953 字），本书最终成品有 1911 个唯一字符，其中 145 字不在 cmap（如“串、丽、伞、伟、侈、俩、兑、冗、冻、凌…”）。虽然 CSS 没有 `unicode-range`，这些字仍会回退系统字体，阅读时局部笔画粗细与周围不一致。**处理**：`build_book_fonts.py` 从成品全部 XHTML/OPF/NCX 收集字符，经 `fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;700&text=` 每 450 字分块拉取，4 个面共 5 块，用 `fontTools.merge.Merger` 合并为 4 个单文件 TTF（cmap 1907；仅 4 个未使用的下标符 `₀₁₂₃` 不在成品中），覆盖检查 `uncovered == 0`。不要假设“前作完整字体”对新书也完整。
- **Windows 大小写不敏感但 ZIP 大小写敏感**：原书引用 `OEBPS/images/Cover.jpg`，`localize_front.py` 生成的是 `cover.jpg`；在 Windows 上 `Copy-Item cover.jpg Cover.jpg` 会报“Cannot overwrite with itself”，而 `replace_images.py` 按 basename 精确匹配会漏掉封面。先重命名到临时名再改回 `Cover.jpg`（`Rename-Item cover.jpg Cover_tmp.jpg; Rename-Item Cover_tmp.jpg Cover.jpg`），并把生成脚本里的文件名改为 `Cover.jpg`，最后 MD5 核对封面已替换。
- **build 丢内链和行内颜色 span 的恢复**：本书 `build_epub.py` 后内链从 110 掉到 43，且丢掉 26 个 `.back`（第7章编号徽标）、11 个 `.gray1`（各章导语首句）、12 个 `.small`（配速表标题小字）、3 个 `.color1`、11 个 `.color2`、14 个 `.small1`（目录 PART/章号）。`postprocess_epub.py` 按源/成品块一对一对齐：保留空 `id` 锚点，用 `term_for_href`（处理 `#T`、`#TA`、`#F`、`ChapterN.html`、`Appendix_A/B.html` 等）重建内部 `<a href>`；目录块按 `toc1`/`toc2` 重建 `color1/color2 + small1`；章首导语首句包 `span.gray1`；`Chapter3` 的 `h3b` 大数字后的组名包 `span.small`；`Chapter7` 的 `boxtitlea` 行首编号包 `span.back`；`Appendix_A` 的 h3 副标题也要回套 `Contents.html#rappa`（同一 href 两处都要保留）。最终 110 条内链顺序与源完全一致、`ids block-position changed 0`、`broken 0`。
- **封面 ID 的块级位置**：原书 `Cover.html` 的 `id="Cover"` 在 `<div>` 上（块序号 1），若改成 `<body id="Cover">`，`audit_links_anchors.py` 会报 `Cover (1,'div') -> (0,'body')` 虽仍 PASS。保持 `<body><div id="Cover">…</div></body>`，审计 `ids block-position changed` 为 0。
- **原书 NCX 非法重建**：本书原 `toc.ncx` 同样 XML 非法（Part 节点提前自闭合、多余闭合标签）；按实际 25 个节点重建合法嵌套（`dtb:depth=2`，Part I→8 包 9–10、Part II→11 包 12–14、Part III→15 包 16–21），其余顶层；`ET.fromstring` 验证通过、无英文标签。
- **删除促销页**：`Backmatter1.html`/`Backmatter2.html`（VeloPress 广告页）及 `f0285-01.jpg`/`f0286-01.jpg` 从 OPF manifest/spine 和 zip 删除；外部链接仅 2 条（版权页邮箱与网址）已清理，最终外链 0、内链 110 与源完全一致。
- **OPF 元数据/guide**：`dc:title` 汉森半程马拉松训练法、`dc:creator` 卢克·汉弗莱、`dc:publisher` VeloPress（维洛出版社）、`dc:type` 文本、`dc:format` 283页、`dc:rights` 版权所有，保留一切权利、`dc:description` 全中文；guide 封面/版权页/目录/正文；4 个字体条目 `application/x-font-ttf`。
- **图片**：本书 95 张原图，64 张含文字图片已本地化并回填（计划表 6、配速表 14、成绩等效表 2、附录 A/B 4、第8章营养表与列表等、第2章图表、前置页封面/半书名/书名/3 个 Part 页等）；保留 29 张无字动作线描/照片/box 图标及 2 张已删广告图。计划表全部英里→公里、min/mile→min/km、mph→km/h，`f0102-01` 去掉误加“表4.1”徽标，`f0211-01` 表头按正文校正；`loc_lib.py` 的 `TOKEN_RE` 加入英文冒号避免 `1:41:00` 在冒号处断行。
- **最终验收**：QA PASS（errors 0 / warnings 0 / XML 0），audit PASS（ids missing 0、ids block-position changed 0、内链 110/110 顺序一致、295/295 页码锚点按文档分布一致、broken 0、外链 0），可见字符 cmap uncovered 0，原 CSS 22 条颜色声明数量与取值一致，4 个 @font-face 无 `unicode-range`，27 个 XHTML 全部引用 stylesheet，图片 MD5 64/64 一致；Edge headless 截图核对正文/目录/表格/计划图/索引排版正常。

### 13. 第四本跑步书《更快路跑》（FRR）：低清表图改原生 HTML 表格、字体补齐与最终审计（2026-12-22）

- **低 PPI/密集数字表格不再死磕原图**：FRR 原书 136 篇译文、38 张章节表 + 4 张附录表 + 19 组训练计划共 80 张表格图片（含 5公里—半马各距离计划、配速/成绩表、附录配速表），全部改为中文原生 HTML `<table>`，原表格图片及引用清零。判断标准：表格含精确数字、列密字小、阅读器不能重排/搜索、原图 PPI 低或模糊——直接 OCR/按原表结构整理成数据脚本，而不是继续 Pillow 重绘或局部覆写。原图块替换为 `.table-block`，保留 `calibre_pb_*` 外层 ID 与表号锚点 `tX.Y`/`fX.Y`；表题 `.table-caption` + `.table-num`/`.table-title`，表体 `table.data-table` / `table.schedule-table` / `.appendix-table`，表注 `.table-note`；全部样式由合并后的 `book.css` 用 `em` 字号与 `tabular-nums` 控制，不写行内样式。生成器样例：`tools/table_data_chapter.py`、`table_data_appendix.py`、`schedule_data_1.py`–`schedule_data_6.py` → `anchor_map.json`（80 片段）。
- **数据里的 `<` 必须实体化**：表格数据若保留原始 `<76`、`<70%` 等写法，注入 XHTML 后 XML 解析直接报 `invalid token`（FRR `part0008_split_004.html`、`part0015_split_002.html` 实测）。生成阶段统一把单元格文本中的 `&`→`&amp;`、`<`→`&lt;`、`>`→`&gt;`，注入后先对全部 XHTML 跑 `ET.fromstring` 验证，再做后续审计。
- **注表后 QA 口径分开**：新增的 `td/th` 会被 `qa_epub.py` 计为大量 leaf block，最终成品不再适用旧块数/译文块对齐校验。必须先保留并验收注表前 `_pretables.epub`：`qa_epub.py` errors 0 / warnings 0 / XML 0；最终成品另跑专项审计：80 张 HTML 表格、旧表图引用/文件 0、原 ID 522/522 保留、内链 94 条 0 断链、全部正文 XHTML 仅引用 `book.css`、旧 CSS manifest 项清除、4 个 TTF manifest 齐全且缺字 0、唯一 `.project-colophon`。报告中不得把“最终成品通过旧 `qa_epub.py`”写成事实。
- **合并 `book.css` 的细节**：把原 `stylesheet.css` + `page_styles.css` + 新增 typography 合并时，`@charset "utf-8";` 只放文件最开头一次；追加段注释不要出现 `unicode-range` 字面串（验收脚本按全文命中会误报，改为 “single face per family/weight”）。所有正文 XHTML（含 `titlepage.xhtml`）都必须只引用合并后的 `book.css`；`titlepage.xhtml` 的 `<title>Cover</title>` 不会命中 `toc_map.tsv` 的 `Cover Page→封面` 键，后处理需单独改为“封面”、`lang="zh-CN"`、响应式 `<img class="cover-image">` 并链接 `book.css`。
- **复用前作 4 个完整 TTF 仍要重算 cmap**：FRR 复制汉森全马四 TTF 后成品仍有 318 个可见字符缺失，其中版权声明固定用字“译”导致 `add_colophon_badge.py` 直接报四个字体均缺“译”；连 `Hansons Marathon Method/epub_work/master_fonts/` 2953 字母版对 FRR 也缺 41 字。可靠做法：对最终成品全部可见字符（全部 XHTML/OPF/NCX、英文参考文献、封面/书名页标题、版权固定字串、ASCII 可打印）重算 `getBestCmap()`，把缺失字符（FRR 1 块 318 字）向 Google Fonts `text=` 拉取，用 `fontTools.merge.Merger([当前字体, 缺失块])` 逐个合并进 4 个 TTF，再验缺字 0。不要依赖 `--master-epub` 自动兜底。
- **OPF 属性前缀**：`build_epub.py` 用 ElementTree 重写 OPF 后，原 `opf:file-as`/`opf:role` 被序列化为无前缀的 `file-as`/`role`；后处理若再写 `opf:` 前缀而根节点未声明 `xmlns:opf` 会报 `unbound prefix`。以成品实际 OPF 为准沿用无前缀属性，改完 `ET.fromstring` 验证。
- **删除推广页的假失败**：先拼全部 XHTML 再断言“推广图不再被引用”时，待删 `part0027.html` 自身仍引用 `images/00184.jpeg` 会误报；验证资源引用时排除待删文档自身，再从 OPF manifest/spine 与 zip 同时移除 `part0027.html` 和 `images/00184.jpeg`。
- **参考文献统一排版**：`part0025.html` 的 `p.p13` 条目统一追加 `ref-entry` class（保留原 class 顺序与 id/链接），CSS 同时命中 `p.p13, p.ref-entry` 设宋体、`0.9em/1.55`、左对齐、悬挂缩进，`.ref-entry span{font-size:inherit}`；不改文字与链接，并写入项目 postprocess。
- **图2.1/图5.1 本地化**：含文字的流程条（图2.1）和带图例曲线图（图5.1）用参考图局部编辑/Pillow 只替换文字，保留曲线、刻度与箭头；生成图缩回原像素后回填，表图之外的普通图片仍按第 5 节分类处理。
- **排版/表格改动后的链接与锚点回归**：FRR 最终 ID 522/522 保留、94 条内部链接 0 断链；对任何注入 HTML 表格、换 CSS、换字体的操作，都要在最终成品上重查 `id` 集合/块位置、带片段内链顺序与断链、旧表图引用、表格数、字体 cmap、版权声明唯一性；若前作已有页码锚点（`page_*`/`pg_*`），仍按第 12 节口径逐文档比对，不要只验 `broken == 0`。
- **排版/表格改动后的链接与锚点回归**：FRR 最终 ID 522/522 保留、94 条内部链接 0 断链；对任何注入 HTML 表格、换 CSS、换字体的操作，都要在最终成品上重查 `id` 集合/块位置、带片段内链顺序与断链、旧表图引用、表格数、字体 cmap、版权声明唯一性；若前作已有页码锚点（`page_*`/`pg_*`），仍按第 12 节口径逐文档比对，不要只验 `broken == 0`。

### 14. 第三本《跑向巅峰》附录数据表 HTML 化（2026-12-22）

- **图片数与表格数不等**：`img010–img032` 共23张图，但 `img021–img032` 每张上下两张表，实际生成35张 `<table>`；审计断言要按35张表、35个表头，不要按23张表写死。
- **数据清洗与列回归**：体型/摄氧量表依据 `body_oxygen_clean_stage2.json`，分级表依据 `class_clean_stage1.json`；源图本身有排印/OCR错值（孤立错值与 img030/img032 等整段偏移），按同列等差梯度做稳健线性拟合审计（解析成秒，迭代剔除残差并目检源图），修正写入 `clean_class.py` 的 OVs/清洗 JSON，做到逐列单调、无异常跳变、HTML 逐格等于 JSON。保留原表合法的交替四舍五入差异（如 4/5秒交替），不要机械平滑所有小差异；真实三角截断/空白保留，并加“空白单元格为原表未列出的数据。”注释。
- **多时间格式**：`img025` 为“小时:分钟:秒”，`img032` 下表为“小时:分钟”，其余分级表为“分钟:秒”；在表注中明确，表头列龄、行级别 A–Z。
- **表格 CSS 分层**：`.table-block` 35 个，`.table-group-title` 只给“成绩分级表”一次；`.table-caption` 35 个；`table.appendix-table` 默认0.8em（体型表）、`.class-table` 0.68em、`.wide` 0.58em；首列标签用 `<br/>` 在“（单位）”前换行；表体内数字居中、行头 A–Z 加粗；表体/表注/标题均 Noto Sans SC 与 `tabular-nums`，不写行内 `style`。
- **验收口径**：备份 `backup_pre_htmltables/跑向巅峰.epub`；`audit_links_anchors.py` 对备份/成品比对 ids 0丢失、块位置0变化、内链23/23顺序一致、外链2/2、0断链；全XML 0失败；28/28 XHTML 仍引用 `OPS/styles/style.css`；旧 `img010–032` 文件与引用0；`.project-colophon` 唯一；完整4 TTF cmap缺字0；`mimetype` 首项 STORED。

---

## 六、工具脚本

| 脚本 | 作用 | 已知注意点 |
| --- | --- | --- |
| `extract_epub.py` | 按 spine 抽原文块、生成 manifest | 纯图片文档无 txt；编码统一 UTF-8 |
| `lint_translation.py` | 标记序列、拉丁残留、禁用译法、文风、**空格/占位符检查** | error 必须 0；warning 逐条复核；参考文献用 `--verbatim` 跳过；`allow_latin.txt` 支持注释但注释不生效 |
| `fix_typography.py` | 自动去中文与拉丁/数字间空格、`a)` 后空格 | 默认 dry-run；`--apply` 前自动备份；术语连写用 `--join "A B=AB"`；不要对英文文献文件跑 |
| `build_epub.py` | 用原书模板重建中文 EPUB | `--toc-map` 本地化 nav/NCX 并同步 XHTML `<head><title>`（纯图片文档按 toc_map 映射）；`--title` 改 OPF 书名；保留 `<a>/<b>/<i>` 包裹；改完要重跑 replace_images |
| `replace_images.py` | 把 `images/zh` 替换进成品 | 必须在 build 之后运行；按任意 `*/images/` 或 `*/image/` 路径匹配（兼容 `OEBPS/images/`、`OEBPS/image/`、`OPS/images/`），只替换 `.jpg/.jpeg/.png/.gif/.webp`；mimetype 保持首项 STORED |
| `fix_image_layout.py` | 向 CSS 追加表图满宽、不按页面高度缩放的覆盖规则 | build 后、replace_images 前运行；默认处理 `div.w100 img.w100`，可用 `--class-name` 与 `--container-class` 指定图片类名和容器类名（如 `--class-name imgclr --container-class art`），容器不是 `div` 时用 `--container-selector figure`（优先级更高）；规则只作用于容器内图片，避免误伤版权页小 logo；幂等，可重复运行 |
| `qa_epub.py` | 结构 QA：XML、标记、文本一致、引用、进度 | 进度<100% 不等于失败；看 `pending_docs` 是否计划内；已自动剥离 `.project-colophon` 后比对块数/文本 |
| `add_colophon_badge.py` | 在版权页空白区追加 `.project-colophon` 四行声明区（含 `powered_by-dsh.png`）并登记 OPF、必要时合并补齐字体缺字 | 幂等；版权页与目录/正文共用文档或后面紧跟带 `id` 的分页块时用 `--inline-para-contains` 内联追加，避免 block ordinal 位移；缺字传 `--master-epub`；图标素材 `scripts/assets/powered_by-dsh.png` |

- 改 skill 脚本后要实际跑一遍 lint/build/QA 回归，确认现有项目 0 error、QA PASS。
- `lint_translation.py` 曾经的白名单解析 bug（注释词条被当白名单）已修；单字母维生素等要显式登记。

---

## 七、交付与验收

最终交付前按顺序自检：

1. `lint_translation.py --translated epub_work/translated --glossary glossary.tsv --allow-file allow_latin.txt --manifest manifest.json --verbatim <文献文件>`：errors 0，warning 逐条确认。
2. 按最新译文重建：`build_epub.py ... --toc-map toc_map.tsv --title "<中文书名>"`。
3. 若有本地化图片：先 `fix_image_layout.py` 修表图高度限制（如原书用 `w100`，第三本书用 `--class-name imgclr --container-class art`，第四本用 `--class-name img1 --container-selector figure`），再跑项目版式后处理脚本并 `replace_images.py` 回填；核对 MD5，连续表图检查宽度与竖线坐标一致、阶段行无内部竖线；另渲染版权页与计划表检查列对齐、小图未被拉大。
4. `qa_epub.py` 必须 PASS（XML 解析失败 0、warnings 0、errors 0）；并在 build 后运行 `add_colophon_badge.py` 加入/确认唯一 `.project-colophon`，再重跑 QA 与 `audit_links_anchors.py <加声明前备份> <成品>`（`ids missing=0`、`ids block-position changed=0`、`broken=0`、链接顺序与页码锚点不变）。
5. 对成品可见文本做逐块正则抽查：`[\u4e00-\u9fff] +[A-Za-z0-9%]|[A-Za-z0-9%] +[\u4e00-\u9fff]` 应为 0（英文文献除外；要按 `leaf_blocks` 逐块查，不能把整页 `itertext()` 拼接后查，否则块与块之间会产生 790 条假阳性）；`\[[\u4e00-\u9fff]+\]` 应为 0；书名、目录、nav、NCX、OPF 一致；再用正则扫英制残留。
6. 只保留最新成品文件，删除旧版 build 与临时抽取文件（`_all.txt` 等）。
7. 用 `present_files` 交付 EPUB；默认不单独交付图片文件夹或图片 zip，只有用户明确要求时追加。回复中列明改动处数、保留项、lint/QA 结果；交付后最终回复不要重复附已交付文件的路径或链接。

---

## 十一、TEU 实测补充（2026-12-22）

1. **注表后审计基线**：`qa_epub.py` 用 `_pretables.epub`；链接/ID/锚点审计用注表后的 `_tables.epub` 对比最终成品。拿 `_pretables.epub` 直接跑 `audit_links_anchors.py` 会因 `td/th` 增加 leaf block 让 136 个 ID 的 block ordinal 变化、6 篇锚点 path 不同而 FAIL，属口径差异不是回归。
2. **日历/计划表图的 image_edit 复核清单**：月份表头逐列核对、日期/周次是否错行、标题是否被裁切、每格训练安排是否保留；发现月份错写（如全写成“一月至六月”）立即在 prompt 中指定六列严格顺序重做。
3. **密集标注海拔图**：注释要求水平清晰，不让模型重绘坐标数字；生成后逐张检查地名、图例、注释有无乱码/截断；小字竖排地名若糊但可辨可接受，严重乱码再重做。
4. **EPUB 体积异常排查（RRR 实测）**：按扩展名统计 `file_size` 与 `compress_size`，单张抽 `PIL.Image` 看尺寸、dpi、quantization（量化表首项全为 1 即接近 100 品质 JPEG）。RRR 174.7MB 中 271 张 JPEG 占 188.2MB 未压缩/174.5MB 压缩（99%），全为 300dpi RGB 顺序 JPEG、平均 694KB/张，文本仅 0.25MB；ZIP 对 JPEG 几乎无压缩率（~0.99），所以体积由原书高分辨率插图包决定，与字数/页数无关。

---

## 十二、RRR（Running Rewired）补充（2026-12-22）

- **译文漏行内标记导致批量丢交叉引用内链**：RRR build 后内部链接 1028→840，27 篇文档丢 188 条（练习页动作名链接到单动作页、正文“第N章/表8.1/图9.1”等）。恢复脚本 `restore_links_rrr.py` 按 `block_list` 块序号对齐源/成品，读取源 `<a href>` 标签，经 `glossary.tsv` 与章/表/图/练习编号规则映射中文串，再用 `wrap_first_unlinked_label` 包裹译文首次出现；恢复 188 条、unresolved 0，最终内链 1028/1028 顺序一致、0 断链。每本 build 后都必须用 `audit_links_anchors.py 原书 成品` 对比内链数，不能只看 broken=0。
- **参考文献 class 未混排时不要新增 `ref-entry`**：`audit_links_anchors.py` 的块签名包含 class；RRR 80 条本已统一 `p.ref`，追加 `ref-entry` 会导致 5 条假性 `ids block-position changed`。改为 CSS 写 `p.ref, p.ref-entry` 并使用原 class，最终审计 block-position changed 0。
- **封面只汉化时的范围验收**：除 `OEBPS/images/cover.jpg` 与新增 `powered_by-dsh.png` 外，源/成品所有图片逐字节比对必须一致（RRR 271 张）；正文/目录/版权标题仍须全中文化，纯图片页只改 `<title>`/`lang` 与响应式样式，不改图中英文。
- **体积大排查复核**：RRR 成品 178,447,844 字节（170.2 MiB），图片压缩后 174,150,235 字节占 97.6%；271 张原图未重压，其中 30 张 ≥1MB、169 张 ≥500KB。原书高分辨率 300dpi RGB JPEG 是体积根因，非文本/翻译/字体导致。

---

## 十三、全库 HTML 表格版式统一复查（2026-12-23）

> 触发：AFR（跑者解剖学）与 RRR（重塑跑步计划）修复 HTML 表格列宽/边框错位/跨页拆开后，用户要求“查一下其他书有没有类似问题，一起改，然后更新 skill”。本节记录 14 本成品全库巡检结果与可复用修法，脚本位于 `Running Rewired/epub_work/`（`audit_all_tables.py`、`fix_other_books_tables.py`、`reuse_table_block_scroll.py`、`audit_fixed_books.py`、`verify_render_fixed.py`、`measure_epub_tables.py`）。

### 1. 巡检结论（只改真正有问题的 5 本）

- **需修 5 本**：
  - `汉森半程马拉松训练法.epub`：12 张 `table.pace-table` 为 `table-layout:fixed` 但无 `<colgroup>`；列数有 2/3/6 列三种（7 张 3 列、5 张 2 列、1 张 6 列），逐表按 maxcols 补 `colgroup`（`w50/w50`、`w34/w33/w33`、`w17×4+w16×2`）。
  - `跑步的科学.epub`：`fiber-table.fast-table` 固定布局无 colgroup，首列宽度写在 `td.rownum{width:2em}`（tbody 行，fixed 布局忽略），实测首列变成 50%（172.8/172.8px）；`compare-table` 靠首行 th 的 16% 生效；15 张 `plan-table` 固定布局 8 列等宽无 colgroup。补 colgroup：plan-table `7×w115 + w195`（=100%）、fast-table `w8/w92`、compare-table `w20/w40/w40`；同时加 `thead` 重复、`tr{break-inside:avoid}`。另发现原 Calibre CSS `img.calibre24{width:372px;height:171px}`、`img.calibre90{width:448px;height:289px}` 无响应式约束，且图片位于 `p.msonormal2`（`text-indent:0.5in`）：仅加 `img{max-width:100%;height:auto}` 后 body 仍 389px > 360px（图片 335px 宽从 x=61 开始）；给“仅含 `<img>`、无文字”的 `<p>` 批量加 `.image-para`（14 文件 43 段），CSS `p.image-para{text-indent:0;text-align:center}` 后 360/320px 页面溢出归零。
  - `更快路跑：从5公里到半程马拉松.epub`：① 8 个文件 158 处单元格文本是字面 `&lt;br/&gt;`（显示成 `<br/>`），改为真正 `<br/>` 标签；② 43 张 `schedule-table` 固定布局无 colgroup，补 `<colgroup><col class="w19"/>` + 其余 auto（w19 与原先 4.8em≈65.5px 对齐）；③ 3 张 13 列 `data-table appendix-table` 有 `white-space:nowrap` 且 auto 布局，实测宽 570px 超出 347px 页面；把这 3 张表的 `table-block` 加 `table-scroll cols-13`，CSS `min-width:620px`，横向滚动。
  - `超级马拉松训练精要.epub`：`grade-table` 15 列实测每列仅 22.4px、`plan-template` 13 列每列 25.5px（月份头折成两行），列内文字被挤碎；给这两个 `table-block` 加 `table-scroll`，CSS `grade-table min-width:620px`、`plan-template min-width:560px`；其余 13 张表为 auto 布局，仅补 `thead`/`tr` 跨页规则。
  - `跑向巅峰.epub`：35 张 `appendix-table` 固定布局且 11–18 列全 `nowrap`，`th:first-child` 的 `4.4em/4.8em/2.8em` 只给首列宽度，其余等分；360px 以下出现大量单元格溢出（11 列 header “16-19”、13/14 列 “70以上”/“1:11:20”、16/18 列成绩值），且页面横向溢出。给 35 张表补 `colgroup`（首列改由 CSS `col:first-child{width:...em}` 控制），`table-block` 加 `table-scroll cols-N` 并按列数设 min-width：11–12=420px、13=540px、14=620px、16–18=600px；360px 时 580px 对 14 列仍差 2px（1:11:20 需 43px），320px 必须 620px。121 张 `table.tbl1`（120 张 `sched` + 1 张 `credit`）补 colgroup（23/77、28/72），原 `td.left1` 的 `5.2em/6.4em` 删除。**未动 `tbl1.sched` 的逐格 `border-bottom`**：这些表两列且有 `rowspan` 合并星期格，改成 `tr` 边框会切断合并格内部；逐格横线在两列同行是齐的，不是 RRR 的三列错位问题。
- **复核无需改**：`80-20跑步法`（97 张 schedule-table 已有 colgroup，Table-General 30 张 auto 全网格）、`跑者解剖学`（已修）、`重塑跑步计划`（已修；仅 4 张数据表 + 15 张 chap 布局表）、`力量训练基础`（3 张 auto 全网格）、`丹尼尔斯经典跑步训练法`（47 张 auto 表格）、`力量训练计划`（117 张 auto `table.kf`，已有 `tr{break-inside:avoid}`）、`MAF训练法`/`汉森首马训练法`/`汉森马拉松训练法`（0 张 HTML 表，表为图片）。
- **共同坑**：`table-layout:fixed` 不读 tbody 单元格宽度；列宽必须来自 `<colgroup><col>` 或首行 th/td，且不要假设同 class 表格列数一致。`white-space:nowrap` + `width:100%` 在窄屏不会收缩，浏览器让表格超过容器并让文字溢出格线；≥11 列宽表需要按列数计算 min-width 放进现有 `.table-block` 的横向滚动容器。

### 2. 超宽表横向滚动为何复用 `.table-block` 而不新增 div

- 最初给表格外包 `<div class="table-scroll">`，TEU 的 `audit_links_anchors.py` 立即 FAIL：`ids block-position changed: 12`、`page anchors docs with sequence/path differences: 1`，原因是新增块元素让后续 `p`/`div` 的块序号/路径整体 +1；FRR 也报 1 处 `calibre_pb_3` 位移。
- 改成给现有 `<div class="table-block"...>` 追加 `table-scroll cols-N` 类并移除新 div：TEU 恢复 `ids block-position changed` 只余 2 条 class 变化（`table-block` → `table-block table-scroll`，序号 8/29 不变）、page anchors 0 差异、内链顺序一致、AUDIT PASS；RttT 35 个 table-block 的 class 变化未报 block-position changed（ID 挂在其他元素或块号不变）；FRR 变为 3 条 class 变化，位置一致。
- CSS 仍用直接子选择器，caption/表注留在同一 `.table-block` 内不受影响：`.table-scroll{width:100%;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}`、`.table-scroll > table.appendix-table{min-width:620px}`、`.table-scroll.cols-14 > table{min-width:620px}`。
- 结论：**任何包一层 div/wrapper 的改动都会影响依赖块序号的审计，优先复用已有容器 class；确需新增时改完必须跑链接锚点审计。**

### 3. 不靠肉眼：Edge headless 实测列宽/溢出

- 脚本 `measure_epub_tables.py`：解压 EPUB 到临时目录，在目标 XHTML 的 `</head>` 前注入 `<style>html{width:360px!important;max-width:360px!important;}body{max-width:100%!important;}</style>`、`</body>` 前注入测量 JS，输出每张 `table` 的 `cols`/`rows`/`tw`/`sw`/`firstRowWidths`、每个 `td/th` 的 `scrollWidth>clientWidth+1` 溢出明细、`.table-scroll` 的 `clientWidth/scrollWidth`、`bodyCW/bodySW`。
- Edge 无头窗口 `--window-size=360,800` 实测最小视口约 489–500px（`documentElement.clientWidth=489`），所以必须用根元素 CSS `width:360px` 约束内容宽度；`body.clientWidth` 会包含 body 内边距差异（如 TEU bodyCW=304、bodySW=320 是 8px padding×2，不是溢出），判断页面横向溢出应看 `bodySW <= 根宽度` 或 `bodySW - bodyCW <= padding`，不能直接拿 `bodySW-bodyCW` 当溢出。
- 复测结果（360/320px）：5 本书所有被测页 `bad=0`（无单元格溢出）；汉森半马 12 表、SciRun 2 fiber+15 plan 表、TEU 2 宽表、FRR 4 附录表+3 代表 schedule 表、RttT 35 附录+26 schedule 表+1 credit 全部 `overflowCount=0` 且 `bodySW<=宽度`。
- 长宽表 PDF 分页实测：RttT `chapter022.html`（35 张附录表，含 56 行 12/16 列）Edge `--print-to-pdf` 共 27 页，首张 body-table 末行 `76.0` 存在，说明挂在 `.table-block` 上的 `overflow-x:auto` 不妨碍垂直分页；FRR 33 行附录表 PDF 中末行 `2:38:14` 存在。

### 4. 最终审计命令与结果（5 本改后均 PASS）

- `audit_links_anchors.py <pre_tablelayoutfix备份> <修复成品>`：
  - 汉森半马：docs 27/27，ids missing 0、block-position changed 0，内链 1414/1414 顺序一致，page anchors 295/295，页码链接 1304/1304，broken 0，AUDIT PASS。
  - 跑步的科学：docs 64/64，ids missing 0、changed 0，内链 102/102，broken 0，AUDIT PASS。
  - FRR：docs 186/186，ids missing 0，block-position changed 3（仅 3 个 table-block 追加 class，序号不变），内链 94/94，broken 0，AUDIT PASS。
  - TEU：docs 27/27，ids missing 0，block-position changed 2（仅 2 个 table-block 追加 class，序号不变），内链 945/945（外链 3/3 保留），page anchors 351/351 顺序一致，页码链接 682/682，broken 0，AUDIT PASS。
  - 跑向巅峰：docs 28/28，ids missing 0、changed 0，内链 23/23（外链 2/2），broken 0，AUDIT PASS。
- 自写 `audit_fixed_books.py`：5 本 zip `testzip()` 通过、mimetype 首项 STORED、全部 XHTML/OPF/NCX XML 0 失败、除目标 XHTML/CSS 外 0 个二进制文件变化、ID 零丢失、表格文本零差异（FRR 比对前剥掉 `<br/>` 字面串）、target 表 `colgroup` 无缺失且列数等于 maxcols、FRR 转义 br 残留 0、CSS 花括号平衡且 `table-layout-fix` 标记各 1 个。
- 备份位置：各项目 `epub_work/build/backup/<书名>_pre_tablelayoutfix_20261223.epub`，可回滚。

---

许可证：本文档采用 [CC BY-SA 4.0](../../../LICENSES/CC-BY-SA-4.0.txt)；代码使用 GPL-3.0-or-later，详见仓库根目录 LICENSE.md。
