#!/usr/bin/env python3
"""stand-out 的事实与能力层：数据目录、引用统计、出 PDF、盲评包、保存。判断由 agent 做，这里只给事实。

数据目录默认 $XDG_DATA_HOME/stand-out（未设时 ~/.local/share/stand-out），环境变量 STAND_OUT_DATA 覆盖。
只读写数据目录；成品要不要复制到别处由用户自己决定。只用 Python 标准库；出 PDF 需要 typst（STAND_OUT_TYPST 可指定路径）。
每个子命令输出一个 JSON 对象；退出码 0 成功，1 失败（有 error），2 用法错误。

init [--remote URL]          建数据目录、模板文件、默认写作画像和 git 仓；已有文件一律保留；--remote 设置 origin
status                       事实条数、各处还没引用的事实、stale（事实或形象比简历新）、
                             bar_version 和 bench_outdated（合成候选人落后于标准线）、最新定稿
render zh|en [--final --name 描述]
                             typst 把 resume/resume.<lang>.toml 排成 PDF；数据目录有 resume/template.typ 就用它
                             不带 --final：写到 <数据>/build/（不进 git）
                             带 --final：写到 <数据>/final/YYYY-MM-DD_简历_<描述>_<lang>.pdf（进 git）
                             输出 pages、kangxi（文字层里变成康熙部首的字，非空就要换字体）、photo、template
blind [--target X] [--lang zh|en] [--versus 另一版.toml]
                             把简历和 market/bench/*.toml 转成同一格式的纯文本，去掉姓名、联系方式和合成标记，
                             打乱成 A、B、C… 写进评审包 build/blind/<X>/；对照表写到 build/blind-keys/<X>.json
                             带 --versus：只放当前版和另一版两份，用来比较两个版本（不混入合成候选人）
                             简历顶层 blind_mask 里的词（如开源项目名）换成化名：写成表 { 真名 = "化名" } 用给定化名；写成列表用 项目1、项目2…（占位符本身可能暴露真人，优先用表）
save -m MESSAGE              git 提交并推送；推送失败保留本地提交，下次一起推
                             MESSAGE 用 Conventional Commits（如 docs(facts): add E12 agent-quay v0.3），
                             全局 commit-msg hook 会拦空泛的 subject，被拦时 error 里有原因，改写后重试

引用写法：事实在 facts.md 里以 "## E12 · 日期 · 标题" 开头；TOML 里用 ev = ["E12"]（任意层级），
Markdown 里用 <!-- E12, E3 -->。标准线版本写在 market/bar.md 里一行 "版本：N"，合成候选人写 bar_version = N。"""
import argparse, datetime, json, os, random, re, shutil, string, subprocess, sys, tomllib, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
TEMPLATES = SKILL / "assets" / "data"
DEFAULT_TEMPLATE = SKILL / "assets" / "typst" / "resume.typ"
DEFAULT_STYLE = SKILL / "references" / "style.md"
XDG_DATA = os.environ.get("XDG_DATA_HOME") or "~/.local/share"
DATA = Path(os.path.expanduser(os.environ.get("STAND_OUT_DATA") or f"{XDG_DATA}/stand-out"))
EV_HEAD = re.compile(r"^##\s+(E\d+)\s*·\s*([^·\n]*?)\s*·\s*(.+?)\s*$", re.M)
REF_MD = re.compile(r"<!--\s*((?:E\d+[\s,]*)+)-->")
BAR_VER = re.compile(r"版本[:：]\s*(\d+)")


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(code)


def today():
    return os.environ.get("STAND_OUT_TODAY") or datetime.date.today().isoformat()


def git(*a, timeout=60):
    return subprocess.run(["git", "-C", str(DATA), *a], capture_output=True, text=True, timeout=timeout)


def load_toml(p):
    with open(p, "rb") as f:
        return tomllib.load(f)


def cmd_init(a):
    created, kept = [], []
    pairs = [(src, src.relative_to(TEMPLATES)) for src in sorted(TEMPLATES.rglob("*")) if src.is_file()]
    pairs.append((DEFAULT_STYLE, Path("style.md")))
    for src, rel in pairs:
        dst = DATA / rel
        if dst.exists():
            kept.append(str(rel))
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            created.append(str(rel))
    if not (DATA / ".git").exists():
        git("init", "-q")
    if a.remote:
        has = git("remote").stdout.split()
        git("remote", "set-url" if "origin" in has else "add", "origin", a.remote)
    out({"ok": True, "data": str(DATA), "created": created, "kept": kept,
         "remote": git("remote", "get-url", "origin").stdout.strip() or None})


def toml_refs(node, ids):
    if isinstance(node, dict):
        for k, v in node.items():
            if k.endswith("ev") and isinstance(v, list):
                ids.update(x for x in v if isinstance(x, str) and re.fullmatch(r"E\d+", x))
            else:
                toml_refs(v, ids)
    elif isinstance(node, list):
        for v in node:
            toml_refs(v, ids)
    return ids


def refs_in(paths):
    ids = set()
    for p in paths:
        if not p.exists():
            continue
        if p.suffix == ".toml":
            try:
                toml_refs(load_toml(p), ids)
            except tomllib.TOMLDecodeError:
                pass
        else:
            for m in REF_MD.findall(p.read_text(errors="ignore")):
                ids.update(re.findall(r"E\d+", m))
    return ids


def bar_version():
    bar = DATA / "market" / "bar.md"
    m = BAR_VER.search(bar.read_text()) if bar.exists() else None
    return int(m.group(1)) if m else None


def cmd_status(a):
    if not DATA.exists():
        out({"ok": False, "error": "数据目录不存在，先运行 init", "data": str(DATA)}, 1)
    facts = DATA / "facts.md"
    evidence = [{"id": i, "date": d, "title": t} for i, d, t in EV_HEAD.findall(facts.read_text() if facts.exists() else "")]
    resumes = sorted((DATA / "resume").glob("resume.*.toml"))
    groups = {"resume": resumes, "positioning": [DATA / "positioning.md"],
              "profiles": sorted((DATA / "profiles").glob("*.md"))}
    refs = {k: refs_in(v) for k, v in groups.items()}
    allref = set().union(*refs.values(), refs_in(sorted((DATA / "projects").glob("*.md"))))
    unref = {k: [e for e in evidence if e["id"] not in refs[k]] for k in groups}
    unref["anywhere"] = [e for e in evidence if e["id"] not in allref]
    oldest_resume = min((p.stat().st_mtime for p in resumes), default=None)
    newer = [p.name for p in (facts, DATA / "positioning.md") if p.exists() and oldest_resume is not None
             and p.stat().st_mtime > oldest_resume]
    bv = bar_version()
    bench, outdated = sorted((DATA / "market" / "bench").glob("*.toml")), []
    for b in bench:
        try:
            v = load_toml(b).get("bar_version")
        except tomllib.TOMLDecodeError:
            v = None
        if bv is not None and (v is None or v < bv):
            outdated.append(b.name)
    final = DATA / "final"
    pdfs = sorted(final.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True) if final.exists() else []
    out({"ok": True, "data": str(DATA), "today": today(), "evidence": len(evidence), "unreferenced": unref,
         "stale": {"resume": bool(newer), "newer_than_resume": newer},
         "bar_version": bv, "bench": [b.name for b in bench], "bench_outdated": outdated,
         "projects": sorted(p.stem for p in (DATA / "projects").glob("*.md")),
         "latest_final": str(pdfs[0]) if pdfs else None,
         "unsaved_changes": bool(git("status", "--porcelain").stdout.strip())})


def pdf_facts(pdf):
    """页数，和文字层里被映射成康熙部首（U+2E80–2FDF）的字符：这些字招聘系统按关键词搜不到。"""
    b = pdf.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page(?!s)", b))
    bad = set()
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", b, re.S):
        try:
            s = zlib.decompress(m.group(1)).decode("latin1")
        except Exception:
            continue
        if "beginbfchar" not in s and "beginbfrange" not in s:
            continue
        for dst in re.findall(r"<[0-9A-Fa-f]+>\s*<([0-9A-Fa-f]+)>", s):
            for i in range(0, len(dst) - 3, 4):
                u = int(dst[i:i + 4], 16)
                if 0x2E80 <= u <= 0x2FDF:
                    bad.add(chr(u))
    return {"pages": pages, "kangxi": "".join(sorted(bad))}


def find_typst():
    env = os.environ.get("STAND_OUT_TYPST")
    if env:
        return env if Path(env).exists() else None
    return shutil.which("typst")


def cmd_render(a):
    src = DATA / "resume" / f"resume.{a.lang}.toml"
    if not src.exists():
        out({"ok": False, "error": "源文件不存在", "source": str(src)}, 1)
    if a.final and not a.name:
        out({"ok": False, "error": "--final 需要 --name"}, 2)
    typst = find_typst()
    if not typst:
        out({"ok": False, "error": "找不到 typst：macOS 运行 brew install typst，其他系统见 https://github.com/typst/typst"}, 1)
    try:
        d = load_toml(src)
    except tomllib.TOMLDecodeError as e:
        out({"ok": False, "error": f"TOML 解析失败：{e}", "source": str(src)}, 1)
    photo = (DATA / "resume" / d["photo"]) if d.get("photo") else None
    if photo is not None and not photo.exists():
        out({"ok": False, "error": "照片不存在", "photo": str(photo)}, 1)
    custom = DATA / "resume" / "template.typ"
    template = custom if custom.exists() else DEFAULT_TEMPLATE
    pdf = DATA / "final" / f"{today()}_简历_{a.name}_{a.lang}.pdf" if a.final else DATA / "build" / f"resume.{a.lang}.pdf"
    pdf.parent.mkdir(parents=True, exist_ok=True)
    cmd = [typst, "compile", "--root", "/", "--input", f"data={src.resolve()}",
           "--input", f"photo={photo.resolve() if photo else ''}", str(template), str(pdf)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode or not pdf.exists():
        out({"ok": False, "error": "typst 编译失败", "stderr": r.stderr[-3000:], "template": str(template)}, 1)
    out({"ok": True, "pdf": str(pdf), "source": str(src), "template": str(template), "photo": bool(photo),
         "final": bool(a.final), **pdf_facts(pdf)})


def flatten(d):
    """简历 TOML → 纯文本。不含姓名、联系方式、照片和任何元信息。"""
    lines = [d.get("tagline", ""), "", d.get("summary", "")]
    for sec in d.get("sections", []):
        lines += ["", f"## {sec.get('title', '')}"]
        for e in sec.get("entries", []):
            head = " · ".join(x for x in (e.get("title"), e.get("date")) if x)
            lines += ["", head] + ([e["sub"]] if e.get("sub") else [])
            lines += [f"- {b['text'] if isinstance(b, dict) else b}" for b in e.get("bullets", [])]
        lines += [f"{l.get('label', '')}：{l.get('text', '')}" for l in sec.get("lines", [])]
    return "\n".join(lines).strip() + "\n"


def secrets_of(d):
    """能认出人的字符串：姓名、邮箱、电话、个人链接。城市这类联系信息不算，否则会把正文里的"北京邮电大学"替换坏。"""
    contacts = [c.get("text", "") if isinstance(c, dict) else str(c) for c in d.get("contacts", [])]
    ident = [c for c in contacts if "@" in c or re.search(r"https?://|github\.com|linkedin\.com", c, re.I)
             or len(re.sub(r"\D", "", c)) >= 7]
    return [v for v in [d.get("name", "")] + ident if v and len(v) >= 2]


def cmd_blind(a):
    target = a.target or "通用"
    user = DATA / "resume" / f"resume.{a.lang}.toml"
    if a.versus:
        others = [Path(a.versus).expanduser()]
        if not others[0].exists():
            out({"ok": False, "error": "--versus 指向的文件不存在", "versus": str(others[0])}, 1)
    else:
        others = sorted((DATA / "market" / "bench").glob("*.toml"))
    if not user.exists() or not others:
        out({"ok": False, "error": "需要简历 TOML 和至少一份 market/bench/*.toml（或 --versus 另一个版本）", "resume": str(user)}, 1)
    docs, secrets = [], []
    for p in [user, *others]:
        try:
            d = load_toml(p)
        except tomllib.TOMLDecodeError as e:
            out({"ok": False, "error": f"TOML 解析失败：{p.name}：{e}"}, 1)
        secrets += secrets_of(d)
        name = (str(p.relative_to(DATA)) if p == user else
                f"versus:{p.name}" if a.versus else str(p.relative_to(DATA / "market")))
        docs.append((name, flatten(d)))
    for s in sorted(set(secrets), key=len, reverse=True):
        docs = [(n, t.replace(s, "[候选人]")) for n, t in docs]
    masks = load_toml(user).get("blind_mask", [])
    pairs = sorted(masks.items() if isinstance(masks, dict) else
                   [(m, f"项目{i}") for i, m in enumerate(masks, 1)], key=lambda kv: len(kv[0]), reverse=True)
    for m, alias in pairs:
        docs = [(n, t.replace(m, alias)) for n, t in docs]
    docs = [(n, t.replace("合成", "")) for n, t in docs]
    leaks = [s for s in secrets if any(s in t for _, t in docs)]
    if leaks:
        out({"ok": False, "error": "去标识后仍有姓名或联系方式", "leaks": leaks}, 1)
    random.shuffle(docs)
    pack = DATA / "build" / "blind" / target
    if pack.exists():
        shutil.rmtree(pack)
    pack.mkdir(parents=True)
    key = {}
    for letter, (name, text) in zip(string.ascii_uppercase, docs):
        (pack / f"{letter}.txt").write_text(text)
        key[letter] = name
    kp = DATA / "build" / "blind-keys" / f"{target}.json"
    kp.parent.mkdir(parents=True, exist_ok=True)
    kp.write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    out({"ok": True, "pack": str(pack), "key": str(kp), "count": len(docs)})


def cmd_save(a):
    if not (DATA / ".git").exists():
        out({"ok": False, "error": "数据目录不是 git 仓库，先运行 init（已有文件会保留）", "data": str(DATA)}, 1)
    git("add", "-A")
    committed = False
    if git("status", "--porcelain").stdout.strip():
        r = git("commit", "-q", "-m", a.message)
        if r.returncode:
            out({"ok": False, "error": r.stderr.strip()}, 1)
        committed = True
    if not git("remote").stdout.strip():
        push = "no-remote"
    else:
        try:
            push = "ok" if git("push", "-u", "origin", "HEAD", timeout=120).returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            push = "failed"
    ahead = git("rev-list", "--count", "@{u}..HEAD").stdout.strip() if push != "no-remote" else None
    out({"ok": True, "committed": committed, "push": push, "unpushed_commits": int(ahead) if ahead and ahead.isdigit() else None})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    i = s.add_parser("init"); i.add_argument("--remote"); i.set_defaults(f=cmd_init)
    s.add_parser("status").set_defaults(f=cmd_status)
    r = s.add_parser("render"); r.add_argument("lang", choices=["zh", "en"]); r.add_argument("--final", action="store_true")
    r.add_argument("--name"); r.set_defaults(f=cmd_render)
    b = s.add_parser("blind"); b.add_argument("--target"); b.add_argument("--lang", choices=["zh", "en"], default="zh")
    b.add_argument("--versus", help="另一个版本的简历 TOML：只放当前版和它两份，做两版对比评审")
    b.set_defaults(f=cmd_blind)
    v = s.add_parser("save"); v.add_argument("-m", "--message", required=True); v.set_defaults(f=cmd_save)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
