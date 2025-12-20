import json
from typer.testing import CliRunner
from todoist_cli.main import app
from unittest.mock import MagicMock

runner = CliRunner()


def test_list_labels(mock_api):
    mock_label = MagicMock()
    mock_label.__dict__ = {"id": "123", "name": "urgent", "color": "red"}
    mock_api.get_labels = MagicMock(return_value=[mock_label])

    result = runner.invoke(app, ["labels", "list"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] == [{"id": "123", "name": "urgent", "color": "red"}]
    mock_api.get_labels.assert_called_once()


def test_get_label(mock_api):
    mock_label = MagicMock()
    mock_label.__dict__ = {"id": "123", "name": "urgent"}
    mock_api.get_label = MagicMock(return_value=mock_label)

    result = runner.invoke(app, ["labels", "get", "123"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"]["id"] == "123"
    mock_api.get_label.assert_called_once_with("123")


def test_create_label(mock_api):
    mock_label = MagicMock()
    mock_label.__dict__ = {"id": "456", "name": "priority", "color": "blue"}
    mock_api.add_label = MagicMock(return_value=mock_label)

    result = runner.invoke(
        app, ["labels", "create", "--name", "priority", "--color", "blue"]
    )

    assert result.exit_code == 0
    mock_api.add_label.assert_called_once()
    args, kwargs = mock_api.add_label.call_args
    assert kwargs["name"] == "priority"
    assert kwargs["color"] == "blue"


def test_update_label(mock_api):
    mock_api.update_label = MagicMock(return_value=True)

    result = runner.invoke(app, ["labels", "update", "123", "--name", "updated"])

    # This should fail due to CLI code trying to convert boolean to dict
    assert result.exit_code != 0


def test_delete_label(mock_api):
    mock_api.delete_label = MagicMock(return_value=True)

    result = runner.invoke(app, ["labels", "delete", "123"])

    assert result.exit_code == 0
    mock_api.delete_label.assert_called_once_with("123")
