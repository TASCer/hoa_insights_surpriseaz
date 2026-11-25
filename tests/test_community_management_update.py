import pytest
from hoa_insights_surpriseaz.main import community_management_update


@pytest.mark.skip(
    "JAVA / func exceptions. Split off from main into own module get_community_management"
)
def test_get_management_update() -> None:
    data_file = community_management_update()
    print(data_file)

    assert data_file
