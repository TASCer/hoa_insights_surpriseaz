import logging
from logging import Logger

from sqlalchemy import Engine, exc
from sqlalchemy_utils import create_database, database_exists

from hoa_insights_surpriseaz.database import models_local
from hoa_insights_surpriseaz.database.setup import (
    create_local_procs,
    create_local_triggers,
    create_local_views,
)

logger: Logger = logging.getLogger(__name__)


def create(engine: Engine) -> bool:
    """
    Function creates the local database.

    :param engine: database engine
    :return: True if database created
    """

    logger.info(f"CREATING DATABASE '{engine.url.database}' ON: '{engine.url.host}'")
    try:
        if not database_exists(engine.url):
            create_database(engine.url)

    except (exc.SQLAlchemyError, exc.OperationalError) as e:
        logger.critical(str(e))
        return False

    models_local.Base.metadata.create_all(engine)
    triggers: bool = create_local_triggers.all_triggers(engine)
    views: bool = create_local_views.all_views(engine)
    stored_proc: bool = create_local_procs.all_procs(engine)
    if all((triggers, views, stored_proc)):
        logger.info("DATABASE CREATED")
        return True

    else:
        return False
