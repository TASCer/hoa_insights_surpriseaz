import asyncio
import logging
import os
import sys
from _collections_abc import Sequence
from asyncio import Semaphore, Task
from logging import Logger
from typing import Any

import aiohttp
from aiohttp import TCPConnector
from aiohttp_retry import ExponentialRetry, RetryClient
from dotenv import load_dotenv
from sqlalchemy import Engine, Row, create_engine, exc, select

from hoa_insights_surpriseaz.config import (
    PROD_LOCAL_DB_URI,
)
from hoa_insights_surpriseaz.database import models_local

load_dotenv()

logger: Logger = logging.getLogger(__name__)

API_HEADER: dict[str, str] = {os.environ["API_HEADER_TYPE"]: os.environ["API_KEY"]}

too_many_requests = 0
api_fetch_retries = 0
api_server_issues = 0
cloudflare_issues = 0


def get_parcel_apns() -> list[str]:
    """
    Function retrieves the Accessor Parcel Number (APN) of all parcels from database table: parcels.

    :return: list of all APNs used in URL for accessor site.

    Example:
        APN = ["509-11-444", "509-11-445"]
    """
    try:
        engine: Engine = create_engine(f"mysql+pymysql://{PROD_LOCAL_DB_URI}")
        with engine.connect() as conn, conn.begin():
            q_apns: Sequence[Row] = conn.execute(
                statement=select(models_local.Parcel.APN)
            ).all()
            APNs: list[str] = [result[0] for result in q_apns]

        return APNs

    except (exc.OperationalError, exc.ProgrammingError) as err:
        logger.error(f"{err.__cause__}")
        return []


def parcels_api() -> Sequence[dict]:
    """
    Function gets the latest parcel data from Assessor API.

    :return: list of all parcel responses from API.
    """
    APNS: list[str] = get_parcel_apns()
    if APNS:
        logger.info(f"FETCHING: {len(APNS)} parcels from Assessor API.... ")
        consumed_parcel_data: Sequence[dict] = asyncio.run(async_main(APNS))
        logger.info(f"FETCHED: {len(APNS)} parcels from Assessor API")
        logger.info(f"\t{too_many_requests=}")
        logger.info(f"\t{api_server_issues=}")
        logger.info(f"\t{api_fetch_retries=}")
        logger.info(f"\t{cloudflare_issues=}")

        return consumed_parcel_data
    else:
        logger.error(
            "Database setup log file found, but cannot retrieve APNs from database, exiting."
        )
        sys.exit()


async def get_parcel_details(client: RetryClient, sem: Semaphore, url: str) -> dict:
    """
    Function retrieves parcel data from the API.

    :param client: retry client
    :param sem: semaphore for tcp connection limiting
    :param url: API end point suffixed with parcel APN

    :return: parcel API data as dict
    """
    global too_many_requests, api_fetch_retries, api_server_issues, cloudflare_issues

    try:
        async with sem, client.get(url) as resp:
            parcel_details: dict = await resp.json()

            return parcel_details

    except aiohttp.ClientResponseError as resp_err:
        resp_code = resp_err.status
        print(url, resp_code)
        if resp_code == 429:
            too_many_requests += 1
        elif resp_code == 500:
            api_server_issues += 1
        elif resp_code == 520:
            cloudflare_issues += 1

        await asyncio.sleep(5)

    try:
        api_fetch_retries += 1
        async with sem, client.get(url) as resp:
            parcel_details: dict = await resp.json()

    except aiohttp.ClientResponseError as resp_err2:
        logger.error(resp_err2, url)
        logger.info(f"{too_many_requests=} {api_server_issues=} {api_fetch_retries=}")

    return parcel_details


async def async_main(apns: list[str]) -> list[dict[Any, Any]]:
    """
    Function asynchronously gathers API responses from Assessor site.

    :param apns: list of APNs used as endpoint for API requests
    :return: list of parcel API response data
    """
    connector: TCPConnector = TCPConnector(
        ssl=False,
        limit=0,
        limit_per_host=20,
        enable_cleanup_closed=False,
        ttl_dns_cache=600,
    )
    async with RetryClient(
        headers=API_HEADER,
        connector=connector,
        raise_for_status=True,
        retry_options=ExponentialRetry(statuses={429}, attempts=5),
    ) as retry_client:
        sem: Semaphore = asyncio.Semaphore(2)
        tasks: list[Task[dict[Any, Any]]] = []
        for apn in apns:
            parcel_url: str = f"https://mcassessor.maricopa.gov/parcel/{apn}"
            tasks.append(
                asyncio.create_task(get_parcel_details(retry_client, sem, parcel_url))
            )

        parcels: list[dict[Any, Any]] = await asyncio.gather(
            *tasks, return_exceptions=False
        )

        return parcels


if __name__ == "__main__":
    parcels_api()
