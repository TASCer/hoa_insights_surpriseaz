from hoa_insights_surpriseaz import (
    fetch_community_management,
    convert_community_management,
)
from hoa_insights_surpriseaz.config import (
    PDF_ROOT,
    PDF_DOWNLOADED_FILENAME,
    PDF_NEW_DOWNLOADED_FILENAME,
    MANAGEMENT_CSV_FILE,
    MANAGEMENT_CSV_LOCATION,
)
from pathlib import Path
from hoa_insights_surpriseaz.utils import delete_files
import logging
from logging import Logger

logger: Logger = logging.getLogger(__name__)


def get_new(
    pdf_file=PDF_ROOT / PDF_DOWNLOADED_FILENAME,
    csv_file=MANAGEMENT_CSV_LOCATION / MANAGEMENT_CSV_FILE,
) -> Path:
    """
    Function controls the downloading, renaming, and parsing of downloaded HOA management PDF file.

    :return: location of parsed HOA management csv file
    """

    # fetch_community_management.download()

    if pdf_file.exists():
        new_pdf_file = pdf_file.rename(PDF_ROOT / PDF_NEW_DOWNLOADED_FILENAME)
        logger.info(f"Converting: {new_pdf_file.name} -> {csv_file.name}")
        convert_community_management.pdf_to_csv(
            pdf_file=str(new_pdf_file),
            csv_file=str(csv_file),
        )

    # print(csv_file)

    return MANAGEMENT_CSV_LOCATION / MANAGEMENT_CSV_FILE
