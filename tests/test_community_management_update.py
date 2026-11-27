import pytest

from hoa_insights_surpriseaz.main import process_management_data


@pytest.mark.skip(
    "JAVA / func exceptions. Split off from main into own module get_community_management"
)
def test_get_management_update() -> None:
    data_file = process_management_data.get_new()
    print(data_file)

    assert data_file
