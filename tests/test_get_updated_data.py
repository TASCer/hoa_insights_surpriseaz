# TODO data not there? timing? do a refresh?
import pytest
from dotenv import load_dotenv

from conftest import get_updates
from hoa_insights_surpriseaz.database import get_updated_parcel_data

load_dotenv()


@pytest.mark.order(-1)
def test_get_updates_db(get_updates) -> None:
    new_owners, old_owners, new_sales, old_sales, old_rentals = get_updates

    print("OWNERS", new_owners[0][0])
    print("SALES", new_sales[0][0])

    assert len(old_rentals) == 1
    assert len(new_owners) == 4
    assert len(new_sales) == 4
    assert len(old_owners) == 4
    assert len(old_sales) == 4
