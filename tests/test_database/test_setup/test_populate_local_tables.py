from pathlib import Path
from hoa_insights_surpriseaz.database.config import SEED_PARCELS, SEED_MANAGEMENT
from hoa_insights_surpriseaz.database.setup import (
    populate_local_tables,
)
print(SEED_MANAGEMENT, SEED_PARCELS)
PARCELS_FILE: Path = (
    SEED_PARCELS
)

MANAGEMENT_FILE: Path = (
SEED_MANAGEMENT
)


def test_populate_local_tables(test_create_local_session) -> None:
    parcel_totals: bool = populate_local_tables.parcels(
        db=test_create_local_session, parcel_file=PARCELS_FILE
    )

    assert parcel_totals

    community_totals = populate_local_tables.communities(db=test_create_local_session)
    assert community_totals

    management: bool = populate_local_tables.community_management(
        test_create_local_session, management_file=MANAGEMENT_FILE
    )
    assert management
