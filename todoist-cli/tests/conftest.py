import pytest
from unittest.mock import MagicMock


@pytest.fixture(autouse=True)
def mock_api(mocker):
    """
    Globally mocks the TodoistAPI client to prevent any actual network requests.
    This fixture is autouse=True, so it applies to every test automatically.
    """
    # Create a mock for the API instance
    mock_instance = MagicMock()

    # Mock the TodoistAPI class to return our mock_instance
    # We patch where it is USED, which is todoist_cli.auth.client
    mock_class = mocker.patch(
        "todoist_cli.auth.client.TodoistAPI", return_value=mock_instance
    )

    # Also patch it in the SDK to be safe, though patching the import is usually enough
    # mocker.patch("todoist_api_python.api.TodoistAPI", return_value=mock_instance)

    return mock_instance
