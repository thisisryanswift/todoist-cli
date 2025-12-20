"""Todoist labels command."""

import typer
from typing import Optional

from todoist_cli.auth.client import get_client
from todoist_cli.utils.output import output_success, output_error


# Create a new Typer app for labels
labels_app = typer.Typer(help="Manage Todoist labels.")


@labels_app.command(name="list")
def list_labels():
    """List all labels."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        labels = client.client.get_labels()
        labels_data = [label.__dict__ for label in labels]
        output_success(labels_data)
    except Exception as e:
        output_error(str(e))


@labels_app.command(name="get")
def get_label(label_id: str = typer.Argument(..., help="The ID of the label.")):
    """Get a single label by its ID."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        label = client.client.get_label(label_id)
        output_success(label.__dict__)
    except Exception as e:
        output_error(str(e))


@labels_app.command(name="create")
def create_label(
    name: str = typer.Option(..., "--name", "-n", help="The name of the label."),
    color: Optional[str] = typer.Option(
        None, "--color", "-c", help="The color of the label (hex code)."
    ),
    item_order: Optional[int] = typer.Option(
        None, "--order", "-o", help="The order of the label."
    ),
):
    """Create a new label."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        result = client.client.add_label(name=name, color=color, item_order=item_order)
        output_success(result.__dict__)
    except Exception as e:
        output_error(str(e))


@labels_app.command(name="update")
def update_label(
    label_id: str = typer.Argument(..., help="The ID of the label to update."),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="New label name."),
    color: Optional[str] = typer.Option(
        None, "--color", "-c", help="New color of the label (hex code)."
    ),
    item_order: Optional[int] = typer.Option(
        None, "--order", "-o", help="New order of the label."
    ),
):
    """Update an existing label."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        update_args = {}
        if name is not None:
            update_args["name"] = name
        if color is not None:
            update_args["color"] = color
        if item_order is not None:
            update_args["item_order"] = item_order

        result = client.client.update_label(label_id, **update_args)
        output_success(result.__dict__)
    except Exception as e:
        output_error(str(e))


@labels_app.command(name="delete")
def delete_label(label_id: str = typer.Argument(..., help="The ID of the label.")):
    """Delete a label."""
    try:
        client = get_client()
    except ValueError as e:
        output_error(str(e))
        return

    try:
        client.client.delete_label(label_id)
        output_success({"deleted": label_id})
    except Exception as e:
        output_error(str(e))


if __name__ == "__main__":
    labels_app()
