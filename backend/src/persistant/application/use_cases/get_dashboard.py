"""Load the authenticated user's dashboard overview."""

from persistant.application.dto.dashboard import DashboardResult
from persistant.application.resolve_user import resolve_user_id
from persistant.domain.exceptions import UnauthenticatedError
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


class GetDashboardUseCase:
    """Build the dashboard payload for the caller.

    MVP returns display name with empty/zero metrics until domain data exists.

    Args:
        users: User repository.
        sessions: Session repository.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions

    async def execute(self, access_token: str) -> DashboardResult:
        """Resolve the user and return a dashboard snapshot.

        Args:
            access_token: Bearer token from the Authorization header.

        Returns:
            DashboardResult: Overview fields for the UI.

        Raises:
            UnauthenticatedError: When the session is invalid.
        """
        user_id = await resolve_user_id(
            access_token,
            users=self._users,
            sessions=self._sessions,
        )
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UnauthenticatedError("Invalid or expired session.")

        # Stub zeros/empty lists — replace with real repositories later.
        return DashboardResult(display_name=user.display_name)
