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


def _sanitize(obj: Any) -> Any:
    """
    Recursively converts non-JSON serializable objects (like SDK models) into
    dictionaries or basic types.
    """
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}

    if isinstance(obj, (str, bytes)):
        return obj

    # Handle iterables (lists, ResultsPaginator, etc.)
    try:
        iter(obj)
        return [_sanitize(item) for item in obj]
    except TypeError:
        pass

    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return _sanitize(obj.to_dict())

    if hasattr(obj, "__dict__"):
        # Filter out internal/private attributes that might cause serialization issues (like RLock)
        return {
            k: _sanitize(v) for k, v in obj.__dict__.items() if not k.startswith("_")
        }

    return obj


def output_success(data: Any, message: str | None = None):
    """
    Prints a successful JSON response to stdout and exits with code 0.

    Args:
        data: The Python object to be JSON-serialized.
        message: An optional human-readable message.
    """
    sanitized_data = _sanitize(data)
    response = CLIResponse(data=sanitized_data, message=message)
    builtins.print(response.model_dump_json(exclude_none=True, by_alias=True))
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
    sanitized_details = _sanitize(details) if details else None
    error_response = CLIError(error=error_message, details=sanitized_details)
    # We want the raw object, not the full CLIResponse wrapper
    builtins.print(
        error_response.model_dump_json(exclude_none=True, by_alias=True),
        file=sys.stdout,
    )
    sys.exit(exit_code)


# This function is no longer needed but keeping as a note:
# print(json.dumps(...), file=sys.stderr) -> This would break json.loads(stdout) for agents.
