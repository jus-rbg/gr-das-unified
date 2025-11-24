import _bootstrap  # noqa: F401

from pathlib import Path

from gr_das.ai.online import run_online_trainer
from gr_das.config import ARTIFACTS_DIR, CSV_PATH

if __name__ == '__main__':
    Path(ARTIFACTS_DIR).mkdir(parents=True, exist_ok=True)
    run_online_trainer(CSV_PATH, ARTIFACTS_DIR, 2)
