import os, sys, tempfile, time, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import agent_disk_burn as adb

class TestBurn(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
    def make(self, rel, mb, age=0):
        p = self.home / rel; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x" * int(mb * 1024 * 1024))
        t = time.time() - age; os.utime(p, (t, t)); return p
    def test_cool_when_empty(self):
        s = adb.summarize(adb.collect(self.home))
        self.assertEqual(s["verdict"], "COOL"); self.assertEqual(s["total_files"], 0)
    def test_burning_hot_antigravity(self):
        self.make(".gemini/antigravity-cli/brain/x/.system_generated/tasks/task-1.log", 25)
        s = adb.summarize(adb.collect(self.home))
        self.assertEqual(s["verdict"], "BURNING")
        self.assertGreater(s["worst_rewrite_gb_per_hour"], 80)  # ~90 GB/h
    def test_warm_stale_big(self):
        self.make(".claude/debug/old.log", 80, age=86400)
        s = adb.summarize(adb.collect(self.home))
        self.assertEqual(s["verdict"], "WARM"); self.assertEqual(s["hot_files"], 0)
    def test_cap_dry_run_moves_nothing(self):
        p = self.make(".claude/debug/old.log", 80, age=86400)
        r = adb.cap(adb.collect(self.home), 5, False, False, self.home / "trash")
        self.assertTrue(p.exists()); self.assertEqual(len(r["candidates"]), 1)
    def test_cap_apply_moves_stale_skips_hot(self):
        stale = self.make(".claude/debug/old.log", 80, age=86400)
        hot = self.make(".gemini/antigravity-cli/brain/x/tasks/task-1.log", 25)
        r = adb.cap(adb.collect(self.home), 5, True, False, self.home / "trash")
        self.assertFalse(stale.exists()); self.assertTrue(hot.exists())
        self.assertEqual(len(r["skipped_hot"]), 1)
        self.assertTrue(list((self.home / "trash").rglob("manifest.json")))
    def test_demo_is_burning(self):
        s = adb.summarize(adb.collect(adb.demo_home()))
        self.assertEqual(s["verdict"], "BURNING")
    def test_watch_detects_growth(self):
        p = self.make(".codex/session.log", 1)
        import threading
        def grow():
            time.sleep(0.3)
            with open(p, "ab") as f: f.write(b"y" * 1024 * 1024)
        threading.Thread(target=grow).start()
        r = adb.watch(self.home, [], 1)
        self.assertGreater(r["total_mb_per_hour"], 0)
    def test_human(self):
        self.assertEqual(adb.human(25 * 1024**2), "25.0 MB")

if __name__ == "__main__":
    unittest.main()
