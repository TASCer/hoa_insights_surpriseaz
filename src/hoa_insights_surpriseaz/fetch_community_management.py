import logging
import os
import sys
import time
from logging import Logger
from pathlib import Path

from dotenv import load_dotenv
from selenium import webdriver
from selenium.common.exceptions import (
    ElementNotSelectableException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.firefox import GeckoDriverManager

from hoa_insights_surpriseaz.config import (
    MANAGEMENT_PDF_DOWNLOAD_LOCATION,
    MANAGEMENT_PDF_URL,
    MANAGEMENT_PDF_XPATH,
)

load_dotenv()

logger: Logger = logging.getLogger(__name__)


def download(save_to: Path = MANAGEMENT_PDF_DOWNLOAD_LOCATION) -> None:
    """
    Function creates a Selenium browser/driver to download HOA management file from city website.

    :param save_to: Path where the PDF file will be downloaded to. Defaults to output/pdf

    """
    logger.info("\tSTARTED: MANAGEMENT PDF FILE DOWNLOAD")

    try:
        options = webdriver.FirefoxOptions()
        options.add_argument("-headless")
        options.set_preference("browser.download.folderList", 2)
        options.set_preference("browser.download.manager.showWhenStarting", False)
        options.set_preference("browser.download.manager.focusWhenStarting", False)
        options.set_preference("browser.download.dir", os.path.abspath(save_to))
        options.set_preference("browser.helperApps.alwaysAsk.force", False)
        options.set_preference("browser.download.manager.alertOnEXEOpen", False)
        options.set_preference("browser.download.manager.closeWhenDone", True)
        options.set_preference("browser.download.manager.showAlertOnComplete", False)
        options.set_preference("browser.download.manager.useWindow", False)
        options.set_preference(
            "browser.helperApps.neverAsk.saveToDisk", "application/pdf"
        )
        options.set_preference("pdfjs.disabled", True)  # HEADLESS AND THIS NEEDED
        options.set_preference("browser.download.alwaysOpenPanel", False)

        firefox_browser = webdriver.Firefox(
            options=options, service=FirefoxService(GeckoDriverManager().install())
        )

        logger.info(f"\tFIREFOX browser service created w/options: {options.arguments}")

    except FileNotFoundError:
        logger.exception("file not found")
        sys.exit()

    except WebDriverException as driver_err:
        logger.critical(f"{driver_err!s}")
        sys.exit()

    firefox_browser.get(MANAGEMENT_PDF_URL)

    try:
        pdf_link = WebDriverWait(firefox_browser, 30).until(
            EC.presence_of_element_located((By.XPATH, MANAGEMENT_PDF_XPATH))
        )
        # Retry in case DOM refreshes *per internet
        pdf_link = WebDriverWait(firefox_browser, 30).until(
            EC.presence_of_element_located((By.XPATH, MANAGEMENT_PDF_XPATH))
        )

        pdf_link.click()
        firefox_browser.implicitly_wait(20)
        firefox_browser.close()

    except (ElementNotSelectableException, TimeoutException) as err:
        print(err)
        logger.error(err)
        firefox_browser.close()

    time.sleep(10)

    logger.info("\tCOMPLETED: MANAGEMENT PDF FILE DOWNLOAD")

    firefox_browser.quit()


if __name__ == "__main__":
    download()
