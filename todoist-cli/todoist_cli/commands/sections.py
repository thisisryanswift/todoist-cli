"""Todoist sections command."""

import typer
from typing import Optional

from todoist_cli.auth.client import get_client
from todoist_cli.utils.output import output_success, output_error


# Create a new Typer app for sections
sections_app = typer.Typer(help="Manage Todoist sections.")


@sections_app.command(name="list")
def list_sections(
    project_id: Optional[str] = typer.Argument(None, help="Filter by project ID."),
):
    """List all sections, optionally filtered by project."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        if project_id:
            sections = client.client.get_sections(project_id=project_id)
        else:
            sections = client.client.get_sections()
        sections_data = [section.__dict__ for section in sections]
        output_success(sections_data)
    except Exception as e:
        output_error(str(e))


@sections_app.command(name="get")
def get_section(section_id: str = typer.Argument(..., help="The ID of the section.")):
    """Get a single section by its ID."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        section = client.client.get_section(section_id)
        output_success(section.__dict__)
    except Exception as e:
        output_error(str(e))


@sections_app.command(name="create")
def create_section(
    name: str = typer.Option(..., "--name", "-n", help="The name of the section."),
    project_id: str = typer.Option(..., "--project-id", "-p", help="Project ID."),
    order: Optional[int] = typer.Option(None, "--order", "-o", help="Section order."),
):
    """Create a new section."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        result = client.client.add_section(
            name=name, project_id=project_id, order=order
        )
        output_success(result.__dict__)
    except Exception as e:
        output_error(str(e))


@sections_app.command(name="update")
def update_section(
    section_id: str = typer.Argument(..., help="The ID of the section to update."),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="New section name."),
    order: Optional[int] = typer.Option(
        None, "--order", "-o", help="New section order."
    ),
):
    """Update an existing section."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        update_args = {}
        if name is not None:
            update_args["name"] = name
        if order is not None:
            update_args["order"] = order

        result = client.client.update_section(section_id, **update_args)
        output_success(result.__dict__)
    except Exception as e:
        output_error(str(e))


@sections_app.command(name="delete")
def delete_section(
    section_id: str = typer.Argument(..., help="The ID of the section."),
):
    """Delete a section."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        client.client.delete_section(section_id)
        output_success({"deleted": section_id})
    except Exception as e:
        output_error(str(e))


if __name__ == "__main__":
    sections_app()
