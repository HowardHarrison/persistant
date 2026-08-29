"""Health endpoint response schema."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """HTTP representation of application health.

    Attributes:
        status: Overall health label.
        app_name: Application name.
        environment: Deployment environment.
        version: Package version.
    """

    status: str = Field(..., description="Overall health label")
    app_name: str = Field(..., description="Application name")
    environment: str = Field(..., description="Deployment environment")
    version: str = Field(..., description="Package version")
