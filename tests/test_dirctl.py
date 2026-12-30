from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
COPY_ITEMS = ("MAP.md", "AGENTS.md", "AGENTS-INDEX.md", "rules", "registry", "queue", "examples", "tools")


def copy_skeleton(dest: pathlib.Path) -> None:
    for name in COPY_ITEMS:
        src = REPO_ROOT / name
        dst = dest / name
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)


class TestDirctl(unittest.TestCase):
    def _run(self, root: pathlib.Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(root / "tools" / "dirctl.py"), "check"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_clean_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            proc = self._run(root)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("OK registry", proc.stdout)

    def test_missing_project_row_in_map_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            map_file = root / "MAP.md"
            lines = [ln for ln in map_file.read_text(encoding="utf-8").splitlines() if "demo-site" not in ln]
            map_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
            proc = self._run(root)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("MAP.md", proc.stdout)

    def test_invalid_queue_ticket_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            bad = root / "queue" / "open" / "20261230-bad.md"
            bad.write_text("---\nid: 20261230-bad\nproject: demo-game\nstatus: open\n---\n", encoding="utf-8")
            proc = self._run(root)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("queue ticket missing field", proc.stdout)


if __name__ == "__main__":
    unittest.main()
