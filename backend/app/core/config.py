from typing import List


TAGS_METADATA = [
    {
        "name": "Health",
        "description": "Health check and basic service information.",
    }
]

API_METADATA = {
    "title": "AI Business Email Assistant Backend",
    "description": (
        "Backend service for the AI Business Email Assistant. "
        "Provides health checks and a clean startup entrypoint."
    ),
    "version": "0.1.0",
    "openapi_tags": TAGS_METADATA,
}
