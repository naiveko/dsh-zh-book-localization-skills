# DSH 中文图书翻译与本地化技能集

面向 [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) 的**中文图书翻译与出版本地化**技能与成品共享仓库：把长书翻译做成可验证的工程——译名有据、结构可核、审校闭环、成品可复现。

本仓库包含可复用的 Agent Skills、通用脚本，以及 12 本已验收的《罗马帝国衰亡史》中文 EPUB 成品。

## 包含的内容

| 路径 | 内容 | 核心能力 |
|---|---|---|
| [`skills/decline-and-fall-translation/`](skills/decline-and-fall-translation/SKILL.md) | 《罗马帝国衰亡史》六卷专用翻译与本地化技能 | 六卷统一译名；现代通行译名版与传统官方译名版；结构标记、段落号、脚注星号校验；独立审校、定点修订、复验；文风与拉丁残留 `lint`；中文 EPUB 构建与回填验收流程 |
| [`skills/run-books-translation/`](skills/run-books-translation/SKILL.md) | 非虚构长书的中文重译与 EPUB 本地化技能 | 原文分段；专业术语与禁用错译；现代汉语长句重译；保留原书版式、目录、注释、表格和图表的 EPUB 重建；字体嵌入、图表本地化、版式修复；链接/锚点、段落映射与成品验收 |
| [`books/`](books/README.md) | **12 本中文成品 EPUB** | 《罗马帝国衰亡史》第 1—6 卷，每卷有「现代通行译名版」与「传统官方译名版」；全部为项目最终验收版本，逐本附 SHA-256 |

> 说明：本仓库是技能方法、通用工具与已验收成品的开放共享集合。`decline-and-fall-translation` 项目专用的权威译名表、逐段译文、分卷构建与 QA 脚本属于该项目资料，不在本仓库内；因此仅凭本仓库不能从零重建这 12 本 EPUB。成品本身可直接下载阅读。

## 为什么是“中文翻译 + 本地化”

- **翻译**不是逐词替换：要回到英文母本核对事实、因果、数量、指代与语气，再用准确、流畅的现代简体汉语重写。
- **本地化**不止是换语言：还包括统一译名、中文长句与段落节奏、标题与层级排版、脚注星号、字体字形覆盖、EPUB 目录与链接、阅读器兼容和双版本交付。
- **图书成品**与**代码工具**是不同的创作类型，因此本仓库采用分开的许可证：代码 copyleft，译文与文档开放共享。

## 许可协议

| 内容 | 许可证 |
|---|---|
| [`scripts/`](skills/) 下的软件源代码 | **GPL-3.0-or-later**（GNU General Public License v3.0 or later） |
| 12 本 EPUB 中的中文译文、整理、编辑与原创排版 | **CC BY-SA 4.0**（Creative Commons Attribution-ShareAlike 4.0 International） |
| `README.md`、`docs/`、`SKILL.md`、`references/` 等文字作品 | **CC BY-SA 4.0** |
| 第三方字体、图片、徽章、商标及公版英文原作 | **不纳入本项目授权，遵循其原始条款** |

- 许可总览见 [`LICENSE.md`](LICENSE.md)。
- GPL 全文：[`LICENSES/GPL-3.0-or-later.txt`](LICENSES/GPL-3.0-or-later.txt)。
- CC BY-SA 全文：[`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt)。

GitHub 建库时无法用一个模板表达这种混合授权，所以仓库以许可总览加各目录声明的方式标注；请不要把本仓库整体误认为单一 MIT 或单一 CC 许可。

## 仓库结构

```text
.
├─ README.md
├─ LICENSE.md                    # 混合许可总览
├─ LICENSES/
│  ├─ GPL-3.0-or-later.txt
│  └─ CC-BY-SA-4.0.txt
├─ books/
│  ├─ README.md                  # 12 本成品目录、版本与授权说明
│  ├─ SHA256SUMS.txt
│  └─ 罗马帝国衰亡史_第N卷_{现代通行译名版,传统官方译名版}.epub
├─ docs/
│  └─ SPEC.md                    # Skill 目录结构与提交规范
└─ skills/
   ├─ decline-and-fall-translation/
   │  ├─ SKILL.md
   │  ├─ references/style-and-terminology.md
   │  ├─ scripts/lint_translation.py
   │  ├─ scripts/prepare_volume.py
   │  └─ requirements.txt
   └─ run-books-translation/
      ├─ SKILL.md
      ├─ references/             # 文风、版式、字体、术语与易错点
      ├─ scripts/                # 提取、构建、排版修复、QA、链接审计
      ├─ scripts/assets/powered_by-dsh.png
      └─ requirements.txt
```

## 快速开始

```bash
git clone https://github.com/naiveko/dsh-zh-book-localization-skills.git
cd dsh-zh-book-localization-skills
```

脚本使用 Python 3；按需安装依赖：

```bash
python -m pip install -r skills/decline-and-fall-translation/requirements.txt
python -m pip install -r skills/run-books-translation/requirements.txt
```

在 DeepSeek Harness 中启用所需技能后，先阅读对应的 `SKILL.md`。各脚本也可单独运行，查看参数：

```bash
python skills/decline-and-fall-translation/scripts/lint_translation.py --help
python skills/decline-and-fall-translation/scripts/prepare_volume.py --help
```

对自有项目数据运行《罗马帝国衰亡史》译文 `lint` 示例：

```bash
export GIBBON_ROOT="/path/to/your/project/root"   # PowerShell: $env:GIBBON_ROOT = '<项目资料根目录>'
python skills/decline-and-fall-translation/scripts/lint_translation.py \
  --translated "$GIBBON_ROOT/项目工作区/epub_work/vol3/translated" \
  --glossary "$GIBBON_ROOT/项目工作区/glossary.tsv"
```

## 方法原则

- **结构先于文采。** 标题、段落编号、脚注锚点和空行必须与母本一致，再谈句子是否漂亮。先保证不丢段、不并段、不错位。
- **译名有唯一来源。** 同一原名、人物或制度在不同章节、不同卷次必须对得上；派生视图由权威表生成，不靠手工复制。
- **重译优于补字。** 不靠添加空话把字符比凑高；事实、因果、数量、指代和语域错误要通过回读母本修正。
- **独立审校形成闭环。** 初译、审校、修订、复验分别记录；审校逐段对照母本，不接受只凭语感的泛泛建议。
- **自动检查只是第一道门。** `lint`、结构校验、EPUB QA、链接审计、回填检查提供证据，启发式告警仍要人工判定。
- **可复现交付。** 输出文件、构建流程、检查结果与哈希可追溯；验收不通过不宣布完成。

## 适合谁

- 长期、分卷、多人或多 Agent 协作的中文翻译项目；
- 需要锁定专名、保留原书章节结构、重建 EPUB 的图书或技术文档项目；
- 想把“初译—审校—修订—复验—交付”落到脚本与验收记录上的译者、编辑和开发者；
- 愿意按 `SKILL.md` 与 `references/` 逐步执行、并接受质量门槛的人。

## 不适合谁

- 只想一键替代整本书翻译、不准备读规范和检查结果的人；
- 需要获取受版权保护的原文、扫描件或未经许可的第三方译本的人；
- 期望工具能自动解决全部事实错误、歧义和创造性取舍的人。

本仓库提供方法与工具链，不保证自动翻译质量，也不替代使用者的语言判断和对第三方内容的使用授权。

## 参与贡献与安全边界

欢迎提 Issue 和 Pull Request。改动前请先读 [`docs/SPEC.md`](docs/SPEC.md)：

- 新技能放在 `skills/<skill-name>/`，并更新本 README 的索引；
- 文档与脚本分工清楚，脚本不写死本机路径；
- 提交前运行对应检查，并在说明中提供可复现的证据；
- 不提交密钥、cookie、账号凭据、个人信息、临时缓存、未经授权的原书或第三方译文全文；
- 提交贡献即表示你同意以对应的项目许可证（代码 GPL-3.0-or-later，文字与译文 CC BY-SA 4.0）提供该贡献。

---

[Powered by DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)
