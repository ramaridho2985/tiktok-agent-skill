#!/usr/bin/env python3
"""Smoke + behaviour tests for every tool. Pure stdlib (unittest). Run:  python3 -m unittest discover -s tests -v"""
import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "skills"); F = os.path.join(ROOT, "tests", "fixtures")

def run(script, *args, ok=(0,)):
    p = subprocess.run([sys.executable, os.path.join(S, script), *args], capture_output=True, text=True, encoding="utf-8")
    assert p.returncode in ok, f"{script} exit {p.returncode}\n{p.stderr}"
    return p.stdout

class Hooks(unittest.TestCase):
    def test_greeting_ranks_last(self):
        r = json.loads(run("tt-script/hookscore.py", os.path.join(F, "hooks.txt"), "--json"))
        self.assertTrue(r[-1]["hook"].startswith(("Hai guys", "This amazing")))
        self.assertGreater(r[0]["verdict"], r[-1]["verdict"] + 15)
    def test_alignment_and_search(self):
        r = json.loads(run("tt-script/hookscore.py", "--hook", "Sunscreen kulit berminyak yang gak bikin kusam", "--text", "SUNSCREEN KULIT BERMINYAK", "--keyword", "sunscreen kulit berminyak", "--json"))[0]
        self.assertEqual(r["properties"]["SEARCH"], 100); self.assertIn("ALIGNMENT", r["properties"])
    def test_formulas_valid_regex(self):
        import re
        hooks = json.load(open(os.path.join(S, "tt-script/hooks.json"), encoding="utf-8"))["hooks"]
        self.assertGreaterEqual(len(hooks), 28)
        for h in hooks:
            for p in h["match"]: re.compile(p)

class Seo(unittest.TestCase):
    def test_bait_fails(self):
        r = json.loads(run("tt-seo/caption.py", "--keyword", "resep ayam geprek", "--caption", "Ayam geprek enak like kalau suka #fyp", "--json"))
        self.assertIn("FAIL", [x["status"] for x in r["results"] if x["check"] == "BAIT"])

class Fetch(unittest.TestCase):
    def test_normalize_export(self):
        r = json.loads(run("tt-teardown/fetch.py", "normalize", os.path.join(F, "export.json")))
        self.assertEqual(r[0]["views"], 120000); self.assertEqual(r[1]["views"], 1200000); self.assertIn("skincare", r[0]["hashtags"])

class Trend(unittest.TestCase):
    def test_outliers(self):
        r = json.loads(run("tt-trend/swipe.py", os.path.join(F, "profiles.json"), "--json"))
        self.assertTrue(all(o["multiple"] >= 2.0 for o in r["outliers"]))

class Analytics(unittest.TestCase):
    def test_indonesian_export(self):
        r = json.loads(run("tt-analytics/analytics.py", os.path.join(F, "studio_id.csv"), "--json"))
        self.assertEqual(r["n"], 24); self.assertGreater(r["quartile_compare"]["views"]["all"], 100)
    def test_retention(self):
        r = json.loads(run("tt-analytics/retention.py", "--points", "0:100,1:64,3:49,6:44,8:33,20:24,34:25", "--json"))
        self.assertEqual(r["hold_1s"], 64.0); self.assertTrue(r["tail_rises"])

class Edit(unittest.TestCase):
    def test_deadair_cuts_intro(self):
        r = json.loads(run("tt-edit/deadair.py", os.path.join(F, "take.srt"), "--json"))
        self.assertIn("INTRO", r["cuts"][0]["type"]); self.assertLess(r["runtime_after"], r["runtime_before"])
    def test_safezone(self):
        out = run("tt-edit/safezone.py", "--box", "price:700,1450,300,120", ok=(1,))
        self.assertIn("FAIL", out)

class Clips(unittest.TestCase):
    def test_candidates(self):
        r = json.loads(run("tt-clips/clips.py", os.path.join(F, "long.srt"), "--json"))
        self.assertTrue(r and all(20 <= c["dur"] <= 75 for c in r))

class Shop(unittest.TestCase):
    def test_gpm(self):
        r = json.loads(run("tt-shop/shopcalc.py", "video", "--views", "1000", "--orders", "10", "--gmv", "500000", "--commission", "10", "--json"))
        self.assertEqual(r["gpm"], 500000); self.assertEqual(r["commission_earned"], 50000)

class Publish(unittest.TestCase):
    def test_dry_run_sends_nothing(self):
        d = tempfile.mkdtemp(); v = os.path.join(d, "v.mp4"); open(v, "wb").write(b"0" * 10)
        env = dict(os.environ, TIKTOK_ACCESS_TOKEN="dummy")
        p = subprocess.run([sys.executable, os.path.join(S, "tt-publish/publish.py"), "draft", v], capture_output=True, text=True, env=env)
        self.assertIn("DRY RUN", p.stdout)

@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg not installed")
class Teardown(unittest.TestCase):
    def test_synthetic_video(self):
        d = tempfile.mkdtemp(); v = os.path.join(d, "t.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:s=1080x1920:d=2", "-f", "lavfi", "-i", "color=c=blue:s=1080x1920:d=2",
                        "-filter_complex", "[0][1]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", v], check=True)
        r = json.loads(run("tt-teardown/teardown.py", v, "--out", os.path.join(d, "td"), "--json"))
        self.assertIn("9:16 ok", r["aspect"]); self.assertGreaterEqual(r["cuts"], 1)

class Structure(unittest.TestCase):
    def test_every_skill_has_frontmatter(self):
        for d in os.listdir(S):
            t = open(os.path.join(S, d, "SKILL.md"), encoding="utf-8").read()
            self.assertTrue(t.startswith("---\nname: " + d + "\n"), d)

if __name__ == "__main__":
    unittest.main()
