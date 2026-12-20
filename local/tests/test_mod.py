"""MOD の導入・撤去のテスト（実ゲームは使わない）。"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from local import mod as M
from local.tests.test_launcher import fake_install


class DisableTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.install = fake_install(Path(self.tmp.name) / "game")
        self.mods = self.install.path / "mods"
        self.conf = self.mods / "SpireMentor" / "SpireMentor.conf"
        self.conf.parent.mkdir(parents=True)
        self.conf.write_text(json.dumps({"auto_start": True, "num_runs": 1}), encoding="utf-8")
        self.flag = self.mods / "AlphaDefectAutopilot" / "mentor.txt"
        self.flag.parent.mkdir(parents=True)
        self.flag.write_text("1", encoding="utf-8")

    def test_disable_clears_autostart_and_moves_mods(self):
        self.assertTrue(M.disable(self.install, log=lambda *_: None))
        self.assertFalse(self.mods.exists())
        self.assertTrue((self.install.path / "mods.off").is_dir())
        conf = json.loads((self.install.path / "mods.off" / "SpireMentor" / "SpireMentor.conf")
                          .read_text(encoding="utf-8"))
        self.assertFalse(conf["auto_start"])
        self.assertFalse((self.install.path / "mods.off" / "AlphaDefectAutopilot" / "mentor.txt").exists())

    def test_enable_restores_mods(self):
        M.disable(self.install, log=lambda *_: None)
        self.assertTrue(M.enable(self.install, log=lambda *_: None))
        self.assertTrue((self.mods / "SpireMentor" / "SpireMentor.conf").is_file())
        self.assertFalse((self.install.path / "mods.off").exists())


if __name__ == "__main__":
    unittest.main()
