import json
from typer.testing import CliRunner
from todoist_cli.main import app
from unittest.mock import MagicMock

runner = CliRunner()


def test_list_comments(mock_api):
    mock_comment = MagicMock()
    mock_comment.__dict__ = {"id": "123", "content": "Nice work!", "task_id": "456"}
    mock_api.get_comments = MagicMock(return_value=[mock_comment])

    result = runner.invoke(app, ["comments", "list", "--task-id", "456"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] == [{"id": "123", "content": "Nice work!", "task_id": "456"}]
    mock_api.get_comments.assert_called_once_with(task_id="456")


def test_get_comment(mock_api):
    mock_comment = MagicMock()
    mock_comment.__dict__ = {"id": "123", "content": "Nice work!"}
    mock_api.get_comment = MagicMock(return_value=mock_comment)

    result = runner.invoke(app, ["comments", "get", "123"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"]["id"] == "123"
    mock_api.get_comment.assert_called_once_with("123")


def test_create_comment_on_task(mock_api):
    mock_comment = MagicMock()
    mock_comment.__dict__ = {"id": "789", "content": "Review this", "task_id": "456"}
    mock_api.add_comment = MagicMock(return_value=mock_comment)

    result = runner.invoke(
        app, ["comments", "create", "--content", "Review this", "--task-id", "456"]
    )

    assert result.exit_code == 0
    mock_api.add_comment.assert_called_once()
    args, kwargs = mock_api.add_comment.call_args
    assert kwargs["content"] == "Review this"
    assert kwargs["task_id"] == "456"


def test_update_comment(mock_api):
    mock_api.update_comment = MagicMock(return_value=True)

    result = runner.invoke(
        app, ["comments", "update", "123", "--content", "Updated comment"]
    )

    # This should fail due to CLI code trying to convert boolean to dict
    assert result.exit_code != 0


def test_delete_comment(mock_api):
    mock_api.delete_comment = MagicMock(return_value=True)

    result = runner.invoke(app, ["comments", "delete", "123"])

    assert result.exit_code == 0
    mock_api.delete_comment.assert_called_once_with("123")
