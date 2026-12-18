"""Run the full ETL pipeline: extract -> transform -> load.

Run from the project folder:
    python -m src.pipeline
"""
import logging
import time

from src import config
from src.extract import extract
from src.load import load
from src.transform import transform

log = logging.getLogger("sales_etl")


def setup_logging() -> None:
    config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(config.LOG_FILE, encoding="utf-8"),
        ],
    )


def run() -> None:
    started = time.perf_counter()
    log.info("Pipeline started")

    raw = extract(config.RAW_FILE)
    log.info("Extract: read %d rows from %s", len(raw), config.RAW_FILE.name)

    clean, rejected, stats = transform(raw)
    log.info(
        "Transform: removed %d exact duplicates and %d repeated order IDs, "
        "filled %d missing cities",
        stats["exact_duplicates_removed"],
        stats["duplicate_order_ids_removed"],
        stats["missing_cities_filled"],
    )
    log.info("Transform: %d clean rows, %d rejected rows", stats["clean_rows"], stats["rejected_rows"])

    config.REJECTED_FILE.parent.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(config.REJECTED_FILE, index=False)
    log.info("Rejected rows saved to %s", config.REJECTED_FILE.name)

    counts = load(clean, config.DATABASE_FILE, config.SCHEMA_FILE)
    log.info(
        "Load: %d products, %d cities, %d sales rows in %s",
        counts["dim_product"], counts["dim_city"], counts["fact_sales"], config.DATABASE_FILE.name,
    )

    log.info("Pipeline finished in %.2f seconds", time.perf_counter() - started)


if __name__ == "__main__":
    setup_logging()
    try:
        run()
    except Exception:
        log.exception("Pipeline failed")
        raise SystemExit(1)
