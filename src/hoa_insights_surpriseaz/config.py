import os
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv

from hoa_insights_surpriseaz.utils import date_parser

load_dotenv()

PROJECT_ROOT: Path = Path(f"{os.environ['PROJECT_ROOT']}")
# APP LOGGING
APP_LOG_NAME = f"{date_parser.logger_date()}.log"
APP_LOG_FILE: Path = PROJECT_ROOT.parent.parent / APP_LOG_NAME
# DATABASE CONNECTION
PROD_LOCAL_DB_URI = f"{os.environ['PROD_LOCAL_DB_USER']}:{os.environ['PROD_LOCAL_DB_USER_PASSWORD']}@{os.environ['PROD_LOCAL_DB_HOST']}/{os.environ['PROD_LOCAL_DB_NAME']}"
PROD_REMOTE_DB_URI = f"{os.environ['PROD_REMOTE_DB_USER']}:{os.environ['PROD_REMOTE_DB_USER_PASSWORD']}@{os.environ['PROD_REMOTE_DB_HOST']}/{os.environ['PROD_REMOTE_DB_NAME']}"
PROD_LOCAL_DB_NAME: str = f"{os.environ['PROD_LOCAL_DB_NAME']}"
PROD_LOCAL_DB_USER: str = f"{os.environ['PROD_LOCAL_DB_USER']}"
PROD_LOCAL_DB_HOST = f"{os.environ['PROD_LOCAL_DB_HOST']}"
# UPDATE_COMMUNITIES: str = "update_communities"
# DATABASE TABLES
OWNERS_TABLE: str = "owners"
PARCELS_TABLE: str = "parcels"
# DIRS/PATHS
CSV_FINANCIAL: Path = PROJECT_ROOT / "output" / "csv" / "financial"
CSV_FINANCIAL.mkdir(parents=True, exist_ok=True)
CSV_UPDATED_PARCELS: Path = PROJECT_ROOT / "output" / "csv" / "parcel_changes"
CSV_UPDATED_PARCELS.mkdir(parents=True, exist_ok=True)
CSV_REMOVED_RENTALS = "unregistered_rentals.csv"
MANAGEMENT_CSV_LOCATION: Path = PROJECT_ROOT / "database" / "setup" / "seed_data"
MANAGEMENT_CSV_FILE: str = "surpriseaz-hoa-management.csv"
HTML_REPORT_CHANGES: Path = PROJECT_ROOT / "output" / "web_reports" / "parcel_changes"
HTML_REPORT_CHANGES.mkdir(parents=True, exist_ok=True)
HTML_REPORT_FINANCIAL: Path = PROJECT_ROOT / "output" / "web_reports" / "financial"
HTML_REPORT_FINANCIAL.mkdir(parents=True, exist_ok=True)
HTML_REPORT_RENTALS = "unregistered_rentals.html"
PDF_REPORT_CHANGES: Path = PROJECT_ROOT / "output" / "pdf" / "parcel_changes"
PDF_REPORT_CHANGES.mkdir(parents=True, exist_ok=True)
PDF_REPORT_FINANCIAL: Path = PROJECT_ROOT / "output" / "pdf" / "financial"
PDF_REPORT_FINANCIAL.mkdir(parents=True, exist_ok=True)
PDF_ROOT: Path = PROJECT_ROOT / "output" / "pdf"
PDF_DOWNLOADED_FILENAME: str = "HOA Contact List.pdf"
PDF_NEW_DOWNLOADED_FILENAME = "HOAContactList.pdf"
MANAGEMENT_PDF_URL: str = os.environ["HOA_MANAGEMENT_URL"]
MANAGEMENT_PDF_XPATH = "/html/body/div[4]/div/div[2]/div[2]/div[3]/div/div/div[1]/div/div[2]/div[1]/div[2]/div/div/div/div/div[2]/div/div/div/div/div/div/div/div/div/div/div/div[2]/div/ul/li/a"
MANAGEMENT_PDF_DOWNLOAD_LOCATION: Path = PROJECT_ROOT / "output" / "pdf"


class WebServer(Enum):
    """An enumeration of constant web server paths."""

    LINUX = Path("/var/www/html/hoa/reports/")
    WINDOWS = Path(r"C:\inetpub\wwwroot\TASCSlocal\hoa\reports")
    TESTING = Path(PROJECT_ROOT.parent.parent / "tests")
