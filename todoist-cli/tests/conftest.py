import pytest
import os
from unittest.mock import MagicMock


@pytest.fixture(autouse=True)
def mock_env(monkeypatch):
    """Ensure TODOIST_API_TOKEN is set for all tests to pass auth checks."""
    monkeypatch.setenv("TODOIST_API_TOKEN", "fake_token_for_testing")


@pytest.fixture(autouse=True)
def mock_api(mocker):
    """
    Globally mocks the TodoistAPI client to prevent any actual network requests.
    This fixture is autouse=True, so it applies to every test automatically.
    """
    # Create a new MagicMock for the API instance
    mock_instance = MagicMock()

    # Mock the TodoistAPI class to return our mock_instance
    mocker.patch("todoist_cli.auth.client.TodoistAPI", return_value=mock_instance)

    # Also access the client through the TodoistClient wrapper
    mock_client = mocker.MagicMock()
    mock_client.client = mock_instance
    mocker.patch("todoist_cli.auth.client.TodoistClient", return_value=mock_client)

    return mock_instance
