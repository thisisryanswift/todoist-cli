import json
import os
import pytest
from typer.testing import CliRunner
from todoist_cli.main import app
from unittest import mock

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] == "0.1.0"


def test_schema():
    result = runner.invoke(app, ["schema"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert "tools" in data["data"]


def test_auth_failure():
    """Test that commands fail gracefully when no token is present."""
    # Ensure TODOIST_API_TOKEN is not set
    with mock.patch.dict(os.environ, {}, clear=True):
        # We use a command that requires auth, like 'tasks list'
        result = runner.invoke(app, ["tasks", "list"])
        assert result.exit_code == 1

        # Verify JSON output
        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Output was not valid JSON: {result.stdout}")

        assert "error" in data
        assert "Todoist API token not found" in data["error"]
