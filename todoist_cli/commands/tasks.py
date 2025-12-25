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


def _get_client_or_error():
    """Helper to get client and handle auth errors in a standard way."""
    try:
        return get_client()
    except ValueError as e:
        output_error(str(e))


@app.command(name="list")
def list_tasks(
    project_id: Optional[str] = typer.Option(
        None, "--project-id", help="Filter by project ID."
    ),
    section_id: Optional[str] = typer.Option(
        None, "--section-id", help="Filter by section ID."
    ),
    label: Optional[str] = typer.Option(None, "--label", help="Filter by label name."),
    filter_query: Optional[str] = typer.Option(
        None, "--filter", help="Filter by any supported filter."
    ),
    lang: Optional[str] = typer.Option(None, "--lang", help="Language for the filter."),
):
    """List all active tasks, with optional filters."""
    client = _get_client_or_error()
    if not client:
        return  # Exits on error

    try:
        # Use filter_tasks for string-based queries, get_tasks for specific filters
        if filter_query:
            # Use string-based filtering
            params = {}
            if lang:
                params["lang"] = lang

            tasks = client.client.filter_tasks(query=filter_query, **params)
        else:
            # Use specific filter parameters
            params = {}
            if project_id:
                params["project_id"] = project_id
            if section_id:
                params["section_id"] = section_id
            if label:
                params["label"] = label

            tasks = client.client.get_tasks(**params)

        # Both methods return Iterator[list[Task]], so we need to flatten the result
        try:
            all_tasks = []
            for task_batch in tasks:
                # Try both list type and check if it's iterable
                if isinstance(task_batch, list):
                    all_tasks.extend(task_batch)
                elif hasattr(task_batch, "__iter__") and not isinstance(
                    task_batch, (str, bytes)
                ):
                    # Handle other iterable container types
                    all_tasks.extend(task_batch)
                else:
                    # Handle single items
                    all_tasks.append(task_batch)

            output_success(all_tasks)
        except Exception as conversion_error:
            output_error(f"Unable to process task data: {conversion_error}")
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
        output_success(task)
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
    description: Optional[str] = typer.Option(
        None, "--description", help="Task description."
    ),
    labels: Optional[str] = typer.Option(
        None, "--labels", help="Comma-separated list of label names."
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
        if description:
            params["description"] = description
        if labels:
            params["labels"] = [l.strip() for l in labels.split(",")]
        if due_string:
            params["due_string"] = due_string
        if due_lang:
            params["due_lang"] = due_lang

        task = client.client.add_task(**params)
        output_success(task)
    except Exception as e:
        output_error(str(e))


@app.command()
def update(
    task_id: str,
    content: Optional[str] = typer.Option(None, "--content", help="New task content."),
    description: Optional[str] = typer.Option(
        None, "--description", help="New task description."
    ),
    labels: Optional[str] = typer.Option(
        None, "--labels", help="New comma-separated list of label names."
    ),
    due_string: Optional[str] = typer.Option(
        None, "--due-string", help="New human readable due date."
    ),
    due_lang: Optional[str] = typer.Option(
        None, "--due-lang", help="2-letter code for due_string language."
    ),
    priority: Optional[int] = typer.Option(
        None, "--priority", clamp=True, min=1, max=4, help="New priority from 1 to 4."
    ),
    section_id: Optional[str] = typer.Option(
        None, "--section-id", help="New section ID."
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
        if description is not None:
            params["description"] = description
        if labels is not None:
            if labels.strip() == "":
                params["labels"] = []
            else:
                params["labels"] = [l.strip() for l in labels.split(",")]
        if due_string is not None:
            params["due_string"] = due_string
        if due_lang is not None:
            params["due_lang"] = due_lang
        if priority is not None:
            params["priority"] = priority
        if section_id is not None:
            params["section_id"] = section_id

        if not params:
            output_error("No update parameters provided. Use at least one option.")
            return

        task = client.client.update_task(task_id=task_id, **params)
        output_success(task)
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
def move(
    task_id: str,
    project_id: Optional[str] = typer.Option(
        None, "--project-id", help="New project ID."
    ),
    section_id: Optional[str] = typer.Option(
        None, "--section-id", help="New section ID."
    ),
    parent_id: Optional[str] = typer.Option(
        None, "--parent-id", help="New parent task ID."
    ),
):
    """Move a task to a different project, section, or parent."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        success = client.client.move_task(
            task_id=task_id,
            project_id=project_id,
            section_id=section_id,
            parent_id=parent_id,
        )
        if success:
            output_success(True, message=f"Task '{task_id}' moved successfully.")
        else:
            output_error(f"Failed to move task '{task_id}'.")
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
