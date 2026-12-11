# stand-out

给 Claude Code 和 Codex 用的职场竞争力 skill（`skills/stand-out/`）：对照市场标准线深挖项目、写中英简历、盲评把关后出 PDF；判断由 agent 做，`scripts/so.py` 提供事实、排版、盲评包和保存。权威文档：[skills/stand-out/SKILL.md](skills/stand-out/SKILL.md)（skill 本身）、[references/standards.md](skills/stand-out/references/standards.md)（简历标准和来源）；介绍和安装见 [README.md](README.md)。

## 完成标准

`python3 -m unittest discover -s tests` 全绿才算完成。没装 typst 时 PDF 用例会跳过；改了 `render` 或 typst 模板，要在装了 typst 的机器上跑到这些用例。

## 硬约束

- `so.py` 只读写数据目录（由 `test_A1_2_nothing_outside_data`、`test_A7_1_zh_with_photo_searchable` 兜底）。
- 判断由 agent 做，`so.py` 只给事实和能力（status、render、blind、save）（无检查）。
- 数据目录只在本地提交，不推送（由 `test_A7_3_save_commits_locally` 兜底）。
- `so.py` 只用 Python 3.11+ 标准库，不发网络请求（无检查）。
- `so.py` 每个子命令输出一个 JSON 对象，退出码 0 成功、1 失败（带 `error`）、2 用法错误；字段或退出码变了，同时改 SKILL.md 的「so.py 输出要点」（退出码 1 由 `test_A9_1_reports_install_hint` 兜底；其余无检查）。
- 盲评包里认不出真人、也看不出谁是合成的：去掉姓名、邮箱、电话、个人链接和合成标记，`blind_mask` 里的词换成化名，地点保留，对照表不进评审包（由 `tests/test_so.py` 的 `test_A2_*` 兜底）。
- `references/standards.md` 每条标准写来源，或标为假设（无检查）。
- 隐式调用两处都关：SKILL.md 的 `disable-model-invocation: true`、`agents/openai.yaml` 的 `allow_implicit_invocation: false`（无检查）。

## 先问人

- 改 `skills/stand-out/` 的文字：改前跑 `python3 evals/run.py <新输出目录> HEAD --only <场景id,...>`，改后跑同样的命令把 `HEAD` 换成 `work`，至少挑相关的场景，按 `evals/scenarios.json` 每条的 `expect` 对照两份回复，对照结果交用户确认。
- 改数据格式：`facts.md` 的事实标题（`## E12 · 日期 · 标题`）、引用写法（`ev = ["E12"]`、`<!-- E12 -->`）、`market/bar.md` 的 `版本：N` 和合成候选人的 `bar_version`、简历 TOML 字段、`assets/data/` 的目录布局。

## 做什么读什么

| 任务 | 读 |
| --- | --- |
| 改出简历流程、入口情形、护栏 | `skills/stand-out/SKILL.md` |
| 改标准线和合成候选人怎么写 | `references/bar-guide.md` |
| 改项目深挖访谈 | `references/interview.md` |
| 改盲评评审、通过线、两版对比 | `references/reviewer.md` |
| 改简历标准 | `references/standards.md` |
| 改默认写作画像 | `references/style.md` |
| 改 PDF 版式 | `assets/typst/resume.typ` |
| 改 `so.py` 子命令或字段 | `python3 skills/stand-out/scripts/so.py --help`、`tests/test_so.py` |
| 改新数据目录的模板 | `assets/data/` |
| 加或改评测场景 | `evals/run.py` 开头的说明、`evals/scenarios.json`、`evals/fixtures/sample/` |

## 坑

- 改去标识（`so.py blind`、bar-guide 对合成候选人的要求）：去多了留下编辑痕迹（"北京邮电大学"变成"[候选人]邮电大学"），去少了或占位符像涂黑（"项目1"），评审都会认出真人；改后跑 `test_A2_*`，真实盲评按 reviewer.md 的失效检查看评审能否猜中真人。
- 改 `assets/data/` 或 `references/style.md`：`so.py init` 只复制缺的文件，已有数据目录拿不到新版本。
- 换字体或 typst 模板：中文字可能在 PDF 文字层变成康熙部首，招聘系统搜不到；看 `render` 输出的 `kangxi` 为空。
- 评测复用同一个输出目录：`run.py` 见到已有的 `turn<N>.md` 就跳过那一轮，改过的 skill 不会重跑；每次跑用新的输出目录。
