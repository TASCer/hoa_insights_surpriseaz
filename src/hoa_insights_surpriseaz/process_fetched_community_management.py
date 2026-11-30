import logging
from logging import Logger

import tabula

from hoa_insights_surpriseaz import (
    fetch_community_management,
    parse_fetched_management,
)
from hoa_insights_surpriseaz.config import (
    MANAGEMENT_CSV_FILE,
    MANAGEMENT_CSV_LOCATION,
    PDF_DOWNLOADED_FILENAME,
    PDF_ROOT,
)
from hoa_insights_surpriseaz.utils import delete_files

logger: Logger = logging.getLogger(__name__)


def get_latest(
    pdf_file=PDF_ROOT / PDF_DOWNLOADED_FILENAME,
    csv_file=MANAGEMENT_CSV_LOCATION / MANAGEMENT_CSV_FILE,
) -> None:
    """
    Function controls the downloading, converting, parsing and removal of management PDF file.

    :return: location of parsed HOA management csv file
    """
    fetch_community_management.download()

    if pdf_file.exists():
        logger.info(f"converting {pdf_file.name} -? {csv_file.name}")
        tabula.convert_into(
            str(pdf_file), str(csv_file), output_format="csv", pages="all"
        )
        logger.info("conversion complete")
        parse_fetched_management.parse_file(file=csv_file)

    delete_files.delete(pdf_file)
