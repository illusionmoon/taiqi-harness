from __future__ import annotations

import json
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


def make_ticket(status: str = "open", deadline: str = "2099-12-31", include_deadline: bool = True) -> str:
    dl_line = f"deadline: {deadline}\n" if include_deadline else ""
    return (
        "---\n"
        "id: 20261230-demo-game-test\n"
        "project: demo-game\n"
        "title: Verify sample asset list\n"
        f"status: {status}\n"
        "from: reviewer-seat\n"
        "tier: cheap\n"
        'assignee: ""\n'
        "created: 2026-12-30\n"
        f"{dl_line}"
        "check_interval: 2h\n"
        "deliver_to: output/report.txt\n"
        "---\n\n"
        "## Goal\nCheck sample files.\n\n"
        "## Acceptance criteria\n"
        "- [ ] report.txt lists every sample file and size\n"
    )


class TestQueueWatch(unittest.TestCase):
    def _run(self, root: pathlib.Path, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(root / "tools" / "queue_watch.py"), "scan", *extra],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_empty_queue_idle_strict_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            proc = self._run(root, "--strict", "--json")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertFalse(payload["needs_wakeup"])

    def test_valid_open_ticket_returns_wakeup_10(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            (root / "queue" / "open" / "20261230-demo-game-test.md").write_text(
                make_ticket(status="open", deadline="2099-12-31"),
                encoding="utf-8",
            )
            proc = self._run(root, "--strict", "--json")
            self.assertEqual(proc.returncode, 10, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["needs_wakeup"])
            self.assertEqual(payload["counts"]["new_open"], 1)

    def test_missing_deadline_returns_error_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            (root / "queue" / "open" / "20261230-demo-game-test.md").write_text(
                make_ticket(status="open", include_deadline=False),
                encoding="utf-8",
            )
            proc = self._run(root, "--strict")
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertIn("[INVALID]", proc.stdout)

    def test_overdue_assigned_ticket_listed_and_returns_10(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            copy_skeleton(root)
            (root / "queue" / "open" / "20261230-demo-game-test.md").write_text(
                make_ticket(status="assigned", deadline="2000-01-01"),
                encoding="utf-8",
            )
            proc = self._run(root, "--strict", "--json")
            self.assertEqual(proc.returncode, 10, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["counts"]["overdue"], 1)
            self.assertEqual(payload["counts"]["assigned_active"], 0)


if __name__ == "__main__":
    unittest.main()
