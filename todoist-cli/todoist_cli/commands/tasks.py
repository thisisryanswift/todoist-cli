"""Todoist Tasks Commands."""

import sys
from typing import Any, Dict, Optional

import typer
from rich import print  # For help text, not for data output

from todoist_cli.auth.client import get_client
from todoist_cli.utils.output import output_error, output_success

# Create a sub-app for tasks
app = typer.Typer(
    name="tasks",
    help="Manage Todoist tasks.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)


def _convert_task_to_dict(task_obj) -> Dict[str, Any]:
    """Converts a task object from the SDK to a dictionary for JSON serialization."""
    return task_obj.__dict__


def _get_client_or_error():
    """Helper to get client and handle auth errors in a standard way."""
    try:
        return get_client()
    except ValueError as e:
        output_error(str(e))


@app.command()
def list(
    project_id: Optional[str] = typer.Option(
        None, "--project-id", help="Filter by project ID."
    ),
    section_id: Optional[str] = typer.Option(
        None, "--section-id", help="Filter by section ID."
    ),
    label: Optional[str] = typer.Option(None, "--label", help="Filter by label name."),
    filter: Optional[str] = typer.Option(
        None, "--filter", help="Filter by any supported filter."
    ),
    lang: Optional[str] = typer.Option(None, "--lang", help="Language for the filter."),
):
    """List all active tasks, with optional filters."""
    client = _get_client_or_error()
    if not client:
        return  # Exits on error

    try:
        params = {}
        if project_id:
            params["project_id"] = project_id
        if section_id:
            params["section_id"] = section_id
        if label:
            params["label"] = label
        if filter:
            params["filter"] = filter
        if lang:
            params["lang"] = lang

        tasks = client.client.get_tasks(**params)
        output_success([_convert_task_to_dict(task) for task in tasks])
    except Exception as e:
        output_error(str(e))


@app.command()
def get(task_id: str):
    """Get a single task by its ID."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        task = client.client.get_task(task_id)
        output_success(_convert_task_to_dict(task))
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Task with ID '{task_id}' not found.")
        else:
            output_error(str(e))


@app.command()
def create(
    content: str,
    project_id: Optional[str] = typer.Option(
        None, "--project-id", help="Task project ID."
    ),
    due_string: Optional[str] = typer.Option(
        None, "--due-string", help="Human readable due date (e.g., 'tomorrow')."
    ),
    due_lang: Optional[str] = typer.Option(
        None, "--due-lang", help="2-letter code for due_string language."
    ),
    priority: int = typer.Option(
        1,
        "--priority",
        clamp=True,
        min=1,
        max=4,
        help="Priority from 1 (normal) to 4 (urgent).",
    ),
):
    """Create a new task."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        params = {"content": content, "priority": priority}
        if project_id:
            params["project_id"] = project_id
        if due_string:
            params["due_string"] = due_string
        if due_lang:
            params["due_lang"] = due_lang

        task = client.client.add_task(**params)
        output_success(_convert_task_to_dict(task))
    except Exception as e:
        output_error(str(e))


@app.command()
def update(
    task_id: str,
    content: Optional[str] = typer.Option(None, "--content", help="New task content."),
    due_string: Optional[str] = typer.Option(
        None, "--due-string", help="New human readable due date."
    ),
    due_lang: Optional[str] = typer.Option(
        None, "--due-lang", help="2-letter code for due_string language."
    ),
    priority: Optional[int] = typer.Option(
        None, "--priority", clamp=True, min=1, max=4, help="New priority from 1 to 4."
    ),
):
    """Update an existing task."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        params = {}
        if content is not None:
            params["content"] = content
        if due_string is not None:
            params["due_string"] = due_string
        if due_lang is not None:
            params["due_lang"] = due_lang
        if priority is not None:
            params["priority"] = priority

        if not params:
            output_error("No update parameters provided. Use at least one option.")
            return

        task = client.client.update_task(task_id=task_id, **params)
        output_success(_convert_task_to_dict(task))
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Task with ID '{task_id}' not found.")
        else:
            output_error(str(e))


@app.command()
def close(task_id: str):
    """Close (complete) a task."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        success = client.client.complete_task(task_id=task_id)
        if success:
            output_success(True, message=f"Task '{task_id}' marked as complete.")
        else:
            output_error(f"Failed to close task '{task_id}'.")
    except Exception as e:
        output_error(str(e))


@app.command()
def uncomplete(task_id: str):
    """Reopen a previously completed task."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        success = client.client.uncomplete_task(task_id=task_id)
        if success:
            output_success(True, message=f"Task '{task_id}' has been reopened.")
        else:
            output_error(f"Failed to reopen task '{task_id}'.")
    except Exception as e:
        output_error(str(e))


@app.command()
def delete(task_id: str):
    """Delete a task."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        success = client.client.delete_task(task_id=task_id)
        if success:
            output_success(True, message=f"Task '{task_id}' deleted.")
        else:
            output_error(f"Failed to delete task '{task_id}'.")
    except Exception as e:
        output_error(str(e))
