"""End-to-end automated regression test using synthetic flights with planted delay causes.

Run with:
    python tests/test_pipeline.py
    pytest -v
"""
from __future__ import annotations

import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestSyntheticPipeline(unittest.TestCase):
    def test_synthetic_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            for folder in ("notebooks", "sql", "tests", "reference"):
                shutil.copytree(ROOT / folder, tmp_path / folder)
            shutil.copy2(ROOT / "run_pipeline.py", tmp_path / "run_pipeline.py")
            for sub in ("data/raw", "data/clean", "docs", "screenshots"):
                (tmp_path / sub).mkdir(parents=True, exist_ok=True)

            subprocess.run([sys.executable, "tests/make_synthetic_flights.py"], cwd=tmp_path, check=True)
            subprocess.run([sys.executable, "run_pipeline.py"], cwd=tmp_path, check=True)
            subprocess.run([sys.executable, "tests/check_recovery.py"], cwd=tmp_path, check=True)

            with closing(sqlite3.connect(tmp_path / "data/clean/flights.db")) as con:
                n_dec = con.execute("SELECT COUNT(*) FROM decomposed").fetchone()[0]
                n_roots = con.execute("SELECT COUNT(*) FROM flight_roots").fetchone()[0]
                self.assertEqual(n_dec, 30000)
                self.assertEqual(n_roots, 30000)

            for shot in (
                "delay_by_hour_inherited_vs_created.png",
                "top_airports_inherited_vs_created.png",
                "airports_exported_vs_felt.png",
                "whatif_buffer_efficiency.png",
            ):
                self.assertTrue((tmp_path / "screenshots" / shot).exists(), f"Missing screenshot: {shot}")


if __name__ == "__main__":
    unittest.main()
