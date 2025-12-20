"""A hardcoded, stable OpenAI-compatible schema for the Todoist CLI."""

SCHEMA = {
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "version",
                "description": "Shows the version of the tool.",
                "parameters": {"type": "object", "properties": {}, "type": "object"},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-list",
                "description": "List all active tasks, with optional filters.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "project_id": {
                            "description": "Filter by project ID.",
                            "type": "string",
                        },
                        "section_id": {
                            "description": "Filter by section ID.",
                            "type": "string",
                        },
                        "label": {
                            "description": "Filter by label name.",
                            "type": "string",
                        },
                        "filter": {
                            "description": "Filter by any supported filter.",
                            "type": "string",
                        },
                        "lang": {
                            "description": "Language for the filter.",
                            "type": "string",
                        },
                    },
                    "type": "object",
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-get",
                "description": "Get a single task by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "description": "The ID of the task to retrieve.",
                            "type": "string",
                        },
                    },
                    "required": ["task_id"],
                    "type": "object",
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-create",
                "description": "Create a new task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {
                            "description": "The content of the task.",
                            "type": "string",
                        },
                        "project_id": {
                            "description": "Task project ID.",
                            "type": "string",
                        },
                        "due_string": {
                            "description": "Human readable due date (e.g., 'tomorrow').",
                            "type": "string",
                        },
                        "due_lang": {
                            "description": "2-letter code for due_string language.",
                            "type": "string",
                        },
                        "priority": {
                            "description": "Priority from 1 (normal) to 4 (urgent).",
                            "type": "integer",
                            "default": 1,
                        },
                    },
                    "required": ["content"],
                    "type": "object",
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-update",
                "description": "Update an existing task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "description": "The ID of the task to update.",
                            "type": "string",
                        },
                        "content": {
                            "description": "New task content.",
                            "type": "string",
                        },
                        "due_string": {
                            "description": "New human readable due date.",
                            "type": "string",
                        },
                        "due_lang": {
                            "description": "2-letter code for due_string language.",
                            "type": "string",
                        },
                        "priority": {
                            "description": "New priority from 1 to 4.",
                            "type": "integer",
                        },
                    },
                    "required": ["task_id"],
                    "type": "object",
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-close",
                "description": "Close (complete) a task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "description": "The ID of the task to close.",
                            "type": "string",
                        },
                    },
                    "required": ["task_id"],
                    "type": "object",
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-uncomplete",
                "description": "Reopen a previously completed task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "description": "The ID of the task to reopen.",
                            "type": "string",
                        },
                    },
                    "required": ["task_id"],
                    "type": "object",
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "tasks-delete",
                "description": "Delete a task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "description": "The ID of the task to delete.",
                            "type": "string",
                        },
                    },
                    "required": ["task_id"],
                    "type": "object",
                },
            },
        },
    ]
}
