"""Main CLI entry point for the todoist-cli tool."""

from typing import Optional

import typer
from rich import print

from todoist_cli.auth.client import get_client, TodoistClient
from todoist_cli.utils.output import output_error, output_success
from todoist_cli.commands import tasks, projects, sections, comments, labels

# Main app
app = typer.Typer(
    name="todoist",
    help="An Agent-First Todoist CLI with native JSON output and schema introspection.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)


def _get_client_or_exit() -> TodoistClient:
    """
    Helper function to get an authenticated Todoist client.
    Handles authentication errors and exits gracefully.
    """
    try:
        return get_client()
    except ValueError as e:
        output_error(str(e))
        # This line is unreachable but is present to satisfy some static type checkers
        return get_client()  # pragma: no cover


@app.command()
def version():
    """Shows the version of the tool."""
    # Use the success output utility to test it with proper JSON.
    output_success("0.1.0")


@app.command()
def schema():
    """Outputs the full CLI capability as an OpenAI/Claude compatible JSON schema."""
    from .introspection import SCHEMA

    output_success(SCHEMA)


# Add sub-apps
app.add_typer(tasks.app, name="tasks")
app.add_typer(projects.app, name="projects")
app.add_typer(sections.sections_app, name="sections")
app.add_typer(comments.comments_app, name="comments")
app.add_typer(labels.labels_app, name="labels")


@app.command(hidden=True)  # Hidden so it doesn't appear in main help
def auth_test():
    """(Internal) Tests authentication logic."""
    client = _get_client_or_exit()
    token_preview = client.get_token()
    output_success(token_preview)


if __name__ == "__main__":
    app()
