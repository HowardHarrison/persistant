"""Health-check DTO."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class HealthStatus:
    """Application health snapshot returned by the health use case.

    Attributes:
        status: Overall health label (e.g. ``ok``).
        app_name: Configured application name.
        environment: Current deployment environment.
        version: Package version string.
    """

    status: str
    app_name: str
    environment: str
    version: str
