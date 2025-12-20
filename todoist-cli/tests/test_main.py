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
    # Clear the token completely
    with mock.patch.dict(os.environ, {}, clear=True):
        try:
            get_client()
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Todoist API token not found" in str(e)
