import logging
from logging import Logger
from pathlib import Path

from pandas import DataFrame
from pandas.io.formats.style import Styler
from weasyprint import HTML

from hoa_insights_surpriseaz import styles
from hoa_insights_surpriseaz.utils.date_parser import get_now
from hoa_insights_surpriseaz.utils.number_formatter import format_price
from hoa_insights_surpriseaz.config import HTML_REPORT_RENTALS

logger: Logger = logging.getLogger(__name__)


def owner_changes(
    parcel_updates: DataFrame, html_parcel_changes: Path, pdf_parcel_changes: Path
) -> Path:
    """
    Function creates PDF and HTML reports showing recent changes

    :param parcel_updates: changed parcel data
    :param html_parcel_changes: HTML report file location
    :param pdf_parcel_changes: PDF report file location

    :return:  HTML report file location
    """
    logger.info("\t\tcreating parcel change report....")
    logging.getLogger("fontTools").setLevel(logging.WARNING)
    logging.getLogger("weasyprint").setLevel(logging.WARNING)

    parcel_updates["COMMUNITY"] = parcel_updates["COMMUNITY"].apply(
        lambda row: (
            f'<a href="https://hoa.tascs.test/lpsMap.php?{row}">{row}</a>'
            if row == "LPS"
            else f'<a href="https://hoa.tascs.test/areaMap.php?{row}">{row}</a>'
        )
    )

    parcel_updates["SALE_PRICE-"] = (
        parcel_updates["SALE_PRICE-"]
        .infer_objects(copy=False)
        .fillna(0)
        .apply(format_price)
    )

    parcel_updates["SALE_PRICE+"] = (
        parcel_updates["SALE_PRICE+"]
        .infer_objects(copy=False)
        .fillna(0)
        .apply(format_price)
    )

    # fill NaN w/""
    parcel_updates["SALE_DATE-"] = parcel_updates["SALE_DATE-"].fillna("")
    parcel_updates["SALE_DATE+"] = parcel_updates["SALE_DATE+"].fillna("")
    parcel_updates["DEED_DATE-"] = parcel_updates["DEED_DATE-"].fillna("")
    parcel_updates["DEED_DATE+"] = parcel_updates["DEED_DATE+"].fillna("")
    parcel_updates["OWNER-"] = parcel_updates["OWNER-"].fillna("")
    parcel_updates["OWNER+"] = parcel_updates["OWNER+"].fillna("")
    parcel_updates["DEED_TYPE-"] = parcel_updates["DEED_TYPE-"].fillna("")
    parcel_updates["DEED_TYPE+"] = parcel_updates["DEED_TYPE+"].fillna("")

    parcel_updates = parcel_updates.set_index(
        ["COMMUNITY"], append=True, verify_integrity=True
    )

    parcel_updates.sort_values("COMMUNITY", inplace=True, ignore_index=False)

    # reorder columns, moving OWNER data to front
    owner_cols_to_move = ["OWNER+", "OWNER-"]
    parcel_updates = parcel_updates[
        owner_cols_to_move
        + [col for col in parcel_updates if col not in owner_cols_to_move]
    ]

    parcel_updates_caption: str = f"RECENT PARCEL CHANGES <br> Processed: {get_now()}"

    parcel_updates_style: Styler = parcel_updates.style.set_table_styles(
        table_styles=styles.parcel_updates()
    ).set_caption(parcel_updates_caption)

    parcel_updates_style.to_html(f"{html_parcel_changes / 'recent_changes.html'}")
    HTML(filename=f"{html_parcel_changes / 'recent_changes.html'}").write_pdf(
        pdf_parcel_changes / "recent_changes.pdf"
    )

    logger.info("\t\tcreated parcel change report.")

    return Path(html_parcel_changes / "recent_changes.html")


def sale_changes(
    community_avg_prices: DataFrame, html_file: Path, pdf_file: Path
) -> Path:
    """
    Function creates PDF and HTNL financial report(s).

    :param community_avg_prices: grouped dataframe
    :param html_file: HTML file output location
    :param pdf_file: PDF file output location
    :return: community avg sale HTML file
    """

    logger.info("creating community sales report....")

    finance_caption: str = f"AVERAGE SALES PRICE (YTD) <br> PROCESSED: {get_now()}"

    ytd_sales_report_styled: Styler = (
        community_avg_prices.style.set_table_styles(styles.finance_updates())  # ty: ignore[invalid-argument-type]
        .set_caption(finance_caption)
        .hide(axis="index")
    )

    ytd_sales_report_styled.to_html(f"{html_file / 'community_ytd_sales_avg.html'}")

    HTML(filename=f"{html_file}/community_ytd_sales_avg.html").write_pdf(
        pdf_file / "community_ytd_sales_avg.pdf"
    )
    logger.info("created community sales report.")

    return Path(html_file / "community_ytd_sales_avg.html")


def unregistered_rentals(data: list, output):
    logger.info("creating unregistered rentals report....")

    old_rentals = DataFrame(data)

    unregistered_rentals_caption: str = (
        f"RECENTLY UNREGISTERED RENTALS <br> PROCESSED: {get_now()}"
    )
    old_rentals_report_styled = (
        old_rentals.style.set_table_styles(styles.rental_updates())  # ty: ignore[invalid-argument-type]
        .set_caption(unregistered_rentals_caption)
        .hide(axis="index")
    )

    old_rentals_report_styled.to_html(output / f"{HTML_REPORT_RENTALS}")
    logger.info("created unregistered rentals report....")
