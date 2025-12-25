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

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] is True


def test_delete_comment(mock_api):
    mock_api.delete_comment = MagicMock(return_value=True)

    result = runner.invoke(app, ["comments", "delete", "123"])

    assert result.exit_code == 0
    mock_api.delete_comment.assert_called_once_with("123")


def test_comments_list_with_task_id(mock_api):
    """Test list comments filtered by task ID."""
    mock_comment = MagicMock()
    mock_comment.__dict__ = {"id": "123", "content": "Test comment"}
    mock_api.get_comments = MagicMock(return_value=[mock_comment])

    result = runner.invoke(app, ["comments", "list", "--task-id", "456"])

    assert result.exit_code == 0
    mock_api.get_comments.assert_called_once_with(task_id="456")


def test_comments_list_with_project_id(mock_api):
    """Test list comments filtered by project ID."""
    mock_comment = MagicMock()
    mock_comment.__dict__ = {"id": "123", "content": "Test comment"}
    mock_api.get_comments = MagicMock(return_value=[mock_comment])

    result = runner.invoke(app, ["comments", "list", "--project-id", "789"])

    assert result.exit_code == 0
    mock_api.get_comments.assert_called_once_with(project_id="789")


def test_create_comment_on_project(mock_api):
    """Test create comment on a project."""
    mock_comment = MagicMock()
    mock_comment.__dict__ = {"id": "123", "content": "Project comment"}
    mock_api.add_comment = MagicMock(return_value=mock_comment)

    result = runner.invoke(
        app,
        ["comments", "create", "--content", "Project comment", "--project-id", "789"],
    )

    assert result.exit_code == 0
    mock_api.add_comment.assert_called_once_with(
        content="Project comment", project_id="789"
    )


def test_create_comment_validation_error(mock_api):
    """Test create comment validation when neither task nor project ID provided."""
    result = runner.invoke(
        app, ["comments", "create", "--content", "No target comment"]
    )

    # Validation errors should exit with code 1 but still output JSON
    assert result.exit_code == 1
    data = json.loads(result.stdout)
    assert "error" in data
    assert "Either --task-id or --project-id must be provided" in data["error"]
