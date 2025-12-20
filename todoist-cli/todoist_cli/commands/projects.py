"""Todoist Projects Commands."""

from typing import Any, Dict, Optional

import typer

from todoist_cli.auth.client import get_client
from todoist_cli.utils.output import output_error, output_success

# Create a sub-app for projects
app = typer.Typer(
    name="projects",
    help="Manage Todoist projects.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)


def _convert_project_to_dict(project_obj) -> Dict[str, Any]:
    """Converts a project object from the SDK to a dictionary for JSON serialization."""
    return project_obj.__dict__


def _get_client_or_error():
    """Helper to get client and handle auth errors in a standard way."""
    try:
        return get_client()
    except ValueError as e:
        output_error(str(e))


@app.command()
def list():
    """List all projects."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        projects = client.client.get_projects()
        output_success([_convert_project_to_dict(p) for p in projects])
    except Exception as e:
        output_error(str(e))


@app.command()
def get(project_id: str):
    """Get a single project by its ID."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        project = client.client.get_project(project_id)
        output_success(_convert_project_to_dict(project))
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Project with ID '{project_id}' not found.")
        else:
            output_error(str(e))


@app.command()
def create(
    name: str,
    color: Optional[str] = typer.Option(
        None, "--color", help="The color of the project icon."
    ),
    parent_id: Optional[str] = typer.Option(
        None, "--parent-id", help="Parent project ID."
    ),
):
    """Create a new project."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        params = {"name": name}
        if color:
            params["color"] = color
        if parent_id:
            params["parent_id"] = parent_id

        project = client.client.add_project(**params)
        output_success(_convert_project_to_dict(project))
    except Exception as e:
        output_error(str(e))


@app.command()
def update(
    project_id: str,
    name: Optional[str] = typer.Option(None, "--name", help="New project name."),
    color: Optional[str] = typer.Option(
        None, "--color", help="New color of the project icon."
    ),
    is_favorite: Optional[bool] = typer.Option(
        None,
        "--is-favorite/--no-is-favorite",
        help="Whether the project is a favorite.",
    ),
):
    """Update an existing project."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        params = {}
        if name is not None:
            params["name"] = name
        if color is not None:
            params["color"] = color
        if is_favorite is not None:
            params["is_favorite"] = is_favorite

        if not params:
            output_error("No update parameters provided. Use at least one option.")
            return

        project = client.client.update_project(project_id=project_id, **params)
        output_success(_convert_project_to_dict(project))
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Project with ID '{project_id}' not found.")
        else:
            output_error(str(e))


@app.command()
def archive(project_id: str):
    """Archive a project (hides it)."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        # The SDK returns None, so we check for an exception
        client.client.archive_project(project_id)
        output_success(True, message=f"Project '{project_id}' archived.")
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Project with ID '{project_id}' not found.")
        else:
            output_error(str(e))


@app.command()
def unarchive(project_id: str):
    """Unarchive a project (makes it active again)."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        client.client.unarchive_project(project_id)
        output_success(True, message=f"Project '{project_id}' unarchived.")
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Project with ID '{project_id}' not found.")
        else:
            output_error(str(e))


@app.command()
def delete(project_id: str):
    """Delete a project permanently."""
    client = _get_client_or_error()
    if not client:
        return

    try:
        success = client.client.delete_project(project_id)
        if success:
            output_success(True, message=f"Project '{project_id}' deleted.")
        else:
            output_error(f"Failed to delete project '{project_id}'.")
    except Exception as e:
        if "not found" in str(e).lower():
            output_error(f"Project with ID '{project_id}' not found.")
        else:
            output_error(str(e))
