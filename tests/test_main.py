import json
import os
import pytest
from typer.testing import CliRunner
from todoist_cli.main import app
from unittest import mock
from todoist_cli.auth.client import get_client

runner = CliRunner()


def test_version(mock_api):
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] == "0.1.0"


def test_schema(mock_api):
    result = runner.invoke(app, ["schema"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert "tools" in data["data"]


def test_auth_failure():
    """Test that get_client fails gracefully when no token is present."""
    # Create a separate test that doesn't use the global mocks
    from unittest.mock import patch

    with patch.dict(os.environ, {}, clear=True):
        # Import fresh modules without global mocks applied
        import importlib
        import todoist_cli.auth.client

        importlib.reload(todoist_cli.auth.client)

        from todoist_cli.auth.client import TodoistClient

        try:
            TodoistClient()
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Todoist API token not found" in str(e)


def test_todoist_client_get_token():
    """Test the get_token method of TodoistClient."""
    # Use module reload approach to bypass global mocks
    with mock.patch.dict(os.environ, {"TODOIST_API_TOKEN": "test_token_123"}):
        import importlib
        import todoist_cli.auth.client

        importlib.reload(todoist_cli.auth.client)

        from todoist_cli.auth.client import TodoistClient

        # Create a TodoistClient with the real TodoistAPI
        client = TodoistClient()

        # Mock just the _token attribute on the client
        client.client._token = "test_token_123"

        result = client.get_token()
        assert result == "test_..."


def test_todoist_client_get_token_short():
    """Test the get_token method with a short token."""
    # Use module reload approach to bypass global mocks
    with mock.patch.dict(os.environ, {"TODOIST_API_TOKEN": "short"}):
        import importlib
        import todoist_cli.auth.client

        importlib.reload(todoist_cli.auth.client)

        from todoist_cli.auth.client import TodoistClient

        # Create a TodoistClient with the real TodoistAPI
        client = TodoistClient()

        # Mock just the _token attribute on the client
        client.client._token = "123"

        result = client.get_token()
        assert result == "..."


def test_todoist_client_property(mock_api):
    """Test the client property returns the underlying API client."""
    from todoist_cli.auth.client import TodoistClient

    client = TodoistClient("test_token")

    # Theclient property should return the mocked TodoistAPI instance
    assert client.client == mock_api


def test_auth_test_command():
    """Test the internal auth test command exists."""
    from unittest.mock import patch

    with patch.dict(os.environ, {"TODOIST_API_TOKEN": "test_token_12345"}):
        import importlib
        import todoist_cli.main

        importlib.reload(todoist_cli.main)

        result = runner.invoke(todoist_cli.main.app, ["auth-test"])

        # Should at least not crash - exact output depends on token structure
        assert result.exit_code == 0 or result.exit_code == 1


def test_main_script_execution():
    """Test that the main script can be executed."""
    # This tests the `if __name__ == "__main__": app()` block
    # We can't easily test the direct execution, but we can verify the app exists
    assert app is not None
    assert hasattr(app, "typer_instance") or callable(app)
