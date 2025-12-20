import json
import sys
from typing import Any, Dict

# NOTE: We explicitly use Python's built-in print, not rich.print,
# to ensure our JSON output is never decorated with ANSI color codes.
# This is critical for machine-readability.
import builtins

from pydantic import BaseModel


class CLIError(BaseModel):
    """Standard error response model for the CLI."""

    error: str
    details: Dict[str, Any] | None = None


class CLIResponse(BaseModel):
    """A wrapper for successful responses, ensuring they are JSON serializable."""

    data: Any
    message: str | None = None


def output_success(data: Any, message: str | None = None):
    """
    Prints a successful JSON response to stdout and exits with code 0.

    Args:
        data: The Python object to be JSON-serialized.
        message: An optional human-readable message.
    """
    response = CLIResponse(data=data, message=message)
    json_output = response.model_dump(exclude_none=True, by_alias=True)
    builtins.print(json.dumps(json_output, indent=None))
    sys.exit(0)


def output_error(
    error_message: str, details: Dict[str, Any] | None = None, exit_code: int = 1
):
    """
    Prints a standardized JSON error to stdout and exits.

    Args:
        error_message: A string describing the error.
        details: An optional dictionary with more error context.
        exit_code: The process exit code (defaults to 1).
    """
    error_response = CLIError(error=error_message, details=details)
    # We want the raw object, not the full CLIResponse wrapper
    json_output = error_response.model_dump(exclude_none=True, by_alias=True)
    builtins.print(json.dumps(json_output, indent=None), file=sys.stdout)
    sys.exit(exit_code)


# This function is no longer needed but keeping as a note:
# print(json.dumps(...), file=sys.stderr) -> This would break json.loads(stdout) for agents.
