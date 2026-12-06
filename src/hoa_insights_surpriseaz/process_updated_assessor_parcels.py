import logging
from logging import Logger
from pathlib import Path

from pandas import DataFrame

from hoa_insights_surpriseaz.config import CSV_REMOVED_RENTALS
from hoa_insights_surpriseaz.database import get_financials, get_updated_parcel_data
from hoa_insights_surpriseaz.utils.date_parser import logger_date

logger: Logger = logging.getLogger(__name__)


def merge_save_changes(
    updated_parcels: Path, finances: Path
) -> tuple[DataFrame, DataFrame, int, int, list[str]]:
    """
    Function merges old and new data from parcel changes after API data fetches. Saves changes to file

    :param updated_parcels: directory for parcel change output
    :param finances: directory for finance change output
    :return: owner changes, finance changes, owner change count, sale change count
    """
    logger.info("Started: Processing Updated Parcels")
    new_owners, old_owners, new_sales, old_sales, old_rentals = (
        get_updated_parcel_data.all_updates()
    )
    old_owners_change_count: int = len(old_owners)
    new_owners_change_count = len(new_owners)
    old_sales_change_count: int = len(old_sales)
    new_sales_change_count = len(new_sales)
    old_rentals_count = len(old_rentals)

    if (
        old_owners_change_count == new_owners_change_count
        and old_sales_change_count == new_sales_change_count
    ):
        logger.info(
            f"Sales:{new_sales_change_count} and Owners:{new_owners_change_count} change counts match old count"
        )

    else:
        logger.warning(
            f"Sales:{new_sales_change_count} and Owners:{new_owners_change_count} change counts DO NOT MATCH! Check table/trigger"
        )

    if old_owners_change_count >= 1 or old_sales_change_count >= 1:
        community_avg_sale: DataFrame = get_financials.average_sale_prices(
            finances=finances
        )
    else:
        return DataFrame(), DataFrame(), 0, 0, []

    old_owners_df = DataFrame(old_owners).set_index("APN")
    new_owners_df = DataFrame(new_owners).set_index("APN")
    owners_merged_df = old_owners_df.merge(
        new_owners_df, on=["APN", "COMMUNITY"], suffixes=("-", "+")
    )
    old_sales_df = DataFrame(old_sales).set_index("APN")
    new_sales_df = DataFrame(new_sales).set_index("APN")
    sales_merged_df = old_sales_df.merge(
        new_sales_df, on=["APN", "COMMUNITY"], suffixes=("-", "+")
    )

    parcel_changes_df = owners_merged_df.merge(
        sales_merged_df,
        how="outer",
        on=["APN", "COMMUNITY"],
        suffixes=("-", "+"),
        sort=True,
    ).sort_index(axis=1, ascending=True)

    parcel_changes_df.to_csv(path_or_buf=f"{updated_parcels / logger_date()}.csv")

    if old_rentals_count > 0:
        logger.info(f"{old_rentals_count} parcels no longer rental")
        old_rentals_df = DataFrame(old_rentals)
        old_rentals_df.to_csv(
            updated_parcels / f"{logger_date()}-{CSV_REMOVED_RENTALS}"
        )

    return (
        parcel_changes_df,
        community_avg_sale,
        old_owners_change_count,
        old_sales_change_count,
        old_rentals,
    )
