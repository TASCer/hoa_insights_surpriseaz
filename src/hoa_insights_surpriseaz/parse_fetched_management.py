import logging
from logging import Logger
from pathlib import Path

from pandas import DataFrame, read_csv

logger: Logger = logging.getLogger(__name__)

ORIGINAL_PDF_COLUMN_COUNT = 7
NEW_FILE_HEADER: list = [
    "HOA",
    "MANAGEMENT",
    "BOARD SITUS",
    "BOARD CITY",
    "CONTACT_ADX",
    "CONTACT_PH",
]


def save_management(data: DataFrame, location: Path):
    """
    Function saves the file to location given

    :param data: Dataframe from the new management file downloaded
    :param location: Path where to save the file
    """
    data.to_csv(location)


def parse_file(file: Path) -> None:
    """
    Function parses, formats, and cleans file.

    :param file: management csv file (converted from downloaded PDF)
    """
    logger.info(f"Parsing CSV file: {file.name}")

    try:
        managers: DataFrame = read_csv(file, header=0)
    except FileNotFoundError as fnf_error:
        logger.error(fnf_error)

    original_file_header = list(managers.columns)

    if len(original_file_header) < ORIGINAL_PDF_COLUMN_COUNT:
        logger.warning("file does not have original number of columns")
        logger.warning(
            f"expected: {ORIGINAL_PDF_COLUMN_COUNT} converted: {len(managers.columns)}"
        )
        logger.warning("ASSUMING last 2 columns were inadvertently merged")

        managers["MANAGEMENT"] = managers["Contact Email/Website Management Company"]
        managers.rename(
            columns={"Contact Email/Website Management Company": "CONTACT_ADX"}
        )

        managers.rename(
            columns={
                original_file_header[0]: NEW_FILE_HEADER[0],
                original_file_header[2]: NEW_FILE_HEADER[2],
                original_file_header[3]: NEW_FILE_HEADER[3],
                original_file_header[4]: NEW_FILE_HEADER[-1],
                original_file_header[5]: NEW_FILE_HEADER[4],
            },
            inplace=True,
        )
        # split the inadvertently merged columns
        managers["CONTACT_ADX"] = managers["CONTACT_ADX"].apply(
            lambda x: x.split(" ", 1)[0]
        )
        managers["MANAGEMENT"] = managers["MANAGEMENT"].apply(
            lambda x: x.split(" ", 1)[1] if len(x.split()) > 1 else x
        )

    else:
        managers.rename(
            columns={
                original_file_header[0]: NEW_FILE_HEADER[0],
                original_file_header[2]: NEW_FILE_HEADER[2],
                original_file_header[3]: NEW_FILE_HEADER[3],
                original_file_header[4]: NEW_FILE_HEADER[-1],
                original_file_header[5]: NEW_FILE_HEADER[4],
                original_file_header[6]: NEW_FILE_HEADER[1],
            },
            inplace=True,
        )

    # CLEANING HOA COMMUNITY NAMES
    managers["HOA"] = managers["HOA"].str.replace(" Homeowners Association", "")
    managers["HOA"] = managers["HOA"].str.replace(" Community Association", "")
    managers["HOA"] = managers["HOA"].str.replace(" Community", "")
    managers["HOA"] = managers["HOA"].str.replace(" Association", "")
    managers["HOA"] = managers["HOA"].str.replace("at Surprise ", "")
    managers["HOA"] = managers["HOA"].str.replace("Owners", "")
    managers["HOA"] = managers["HOA"].str.replace(" HOA", "")
    managers["HOA"] = managers["HOA"].str.rstrip()

    # CLEANING HOA MANAGEMENT COMPANY NAMES
    managers["MANAGEMENT"] = managers["MANAGEMENT"].str.replace(",", "")
    managers.drop(managers.columns[[1]], axis=1, inplace=True)

    logger.info("Parsing csv complete")

    save_management(managers, file)
