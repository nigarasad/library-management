"""Run all tests with coverage: python scripts/run_tests.py (needs pytest and pytest-cov)."""
import subprocess
import sys

sys.exit(subprocess.call([sys.executable, "-m", "pytest", "--cov=library",
                          "--cov-report=term-missing", "--cov-fail-under=85"]))
