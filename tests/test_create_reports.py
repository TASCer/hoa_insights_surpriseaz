import pytest

from hoa_insights_surpriseaz.create_reports import unregistered_rentals


@pytest.mark.order(-2)
def test_unregistered_rentals(get_updates):
    _, _, _, _, old_rentals = get_updates
    unregistered_rentals(old_rentals)
    assert len(old_rentals) == 1
