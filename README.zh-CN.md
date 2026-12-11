<div align="center">

# Stand Out

**给 Claude Code 和 Codex 用的职场竞争力 skill：在顶尖候选人池里突出，而不只是够上 JD。**

按你的年限和目标定一条市场标准线，从每个项目里挖出难点和你本人的份额，<br>
写出中英两版简历，盲评通过之前不出 PDF。

[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757)](#安装)
[![Codex skill](https://img.shields.io/badge/Codex-skill-black)](#安装)
[![Python](https://img.shields.io/badge/python-3.11%2B%20stdlib-3776ab?logo=python&logoColor=white)](skills/stand-out/scripts/so.py)
[![Typst](https://img.shields.io/badge/PDF-typst-239dad)](skills/stand-out/assets/typst/resume.typ)
[![Skill language](https://img.shields.io/badge/skill%20text-Chinese-lightgrey)](skills/stand-out/SKILL.md)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-blue)](#许可证)

[English](README.md) · 简体中文

[快速开始](#快速开始) · [用法](#用法) · [盲评](#盲评) · [原理](#原理)

</div>

<br>

> **演示还没录。** 下面是按 skill 的步骤写的示意对话，候选人是虚构的，不是真实会话的截取。

```text
你     /stand-out 按这个岗位更新简历：高级后端工程师，支付平台。
       5 年以上，分布式系统，负责稳定性和值班工具。
agent  这次会产出经盲评把关的中英两版简历。
       需要你：两个核心项目各做一轮深挖，然后确认形象。大约 4 轮。
       标准线还是版本 0，先用公开的职级框架和目标 JD 校准……
agent  深挖「账务迁移」项目（5 个问题）：
       1. 当时难在哪？例："不能停机，3 个服务写同一张表"
       ……
agent  提交记录显示迁移代码主体在一位同事名下，你说是你全部做的。
       哪些是你设计的、你写的、你推动的？
你     双写方案是我设计的，对账任务是我写的，切换是她写的。
agent  已对照标准线 v1 写好形象，请确认。
你     没问题。
agent  盲评：3 位评审给 5 份去标识的简历排序（你的 + 4 份合成候选人）。
       目标公司类型下三位都把你排进前一半；技术面试官把"p99 延迟降低 40%"标为撑不住
       → 已用项目卡里的答案补上并改写。
       草稿 PDF：build/…zh.pdf、build/…en.pdf（各 1 页，搜得到关键词）。要定稿吗？
```

## 目录

- [为什么需要 Stand Out](#为什么需要-stand-out)
- [快速开始](#快速开始)
- [安装](#安装)
- [用法](#用法)
- [盲评](#盲评)
- [原理](#原理)
- [隐私](#隐私)
- [参与开发](#参与开发)
- [许可证](#许可证)

## 为什么需要 Stand Out

你照着 JD 改了简历，读起来没毛病，但就是不突出。JD 只是最低线；强的候选人写的是难点、判断和本人份额，证据经得起面试官连追三问。而且写简历的人评不了自己的简历。

| 问题 | Stand Out 怎么做 |
| --- | --- |
| 瞄着 JD 写，而 JD 只是底线 | 按你的年限和目标建市场标准线（`market/bar.md`）：每个维度写及格线和顶尖线，来源是公开的职级框架、同行的公开资料和目标 JD |
| 条目读起来像职责清单 | 每个核心项目单独一轮访谈，问难点、比过的方案、取舍、本人份额和结果；写成项目卡，附面试追问的答案要点 |
| 写了撑不住的话 | 简历每一句都引用一条事实（`ev = ["E12"]`）或你在本次对话里亲口说的话；本人份额和提交作者核对；无法核实的数字不写 |
| 想写的超出了做过的 | 不拔高也不删掉：告诉你哪段已有工作能对应上、缺什么数据去哪里拿、接下来做什么能补上；差距写进 `positioning.md` |
| 评不了自己的简历 | 三个评审 agent 把它和标准线上的合成候选人放在一起盲评排序；在目标公司类型下通过之前不出 PDF |
| 招聘方搜不到你 | 为 LinkedIn、GitHub、猎聘、Boss 直聘、脉脉生成资料文案，同一个标签、同一个代表作放在最前，并做关键词自检；PDF 检查文字层能否被搜到 |

它不发帖、不代投递，不登录或修改任何平台资料，不做面试辅导（项目卡里的追问答案可以给你自己准备用），也从不编造或夸大经历。

## 快速开始

```bash
git clone https://github.com/xiatiandeairen/stand-out.git
mkdir -p ~/.claude/skills
ln -s "$PWD/stand-out/skills/stand-out" ~/.claude/skills/stand-out
brew install typst        # 出 PDF 用；其他系统见 https://github.com/typst/typst
```

然后在 Claude Code 里：

```text
/stand-out 旧简历在 <路径>，目标是大厂高级后端岗。
```

第一次运行时它会按模板建好数据目录，然后告诉你这次会产出什么、要你提供什么、大概要几轮。

## 安装

### 环境要求

- Python 3.11 或更高（辅助脚本用 `tomllib` 读 TOML）和 git。只用标准库。
- [Typst](https://github.com/typst/typst) 排版 PDF（可用 `STAND_OUT_TYPST` 指定路径）。默认模板用 macOS 自带的 Helvetica Neue 和 PingFang SC；想换版式或字体，在数据目录放一份自己的 `resume/template.typ`。
- 能派子 agent 的 agent，用来跑三个盲评评审。
- 可选：`gh`，你只说"最近做了些东西"时用来列出最近的工作。

skill 的指令用中文写，市场框架按三类公司：国内大厂 AI 团队、AI 原生 / 创业公司、海外大厂。

### Claude Code

```bash
ln -s /path/to/stand-out/skills/stand-out ~/.claude/skills/stand-out
```

### Codex

```bash
mkdir -p ~/.agents/skills
ln -s /path/to/stand-out/skills/stand-out ~/.agents/skills/stand-out
```

两边都关掉了隐式调用（`SKILL.md` 里 `disable-model-invocation: true`，`agents/openai.yaml` 里 `allow_implicit_invocation: false`）：只有你主动调用时才会运行。

## 用法

只有一个入口 `/stand-out`，后面直接说你要做什么：

| 你说（例子） | 会发生什么 |
| --- | --- |
| `/stand-out 按这个岗位更新简历：<JD>` | 走完下面的出简历流程，最后给草稿 PDF；定稿时把 JD 一起存档 |
| `/stand-out 我离这个岗位差什么：<JD>` | 对照标准线和 JD 给出你的位置、差距和补法，写进 `positioning.md` |
| `/stand-out 我的命令行工具发了 v1.0，现在 120 star` | 记成一条新事实，问要不要补进项目卡，给出简历和平台资料的升级前后对比；你同意才改 |
| `/stand-out 我们来深挖 <项目> 这个项目` | 一轮 4～6 个问题，每个附一个例子说明要多具体；写出或更新项目卡 |
| `/stand-out 帮我更新各平台的个人资料` | 每个平台的标题、简介和技能关键词写进 `profiles/<平台>.md`，每条带引用，并列出各自命中和缺失的目标关键词 |
| `/stand-out 最近做了些东西，帮我记一下` | 列出最近的提交（`git log`、`gh`）让你挑，不拿提交标题拼凑成果 |
| `/stand-out 我现在 6 年经验了，目标换成海外 Staff，帮我重新校准` | 标准线升一个版本，重新生成合成候选人 |

### 出简历流程

每次出简历都按顺序走完，前一步没做完不进下一步。

1. **标准线**：新建的、或你的年限和目标变了，就校准 `market/bar.md`；合成候选人落后于标准线时重新生成。
2. **深挖**：每个核心项目都有你确认过的项目卡，卡里的本人份额和提交证据一致，或差异已经和你确认。
3. **形象**：`positioning.md` 写出你在标准线上的位置、三类公司各一句"你凭什么"、差距和补法；你确认。
4. **写作**：按你的写作画像（`style.md`）改写 `resume.zh.toml` 和 `resume.en.toml`；没有空的 `ev`；对照简历标准 R1～R11 自查。
5. **盲评**：在目标公司类型下通过（见下文）；不通过就回到第 2 或第 4 步，不出 PDF。
6. **排版**：`so.py render zh|en`，再读回 PDF：文字层里没有康熙部首字，页数符合级别，搜得到目标关键词。
7. **确认和定稿**：你同意后把定稿渲染到 `final/`；投递版把 JD 原文存进 `applications/<日期-公司岗位>/jd.md`。
8. **保存**：把数据目录在本地提交。

简历标准（关键内容在第一页、结果 + 数字 + 做法、写判断不写职责、用 JD 的关键词但不照搬原句等）在 [`references/standards.md`](skills/stand-out/references/standards.md)，每条都写了来源，或标为假设。

### 数据放在哪里

全部在本地：`$XDG_DATA_HOME/stand-out/`（默认 `~/.local/share/stand-out/`，可用 `STAND_OUT_DATA` 改）。这是一个 git 仓库，改动在本地提交，从不推送。`so.py init` 建目录，已有的文件一律保留。

| 路径 | 存什么 |
| --- | --- |
| `facts.md` | 唯一可信来源：编号事实（`## E12 · 日期 · 标题`），写角色、结果、出处和能否公开 |
| `positioning.md` | 一句话标签、3 根支柱、代表作、目标关键词、三类公司各一句"你凭什么"、对照标准线的位置、差距和补法 |
| `style.md` | 你的写作画像，从默认版复制，按你的反馈修改 |
| `market/bar.md`、`jds.md`、`peers.md` | 市场标准线（带版本）、校准用的 JD、5～10 位同行的公开资料（写出处和读取日期） |
| `market/bench/*.toml` | 4～5 份标准线上的合成候选人，盲评用 |
| `projects/<项目>.md` | 深挖得到的项目卡 |
| `resume/resume.zh.toml`、`resume.en.toml` | 简历源文件；改这里，不改 PDF |
| `reviews/`、`profiles/`、`applications/` | 盲评结果、平台资料文案、每次投递的 JD |
| `build/`、`final/` | 草稿 PDF 和评审包（不提交）；定稿 PDF（提交） |

## 盲评

写的人不评自己。`so.py blind --target <目标>` 把你的简历和合成候选人转成同一格式的纯文本，去掉姓名、联系方式和合成标记，把简历 `blind_mask` 里列出的、能认出你的名字换成像真的化名，再打乱成 A、B、C……。对照表单独存放，评审看不到它，也看不到对话。

| 评审 | 看什么 | 给出 |
| --- | --- | --- |
| 顶尖 HR | 30 秒初筛前三分之一，再找红旗：职责清单、无法解释的形容词、份额不清 | 每类公司一个排序，每份一句理由和红旗 |
| 技术面试官 | 每份挑 3 条最亮的连追三问：怎么做到的、为什么这么选、你本人做了什么；简历本身推断不出的标出来 | 每类公司一个排序和撑不住的句子 |
| 招聘经理 | 对照标准线定级：及格线、两者之间、顶尖线 | 每类公司一个排序，定级和依据 |

- **通过线**：三位在目标公司类型下都把你排进前一半，技术面试官没有把你的任何一句标为撑不住。另外两类公司的排名不卡交付，原因写进 `positioning.md`。
- **撑不住的句子**：用项目卡里的答案补上改写，卡里也没有就回到深挖。
- **失效检查**：每位评审猜哪份是真人。普遍猜中时这次盲评作废，把合成候选人写得同样具体后重评。
- **两个版本二选一**：单轮排名会摆动，所以用 `--versus <另一版>.toml` 只放两份；三位里至少两位选新版才换。

## 原理

```mermaid
flowchart LR
    U["/stand-out ..."] --> A["agent 判断<br/>标准线、访谈问题、<br/>措辞、评审结果怎么用"]
    A <--> S["so.py<br/>status · render · blind · save"]
    S <--> D[("本地数据目录<br/>git 仓")]
    A --> R["3 个盲评<br/>子 agent"]
    S -- "去标识的评审包" --> R
```

- 所有判断由 agent 做；`so.py` 只提供事实和能力：`status`（事实条数、还没被引用的事实、简历是否过期、标准线和合成候选人的版本）、`render`、`blind`、`save`。
- `so.py` 每个命令输出一个 JSON 对象。退出码：`0` 成功，`1` 失败（带 `error`），`2` 用法错误。

## 隐私

- 所有产出只写在数据目录里，不往别处复制或移动文件。定稿 PDF 要不要复制出去由你决定。
- 只在你同意的范围内读你的工作仓库或文档。写进数据目录的只有简历层面的概括；内部数字、内部名称、代码和文档原文要你确认能公开才写，并记在那条事实里。
- 同行资料来自公开页面，写出处和读取日期；不登录 LinkedIn 搜人。
- `so.py` 不发网络请求。agent 在校准标准线或写平台资料时，会上网读公开资料（职级框架、同行主页、平台帮助页）。

## 参与开发

```bash
python3 -m unittest discover -s tests     # so.py 的行为测试，在临时目录里跑；没装 typst 时跳过 PDF 测试
```

[`evals/run.py`](evals/run.py) 检查 skill 的行为：把某个版本的 `SKILL.md` 注入 agent 会话，用 `evals/fixtures/sample/` 里的样例数据逐轮跑 [`evals/scenarios.json`](evals/scenarios.json) 里的场景。改 skill 时，改前跑 `HEAD`、改后跑 `work`，对比两份结果。

## 许可证

可任选 [Apache License, Version 2.0](LICENSE-APACHE) 或 [MIT license](LICENSE-MIT)。
