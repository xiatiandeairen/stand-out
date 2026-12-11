"""so.py 的长期回归用例：每条对应用例清单里的内层编号。"""
import json, os, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path

SO = Path(__file__).resolve().parents[1] / "skills/stand-out/scripts/so.py"
TYPST = shutil.which("typst")

RESUME = '''lang = "zh"
name = "王小明"
tagline = "iOS 基础架构工程师"
tagline_ev = ["E1"]
summary = "王小明做过 IM。"
contacts = [{ text = "wang@example.com", link = "mailto:wang@example.com" }, { text = "138 0000 0000" }]
photo = "photo.png"

[[sections]]
title = "工作经历"
[[sections.entries]]
title = "某公司 · 工程师"
date = "2024 – 至今"
bullets = [{ text = "重构 IM 同步，联系 wang@example.com", ev = ["E2"] }]

[[sections]]
title = "技能"
lines = [{ label = "移动端", text = "iOS、Swift", ev = ["E3"] }]
'''

BENCH = '''synthetic = true
bar_version = {v}
lang = "zh"
name = "合成候选人"
tagline = "移动端架构师"
summary = "合成样本。"
contacts = [{{ text = "bench@example.com" }}]

[[sections]]
title = "工作经历"
[[sections.entries]]
title = "大厂 · 专家"
date = "2020 – 至今"
bullets = [{{ text = "主导客户端架构" }}]
'''

def png():
    """生成一张 1x1 的合法 PNG。"""
    import struct, zlib
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\xff\xff\xff")) + chunk(b"IEND", b""))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.data = self.tmp / "data"
        self.env = {**os.environ,
                    "STAND_OUT_DATA": str(self.data),
                    "STAND_OUT_TODAY": "2026-12-10",
                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def so(self, *args, code=0):
        r = subprocess.run([sys.executable, str(SO), *args], env=self.env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return json.loads(r.stdout)

    def seed(self):
        self.so("init")
        (self.data / "facts.md").write_text("# 事实\n\n## E1 · 2026-01-01 · A\n\n## E2 · 2026-02-01 · B\n\n## E3 · 2026-03-01 · C\n\n## E4 · 2026-04-01 · D\n")
        (self.data / "resume/resume.zh.toml").write_text(RESUME)
        (self.data / "resume/resume.en.toml").write_text(RESUME.replace('lang = "zh"', 'lang = "en"').replace('photo = "photo.png"', ''))
        (self.data / "resume/photo.png").write_bytes(png())


class Init(Base):
    def test_A1_1_rerun_keeps_existing_files(self):
        self.so("init")
        f = self.data / "facts.md"
        f.write_text("# mine\n")
        r = self.so("init")
        self.assertEqual(f.read_text(), "# mine\n")
        self.assertIn("facts.md", r["kept"])
        self.assertTrue((self.data / "style.md").exists(), "默认写作画像要复制进数据目录")

    def test_A1_2_nothing_outside_data(self):
        self.so("init")
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["data"])


class Status(Base):
    def test_A8_1_refs_from_toml(self):
        self.seed()
        (self.data / "positioning.md").write_text("支柱 <!-- E1, E4 -->\n")
        r = self.so("status")
        self.assertEqual([e["id"] for e in r["unreferenced"]["resume"]], ["E4"])
        self.assertEqual(r["unreferenced"]["anywhere"], [])

    def test_A3_1_stale_when_facts_newer(self):
        self.seed()
        self.assertFalse(self.so("status")["stale"]["resume"])
        time.sleep(1.1)
        (self.data / "facts.md").write_text((self.data / "facts.md").read_text() + "\n## E5 · 2026-05-01 · E\n")
        self.assertTrue(self.so("status")["stale"]["resume"])

    def test_A3_2_bench_behind_bar(self):
        self.seed()
        (self.data / "market/bar.md").write_text("# 标准线\n版本：2\n")
        (self.data / "market/bench/top.toml").write_text(BENCH.format(v=1))
        (self.data / "market/bench/base.toml").write_text(BENCH.format(v=2))
        r = self.so("status")
        self.assertEqual(r["bar_version"], 2)
        self.assertEqual(r["bench_outdated"], ["top.toml"])


class Blind(Base):
    def test_A2_1_and_A2_2_anonymous_pack_and_key(self):
        self.seed()
        (self.data / "market/bench/top.toml").write_text(BENCH.format(v=1))
        (self.data / "market/bench/base.toml").write_text(BENCH.format(v=1))
        r = self.so("blind", "--target", "阿里Qoder")
        pack = Path(r["pack"])
        files = sorted(pack.glob("*.txt"))
        self.assertEqual(len(files), 3)
        text = "\n".join(f.read_text() for f in files)
        for leak in ["王小明", "wang@example.com", "138 0000 0000", "合成", "synthetic", "bar_version", "bench@example.com"]:
            self.assertNotIn(leak, text)
        self.assertIn("重构 IM 同步", text)
        key = json.loads(Path(r["key"]).read_text())
        self.assertFalse(Path(r["key"]).is_relative_to(pack), "对照表不能放进评审包")
        self.assertEqual(sorted(key.values()), ["bench/base.toml", "bench/top.toml", "resume/resume.zh.toml"])
        user = [k for k, v in key.items() if v.startswith("resume/")][0]
        self.assertIn("重构 IM 同步", (pack / f"{user}.txt").read_text())


class BlindKeepsLocations(Base):
    def test_A2_3_location_contact_not_scrubbed_from_content(self):
        """联系方式里的城市名不是身份信息，不能把正文里的"北京邮电大学"替换坏。"""
        self.seed()
        bench = BENCH.format(v=1).replace('contacts = [{ text = "bench@example.com" }]',
                                          'contacts = [{ text = "北京" }, { text = "bench@example.com" }]')
        bench += '\n[[sections]]\ntitle = "教育"\n[[sections.entries]]\ntitle = "北京邮电大学 · 硕士"\n'
        (self.data / "market/bench/top.toml").write_text(bench)
        r = self.so("blind")
        text = "\n".join(f.read_text() for f in Path(r["pack"]).glob("*.txt"))
        self.assertIn("北京邮电大学", text)
        self.assertNotIn("[候选人]邮电", text)
        self.assertNotIn("bench@example.com", text)


class BlindMask(Base):
    def test_A2_4_blind_mask_terms_replaced(self):
        """简历里 blind_mask 列出的词（如开源项目名）在评审包里换成占位名，防止评审靠环境认出真人。"""
        self.seed()
        (self.data / "resume/resume.zh.toml").write_text(
            RESUME.replace('photo = "photo.png"', 'photo = "photo.png"\nblind_mask = ["agent-quay"]')
                  .replace("重构 IM 同步", "开源 agent-quay，重构 IM 同步"))
        (self.data / "market/bench/top.toml").write_text(BENCH.format(v=1))
        r = self.so("blind")
        text = "\n".join(f.read_text() for f in Path(r["pack"]).glob("*.txt"))
        self.assertNotIn("agent-quay", text)
        self.assertIn("项目1", text)
        self.assertNotIn("blind_mask", text)


class BlindAlias(Base):
    def test_A2_5_blind_mask_table_uses_aliases(self):
        """blind_mask 写成表时用给定化名，避免"项目1"这种占位符本身暴露真人。"""
        self.seed()
        (self.data / "resume/resume.zh.toml").write_text(
            RESUME.replace('photo = "photo.png"', 'photo = "photo.png"\nblind_mask = { agent-quay = "devqueue" }')
                  .replace("重构 IM 同步", "开源 agent-quay，重构 IM 同步"))
        (self.data / "market/bench/top.toml").write_text(BENCH.format(v=1))
        text = "\n".join(f.read_text() for f in Path(self.so("blind")["pack"]).glob("*.txt"))
        self.assertNotIn("agent-quay", text)
        self.assertIn("devqueue", text)


class BlindVersus(Base):
    def test_A2_6_versus_packs_two_versions_only(self):
        """--versus 只放当前简历和另一个版本，用于两版对比评审，不混入合成候选人。"""
        self.seed()
        (self.data / "market/bench/top.toml").write_text(BENCH.format(v=1))
        other = self.tmp / "old.toml"
        other.write_text(RESUME.replace("重构 IM 同步", "旧版写法"))
        r = self.so("blind", "--target", "对比", "--versus", str(other))
        files = sorted(Path(r["pack"]).glob("*.txt"))
        self.assertEqual(len(files), 2)
        text = "\n".join(f.read_text() for f in files)
        self.assertIn("旧版写法", text)
        self.assertNotIn("王小明", text)
        self.assertNotIn("主导客户端架构", text)
        key = json.loads(Path(r["key"]).read_text())
        self.assertEqual(sorted(key.values()), sorted(["resume/resume.zh.toml", "versus:old.toml"]))


class Render(Base):
    def setUp(self):
        super().setUp()
        if not TYPST:
            self.skipTest("no typst")
        self.seed()

    def test_A7_1_zh_with_photo_searchable(self):
        r = self.so("render", "zh")
        p = Path(r["pdf"])
        self.assertTrue(p.is_relative_to(self.data / "build"))
        self.assertTrue(p.read_bytes().startswith(b"%PDF"))
        self.assertGreaterEqual(r["pages"], 1)
        self.assertEqual(r["kangxi"], "")
        self.assertTrue(r["photo"])
        f = self.so("render", "zh", "--final", "--name", "阿里Qoder")
        self.assertEqual(Path(f["pdf"]), self.data / "final/2026-12-10_简历_阿里Qoder_zh.pdf")
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["data"])

    def test_A7_2_data_template_overrides_default(self):
        (self.data / "resume/template.typ").write_text('#let d = toml(sys.inputs.data)\nOVERRIDE #d.name\n')
        r = self.so("render", "zh")
        self.assertTrue(r["template"].endswith("resume/template.typ"))


class MissingTypst(Base):
    def test_A9_1_reports_install_hint(self):
        self.seed()
        self.env["STAND_OUT_TYPST"] = str(self.tmp / "no-typst")
        r = self.so("render", "zh", code=1)
        self.assertIn("brew install typst", r["error"])


class Save(Base):
    def test_A7_3_save_commits_locally(self):
        self.so("init")
        (self.data / "facts.md").write_text("# changed\n")
        r = self.so("save", "-m", "docs(facts): record a sample entry for the save test")
        self.assertEqual(r, {"ok": True, "committed": True})
        self.assertFalse(self.so("save", "-m", "docs(facts): nothing changed")["committed"])


if __name__ == "__main__":
    unittest.main()
