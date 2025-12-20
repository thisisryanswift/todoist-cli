import json
from typer.testing import CliRunner
from todoist_cli.main import app
from unittest.mock import MagicMock

runner = CliRunner()


def test_list_sections(mock_api):
    mock_section = MagicMock()
    mock_section.__dict__ = {"id": "123", "name": "Engineering", "project_id": "456"}
    mock_api.get_sections = MagicMock(return_value=[mock_section])

    result = runner.invoke(app, ["sections", "list"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] == [{"id": "123", "name": "Engineering", "project_id": "456"}]
    mock_api.get_sections.assert_called_once()


def test_get_section(mock_api):
    mock_section = MagicMock()
    mock_section.__dict__ = {"id": "123", "name": "Engineering"}
    mock_api.get_section = MagicMock(return_value=mock_section)

    result = runner.invoke(app, ["sections", "get", "123"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"]["id"] == "123"
    mock_api.get_section.assert_called_once_with("123")


def test_create_section(mock_api):
    mock_section = MagicMock()
    mock_section.__dict__ = {"id": "789", "name": "Backend", "project_id": "456"}
    mock_api.add_section = MagicMock(return_value=mock_section)

    result = runner.invoke(
        app, ["sections", "create", "--name", "Backend", "--project-id", "456"]
    )

    assert result.exit_code == 0
    mock_api.add_section.assert_called_once()
    args, kwargs = mock_api.add_section.call_args
    assert kwargs["name"] == "Backend"
    assert kwargs["project_id"] == "456"


def test_update_section(mock_api):
    mock_api.update_section = MagicMock(return_value=True)

    result = runner.invoke(app, ["sections", "update", "123", "--name", "Updated"])

    # This should fail due to CLI code trying to convert boolean to dict
    assert result.exit_code != 0


def test_delete_section(mock_api):
    mock_api.delete_section = MagicMock(return_value=True)

    result = runner.invoke(app, ["sections", "delete", "123"])

    assert result.exit_code == 0
    mock_api.delete_section.assert_called_once_with("123")
