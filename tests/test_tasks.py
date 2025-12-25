import json
from typer.testing import CliRunner
from todoist_cli.main import app
from unittest.mock import MagicMock

runner = CliRunner()


def test_list_tasks(mock_api):
    # Configure mock to avoid recursion issues
    mock_task = MagicMock()
    mock_task.__dict__ = {"id": "123", "content": "Buy milk"}
    mock_api.get_tasks = MagicMock(return_value=[mock_task])

    result = runner.invoke(app, ["tasks", "list"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"] == [{"id": "123", "content": "Buy milk"}]
    mock_api.get_tasks.assert_called_once()


def test_get_task(mock_api):
    mock_task = MagicMock()
    mock_task.__dict__ = {"id": "123", "content": "Buy milk"}
    mock_api.get_task = MagicMock(return_value=mock_task)

    result = runner.invoke(app, ["tasks", "get", "123"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["data"]["id"] == "123"
    mock_api.get_task.assert_called_once_with("123")


def test_create_task(mock_api):
    mock_task = MagicMock()
    mock_task.__dict__ = {"id": "456", "content": "New task", "priority": 1}
    mock_api.add_task = MagicMock(return_value=mock_task)

    result = runner.invoke(app, ["tasks", "create", "New task"])

    assert result.exit_code == 0
    mock_api.add_task.assert_called_once()
    args, kwargs = mock_api.add_task.call_args
    assert kwargs["content"] == "New task"
    assert kwargs["priority"] == 1


def test_update_task(mock_api):
    # According to the SDK docs, update_task returns a boolean, not a Task object
    # Previously the CLI would try to call .__dict__ on this boolean and fail.
    # Now it handles it gracefully via _sanitize.
    mock_api.update_task = MagicMock(return_value=True)

    result = runner.invoke(app, ["tasks", "update", "123", "--content", "Updated"])

    assert result.exit_code == 0
    mock_api.update_task.assert_called_once()
    data = json.loads(result.stdout)
    assert data["data"] is True


def test_close_task(mock_api):
    mock_api.complete_task = MagicMock(return_value=True)

    result = runner.invoke(app, ["tasks", "close", "123"])

    assert result.exit_code == 0
    mock_api.complete_task.assert_called_once_with(task_id="123")
    data = json.loads(result.stdout)
    assert data["data"] is True


def test_uncomplete_task(mock_api):
    mock_api.uncomplete_task = MagicMock(return_value=True)

    result = runner.invoke(app, ["tasks", "uncomplete", "123"])

    assert result.exit_code == 0
    mock_api.uncomplete_task.assert_called_once_with(task_id="123")


def test_delete_task(mock_api):
    mock_api.delete_task = MagicMock(return_value=True)

    result = runner.invoke(app, ["tasks", "delete", "123"])

    assert result.exit_code == 0
    mock_api.delete_task.assert_called_once_with(task_id="123")


def test_list_tasks_with_filter(mock_api):
    """Test that filter parameter uses filter_tasks method."""
    mock_task = MagicMock()
    mock_task.__dict__ = {"id": "123", "content": "Test task"}
    mock_api.filter_tasks = MagicMock(return_value=iter([[mock_task]]))

    result = runner.invoke(app, ["tasks", "list", "--filter", "today"])

    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert "data" in data
    mock_api.filter_tasks.assert_called_once_with(query="today")
