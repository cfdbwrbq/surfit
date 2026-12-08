"""Start coverage in Python subprocesses launched by the pytest adapter.

This directory is added to PYTHONPATH only by ci/check-coverage.sh, so a normal
pytest run does not import coverage.
"""

import coverage

coverage.process_startup()
