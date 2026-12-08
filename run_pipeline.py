import logging
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent

# Configure logging
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

log_file = LOG_DIR / f"pipeline_{datetime.now():%Y%m%d_%H%M%S}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def run_step(script_name):
    """Execute a pipeline script and stop if it fails."""

    script_path = PROJECT_ROOT / "src" / script_name

    if not script_path.exists():
        raise FileNotFoundError(
            f"Required script not found: {script_path}"
        )

    logger.info("Starting: %s", script_name)

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        check=True
    )

    logger.info("Completed successfully: %s", script_name)


def main():
    logger.info("=" * 50)
    logger.info("HEALTHCARE LAB DATA PIPELINE STARTED")
    logger.info("=" * 50)

    try:
        # Step 1: Extract, clean, transform and validate CSV
        run_step("etl.py")

        # Step 2: Load processed data into MySQL
        run_step("load_data.py")

        logger.info("=" * 50)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("MySQL table: lab_tests_etl")
        logger.info("=" * 50)

    except Exception:
        logger.exception("PIPELINE FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
