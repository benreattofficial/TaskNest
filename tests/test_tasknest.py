# SPDX-License-Identifier: GPL-3.0-or-later

import contextlib
import io
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

import tasknest


class TaskNestTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.data_home = Path(self.temp_dir.name) / "xdg"
        self.environment = patch.dict(
            os.environ, {"XDG_DATA_HOME": str(self.data_home)}
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def run_cli(self, *args):
        output = io.StringIO()
        errors = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            status = tasknest.main(args)
        return status, output.getvalue(), errors.getvalue()

    def test_add_list_complete_and_remove(self):
        status, output, _ = self.run_cli("add", "  Buy tea  ")
        self.assertEqual(status, 0)
        self.assertIn("Added task 1: Buy tea", output)

        status, output, _ = self.run_cli("list")
        self.assertEqual(status, 0)
        self.assertIn("[ ] 1: Buy tea", output)

        status, output, _ = self.run_cli("done", "1")
        self.assertEqual(status, 0)
        self.assertIn("Completed task 1.", output)
        self.assertIn("[x] 1: Buy tea", self.run_cli("list")[1])

        status, output, _ = self.run_cli("remove", "1")
        self.assertEqual(status, 0)
        self.assertIn("Removed task 1.", output)
        self.assertIn("No tasks yet.", self.run_cli("list")[1])

    def test_missing_task_reports_error(self):
        status, _, errors = self.run_cli("done", "42")
        self.assertEqual(status, 1)
        self.assertIn("No task with ID 42.", errors)

    def test_data_is_stored_in_xdg_directory(self):
        tasknest.add_task("Keep going")
        data_dir = self.data_home / "tasknest"
        database = data_dir / "tasks.db"
        self.assertTrue(database.is_file())
        self.assertEqual(stat.S_IMODE(data_dir.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(database.stat().st_mode), 0o600)

    def test_relative_xdg_path_falls_back_to_home(self):
        with patch.dict(os.environ, {"XDG_DATA_HOME": "relative"}):
            with patch.object(Path, "home", return_value=Path(self.temp_dir.name)):
                self.assertEqual(
                    tasknest.database_path(),
                    Path(self.temp_dir.name) / ".local" / "share" / "tasknest" / "tasks.db",
                )


if __name__ == "__main__":
    unittest.main()
