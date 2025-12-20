"""Todoist comments command."""

import typer
from typing import Optional

from todoist_cli.auth.client import get_client
from todoist_cli.utils.output import output_success, output_error


# Create a new Typer app for comments
comments_app = typer.Typer(help="Manage Todoist comments.")


@comments_app.command(name="list")
def list_comments(
    project_id: Optional[str] = typer.Option(
        None, "--project-id", help="Filter by project ID."
    ),
    task_id: Optional[str] = typer.Option(None, "--task-id", help="Filter by task ID."),
):
    """List all comments, optionally filtered by project or task."""
    if not project_id and not task_id:
        output_error("Either --project-id or --task-id must be provided")
        return

    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        if project_id:
            comments = client.client.get_comments(project_id=project_id)
        else:
            comments = client.client.get_comments(task_id=task_id)
        comments_data = [comment.__dict__ for comment in comments]
        output_success(comments_data)
    except Exception as e:
        output_error(str(e))


@comments_app.command(name="get")
def get_comment(comment_id: str = typer.Argument(..., help="The ID of the comment.")):
    """Get a single comment by its ID."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        comment = client.client.get_comment(comment_id)
        output_success(comment.__dict__)
    except Exception as e:
        output_error(str(e))


@comments_app.command(name="create")
def create_comment(
    content: str = typer.Option(..., "--content", "-c", help="The comment content."),
    task_id: Optional[str] = typer.Option(
        None, "--task-id", "-t", help="Task ID to comment on."
    ),
    project_id: Optional[str] = typer.Option(
        None, "--project-id", "-p", help="Project ID to comment on."
    ),
):
    """Create a new comment."""
    if not task_id and not project_id:
        output_error("Either --task-id or --project-id must be provided")
        return

    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        if task_id:
            result = client.client.add_comment(task_id=task_id, content=content)
        else:
            result = client.client.add_comment(project_id=project_id, content=content)
        output_success(result.__dict__)
    except Exception as e:
        output_error(str(e))


@comments_app.command(name="update")
def update_comment(
    comment_id: str = typer.Argument(..., help="The ID of the comment to update."),
    content: Optional[str] = typer.Option(
        None, "--content", "-c", help="New comment content."
    ),
):
    """Update an existing comment."""
    if content is None:
        output_error("--content is required for update")
        return

    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        result = client.client.update_comment(comment_id, content=content)
        output_success(result.__dict__)
    except Exception as e:
        output_error(str(e))


@comments_app.command(name="delete")
def delete_comment(
    comment_id: str = typer.Argument(..., help="The ID of the comment."),
):
    """Delete a comment."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        client.client.delete_comment(comment_id)
        output_success({"deleted": comment_id})
    except Exception as e:
        output_error(str(e))


if __name__ == "__main__":
    comments_app()
