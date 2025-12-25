import os
from typing import Optional

from todoist_api_python.api import TodoistAPI


class TodoistClient:
    """A wrapper for the TodoistAPI client with error handling for authentication."""

    def __init__(self, token: Optional[str] = None):
        """
        Initializes the TodoistAPI client.

        Args:
            token: The Todoist API token. If not provided, it's read from the
                   TODOIST_API_TOKEN environment variable.

        Raises:
            ValueError: If no token is provided or found in the environment.
        """
        api_token = token or os.getenv("TODOIST_API_TOKEN")
        if not api_token:
            raise ValueError(
                "Todoist API token not found. Please set the TODOIST_API_TOKEN "
                "environment variable or provide a token directly."
            )
        self._client = TodoistAPI(api_token)

    @property
    def client(self) -> TodoistAPI:
        """Returns the underlying TodoistAPI client instance."""
        return self._client

    def get_token(self) -> str:
        """Returns the token used for authentication (masked)."""
        # NOTE: We access the private _token attribute. The official SDK does not
        # expose the token publicly. This is a calculated risk to provide a
        # token preview function. This implementation should be monitored
        # for breaking changes in future versions of todoist-api-python.
        return self.client._token[:5] + "..." if len(self.client._token) > 5 else "..."


def get_client() -> TodoistClient:
    """
    Convenience function to get a pre-configured TodoistClient instance.
    This is the primary way to get a client for use in the application.

    Returns:
        An initialized TodoistClient.

    Raises:
        ValueError: If the API token is not set.
    """
    return TodoistClient()
