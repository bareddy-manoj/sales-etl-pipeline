"""File locations used by the pipeline."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "sales_raw.csv"
REJECTED_FILE = PROJECT_ROOT / "data" / "rejected" / "rejected_rows.csv"
DATABASE_FILE = PROJECT_ROOT / "data" / "warehouse" / "sales.db"
SCHEMA_FILE = PROJECT_ROOT / "sql" / "schema.sql"
REPORTS_FILE = PROJECT_ROOT / "sql" / "reports.sql"
LOG_FILE = PROJECT_ROOT / "logs" / "pipeline.log"
