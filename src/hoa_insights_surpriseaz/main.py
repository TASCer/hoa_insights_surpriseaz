import logging
import sys
from _collections_abc import Sequence
from enum import Enum
from logging import Formatter, Logger
from pathlib import Path

from dotenv import load_dotenv

from hoa_insights_surpriseaz import (
    create_reports,
    fetch_assessor_parcels,
    parse_fetched_parcels,
    process_fetched_community_management,
    process_updated_assessor_parcels,
)
from hoa_insights_surpriseaz.config import (
    CSV_FINANCIAL,
    CSV_UPDATED_PARCELS,
    HTML_REPORT_CHANGES,
    HTML_REPORT_FINANCIAL,
    PDF_REPORT_CHANGES,
    PDF_REPORT_FINANCIAL,
    PROJECT_ROOT,
)
from hoa_insights_surpriseaz.database import (
    update_community_management,
    update_local_database,
    update_remote_database,
)
from hoa_insights_surpriseaz.database.config import DB_INIT_LOG
from hoa_insights_surpriseaz.utils import (
    date_parser,
    file_copier,
    mailer,
)

load_dotenv()

root_logger: Logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
fh = logging.FileHandler(
    f"{PROJECT_ROOT.parent.parent / date_parser.logger_date()}.log"
)
fh.setLevel(logging.DEBUG)
formatter: Formatter = logging.Formatter(
    fmt="%(asctime)s - %(filename)s - %(lineno)d - %(levelname)s - %(message)s"
)
fh.setFormatter(formatter)
root_logger.addHandler(fh)
logger: Logger = logging.getLogger(__name__)


class WebServer(Enum):
    """An enumeration of constant web server paths."""

    LINUX = Path("/var/www/html/hoa/reports/")
    WINDOWS = Path(r"C:\inetpub\wwwroot\TASCSlocal\hoa\reports")
    TESTING = Path(PROJECT_ROOT.parent.parent / "tests")


WEB_SERVER = WebServer.LINUX


def database_setup_check(logfile_name: Path) -> bool:
    """
    Function checks if db-init.py has been run by looking for log file.

    :param logfile_name: database setup log file, defaults to DB_SETUP_LOGFILE
    """
    if logfile_name.exists():
        return True

    else:
        logger.error(f"** '{logfile_name.name}' not found. **")
        logger.info(
            "To setup database and create log file, run 'db-init.py' from 'database/setup/'"
        )
        logger.info(
            "If repo cloned and/or database has been setup, verify settings and create a '__database-setup__.log' file in 'database/setup'"
        )
        print(
            f"""*ISSUE*: "{logfile_name.name}" not found. See log: "{date_parser.logger_date()}" for details."""
        )
        return False


def main() -> None:
    """
    Function controls the application.
    """
    logger.info("*** PARCEL PROCESSING STARTED ***")
    logger.info(f"\tWEB SERVER OS: {WEB_SERVER.name}")

    consumed_parcel_api_data: Sequence[dict] = fetch_assessor_parcels.parcels_api()
    parsed_owner_data, parsed_rental_data = parse_fetched_parcels.owners_data(
        consumed_parcel_api_data
    )
    if parsed_owner_data:
        update_local_database.owners(parsed_owner_data)
    if parsed_rental_data:
        update_local_database.rentals(parsed_rental_data)
    else:
        logger.warning("NO REGISTERED RENTAL PROPERTIES FOUND")

    (
        owner_changes,
        sale_changes,
        owner_change_count,
        sale_change_count,
        _rental_changes,
    ) = process_updated_assessor_parcels.merge_save_changes(
        updated_parcels=CSV_UPDATED_PARCELS, finances=CSV_FINANCIAL
    )

    if not owner_changes.empty:
        html_owner_report_file: Path = create_reports.owners_report(
            owner_changes, HTML_REPORT_CHANGES, PDF_REPORT_CHANGES
        )
        if html_owner_report_file.exists():
            file_copier.to_webserver(
                to_copy=html_owner_report_file, webserver=WEB_SERVER
            )
        update_remote_database.rental_tables()

    if not sale_changes.empty:
        html_financial_report_file: Path = create_reports.sales_report(
            community_avg_prices=sale_changes,
            html_file=HTML_REPORT_FINANCIAL,
            pdf_file=PDF_REPORT_FINANCIAL,
        )
        if html_financial_report_file.exists():
            file_copier.to_webserver(
                to_copy=html_financial_report_file, webserver=WEB_SERVER
            )
        update_remote_database.financial_tables()

    if owner_changes.empty and sale_changes.empty:
        logger.info("NO SALES AND OWNER CHANGES")

    else:
        mailer.send_mail(f"{owner_change_count=} {sale_change_count=}")

    logger.info("*** PARCEL PROCESSING COMPLETED ***")


if __name__ == "__main__":
    """
    Checks if database has been setup.
    Checks if today is the first Tuesday of this month; if so, update community management.
    Launches app or exits
    """
    if database_setup_check(DB_INIT_LOG):
        if date_parser.first_tuesday_of_month():
            logger.info("MONTHLY COMMUNITY MANAGEMENT UPDATE STARTED")
            process_fetched_community_management.get_latest()
            update_community_management.update_managers()
            logger.info("MONTHLY COMMUNITY MANAGEMENT UPDATE COMPLETED")
        main()
    else:
        sys.exit()
