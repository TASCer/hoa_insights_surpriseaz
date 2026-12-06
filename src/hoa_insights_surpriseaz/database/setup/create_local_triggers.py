import logging
from logging import Logger

from hoa_insights_surpriseaz.database.config import (
    MANAGEMENT_TABLE,
    OWNERS_TABLE,
    PROD_LOCAL_DB_USER,
    RENTALS_TABLE,
    TRG_AFTER_MANAGEMENT_UPDATE,
    TRG_AFTER_OWNER_UPDATE,
    TRG_AFTER_RENTAL_REMOVAL,
    TRG_AFTER_RENTAL_UNREGISTERED,
    TRG_AFTER_SALE_UPDATE,
)
from sqlalchemy import Engine, exc, text

logger: Logger = logging.getLogger(__name__)


def owners_table_triggers(db_engine: Engine) -> bool:
    """
    Function creates all triggers for OWNERS table

    :param db_engine: database engine
    :return: True if all triggers created
    """
    with db_engine.connect() as conn, conn.begin():
        try:
            conn.execute(text(f"DROP TRIGGER IF EXISTS {TRG_AFTER_SALE_UPDATE}"))
            trig_sales: str = f"""CREATE DEFINER=`{PROD_LOCAL_DB_USER}`@`%` TRIGGER `{TRG_AFTER_SALE_UPDATE}`
                    AFTER UPDATE ON `{OWNERS_TABLE}`
                    FOR EACH ROW BEGIN
                    IF OLD.SALE_DATE <> new.SALE_DATE THEN
                        INSERT IGNORE into historical_sales(apn,sale_date, sale_price, ts)
                        VALUES(OLD.APN,OLD.SALE_DATE, OLD.SALE_PRICE, CURRENT_TIME(6))
                        ON DUPLICATE KEY UPDATE SALE_DATE=OLD.SALE_DATE;
                    END IF;
                END"""

            conn.execute(text(trig_sales))
            logger.info(f"\t\t'{TRG_AFTER_SALE_UPDATE}' created")

            conn.execute(text(f"DROP TRIGGER IF EXISTS {TRG_AFTER_OWNER_UPDATE}"))
            trig_owner: str = f"""CREATE DEFINER=`{PROD_LOCAL_DB_USER}`@`%` TRIGGER `{TRG_AFTER_OWNER_UPDATE}`
                    AFTER UPDATE ON `{OWNERS_TABLE}`
                    FOR EACH ROW BEGIN
                    IF OLD.OWNER <> new.OWNER THEN
                        INSERT IGNORE into historical_owners(apn,owner,deed_date,deed_type, ts)
                        VALUES(OLD.APN,OLD.OWNER,OLD.DEED_DATE,OLD.DEED_TYPE, current_timestamp(6))
                        ON DUPLICATE KEY UPDATE DEED_DATE=OLD.DEED_DATE;
                    END IF;
                END"""

            conn.execute(text(trig_owner))
            logger.info(f"\t\t'{TRG_AFTER_OWNER_UPDATE}' created")

            conn.execute(
                text(f"DROP TRIGGER IF EXISTS {TRG_AFTER_RENTAL_UNREGISTERED}")
            )
            trig_unrregistered: str = f"""CREATE DEFINER=`{PROD_LOCAL_DB_USER}`@`%` TRIGGER `{TRG_AFTER_RENTAL_UNREGISTERED}`
                    AFTER UPDATE ON `{OWNERS_TABLE}`
                    FOR EACH ROW BEGIN
                    IF OLD.RENTAL = true and NEW.RENTAL = false THEN
                        delete from rentals where APN = OLD.APN
                        ;

                    END IF;
                END"""

            conn.execute(text(trig_unrregistered))
            logger.info(f"\t\t'{TRG_AFTER_RENTAL_UNREGISTERED}' created")

        except exc.ProgrammingError as e:
            logger.critical(str(e))

    return True


def rentals_table_triggers(db_engine: Engine) -> bool:
    """
    Function creates all triggers for RENTALS table

    :param db_engine: database engine
    :return: True if all triggers created
    """

    with db_engine.connect() as conn, conn.begin():
        try:
            conn.execute(text(f"DROP TRIGGER IF EXISTS {TRG_AFTER_RENTAL_REMOVAL}"))
            trig_rental_removed: str = f"""CREATE DEFINER=`{PROD_LOCAL_DB_USER}`@`%` TRIGGER `{TRG_AFTER_RENTAL_REMOVAL}`
                    AFTER DELETE ON `{RENTALS_TABLE}`
                    FOR EACH ROW BEGIN
                        INSERT IGNORE into historical_registered_rentals(APN,OWNER,OWNER_TYPE,CONTACT,CONTACT_ADX,CONTACT_PH,ts)
                        VALUES(OLD.APN,OLD.OWNER,OLD.OWNER_TYPE,OLD.CONTACT,OLD.CONTACT_ADX,OLD.CONTACT_PH,CURRENT_TIME(6))
                        ON DUPLICATE KEY UPDATE OWNER=OLD.OWNER, CONTACT=OLD.CONTACT
                        ;
                    END"""

            conn.execute(text(trig_rental_removed))
            logger.info(f"\t\t'{TRG_AFTER_RENTAL_REMOVAL}' created")

            # ISSUE UPDATES on rental contacts !!!!
            # conn.execute(text("DROP TRIGGER IF EXISTS after_rental_contact_update"))
            # trig_rental_contact: str = f"""CREATE DEFINER=`{PROD_LOCAL_DB_USER}`@`%` TRIGGER `after_rental_contact_update`
            #         AFTER UPDATE ON `{RENTALS_TABLE}`
            #         FOR EACH ROW BEGIN
            #             IF OLD.CONTACT <> NEW.CONTACT
            #                 INSERT IGNORE into historical_rental_contacts(APN,CONTACT,CONTACT_ADX,CONTACT_PH,ts)
            #                 VALUES(OLD.APN,OLD.CONTACT,OLD.CONTACT_ADX,OLD.CONTACT_PH,CURRENT_TIME(6))
            #                 ON DUPLICATE KEY UPDATE CONTACT=OLD.CONTACT
            #                 ;
            #             END IF;
            #         END"""
            #
            # conn.execute(text(trig_rental_contact))
            # logger.info("\t\t'AFTER_RENTAL_CONTACT_UPDATE' created")

        except exc.ProgrammingError as e:
            logger.critical(str(e))
            return False

    return True


def management_table_triggers(db_engine: Engine) -> bool:
    """
    Function creates all triggers for COMMUNITY_MANAGERS table

    :param db_engine: database engine
    :return: True if all triggers created
    """

    with db_engine.connect() as conn, conn.begin():
        try:
            conn.execute(text(f"DROP TRIGGER IF EXISTS {TRG_AFTER_MANAGEMENT_UPDATE}"))
            trig_management: str = f"""CREATE DEFINER=`{PROD_LOCAL_DB_USER}`@`%` TRIGGER `{TRG_AFTER_MANAGEMENT_UPDATE}`
                            AFTER UPDATE ON `{MANAGEMENT_TABLE}`
                            FOR EACH ROW BEGIN
                            IF OLD.MANAGER <> new.MANAGER THEN
                                INSERT IGNORE into historical_managers(COMMUNITY,BOARD_SITUS,BOARD_CITY,MANAGER,CONTACT_ADX,CONTACT_PH,ts)
                                VALUES(OLD.COMMUNITY,OLD.BOARD_SITUS,OLD.BOARD_CITY,OLD.MANAGER,OLD.CONTACT_ADX,OLD.CONTACT_PH,CURRENT_TIME(6))
                                ON DUPLICATE KEY UPDATE MANAGER=OLD.MANAGER, COMMUNITY=OLD.COMMUNITY;
                            END IF;
                        END"""

            conn.execute(text(trig_management))
            logger.info(f"\t'{TRG_AFTER_MANAGEMENT_UPDATE}' created")

        except exc.ProgrammingError as e:
            logger.critical(str(e))
            return False

    return True


def all_triggers(db_engine: Engine) -> bool:
    """
    Function creates all table triggers for the local database.

    :param db_engine: database engine
    :return: True if all table triggers created
    """
    created_owners_triggers = owners_table_triggers(db_engine)
    created_rentals_triggers = rentals_table_triggers(db_engine)
    created_management_triggers = management_table_triggers(db_engine)

    return bool(
        all(
            (
                created_owners_triggers,
                created_rentals_triggers,
                created_management_triggers,
            )
        )
    )


if __name__ == "__main__":
    from hoa_insights_surpriseaz.database.config import PROD_LOCAL_DB_URI
    import os
    from sqlalchemy import create_engine

    engine = f"mysql+pymysql://{os.environ['PROD_LOCAL_DB_USER']}:{os.environ['PROD_LOCAL_DB_USER_PASSWORD']}@{os.environ['PROD_LOCAL_DB_HOST']}/{os.environ['PROD_LOCAL_DB_NAME']}"

    print(PROD_LOCAL_DB_URI)
    db = create_engine(PROD_LOCAL_DB_URI)
    print(rentals_table_triggers(db))
