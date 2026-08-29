"""FastAPI dependency providers bridging settings, stores, and use cases."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from cryptography.fernet import Fernet
from fastapi import Depends, FastAPI, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from persistant.application.use_cases.ai_credentials import (
    DeleteAiCredentialUseCase,
    GetAiCredentialStatusUseCase,
    GetDecryptedAiApiKeyUseCase,
    SaveAiCredentialUseCase,
)
from persistant.application.use_cases.chat import ChatUseCase, LlmFactory
from persistant.application.use_cases.get_dashboard import GetDashboardUseCase
from persistant.application.use_cases.get_health import GetHealthUseCase
from persistant.application.use_cases.get_me import GetMeUseCase
from persistant.application.use_cases.log_in import LogInUseCase
from persistant.application.use_cases.log_out import LogOutUseCase
from persistant.application.use_cases.profile import (
    DeleteAvatarUseCase,
    UpdateProfileUseCase,
    UploadAvatarUseCase,
)
from persistant.application.use_cases.progress import (
    CheckInHabitUseCase,
    CreateCalendarActivityUseCase,
    CreateHabitUseCase,
    CreateJournalEntryUseCase,
    DeleteCalendarActivityUseCase,
    DeleteHabitUseCase,
    DeleteJournalEntryUseCase,
    GetCalendarMonthUseCase,
    GetJournalEntryUseCase,
    GetProgressHubUseCase,
    ListHabitsUseCase,
    ListJournalEntriesUseCase,
    UpdateCalendarActivityUseCase,
    UpdateJournalEntryUseCase,
)
from persistant.application.use_cases.sign_up import SignUpUseCase
from persistant.application.use_cases.study_notes import (
    CreateStudyNoteUseCase,
    DeleteStudyNoteUseCase,
    GetStudyNoteUseCase,
    ListStudyNotesUseCase,
    UpdateStudyNoteUseCase,
)
from persistant.config import Settings, get_settings
from persistant.domain.exceptions import AppError, UnauthenticatedError
from persistant.domain.ports.ai_credential_repository_port import AiCredentialRepositoryPort
from persistant.domain.ports.avatar_storage_port import AvatarStoragePort
from persistant.domain.ports.llm_port import LlmPort
from persistant.domain.ports.password_hasher_port import PasswordHasherPort
from persistant.domain.ports.progress_repository_port import (
    CalendarActivityRepositoryPort,
    HabitRepositoryPort,
    JournalEntryRepositoryPort,
)
from persistant.domain.ports.secret_cipher_port import SecretCipherPort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.study_note_repository_port import StudyNoteRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort
from persistant.infrastructure.ai.langchain_llm import LangChainLlmAdapter
from persistant.infrastructure.persistence.database import (
    create_engine,
    create_session_factory,
)
from persistant.infrastructure.persistence.memory_ai_credential_repository import (
    InMemoryAiCredentialRepository,
)
from persistant.infrastructure.persistence.memory_progress_repository import (
    InMemoryCalendarActivityRepository,
    InMemoryHabitRepository,
    InMemoryJournalEntryRepository,
)
from persistant.infrastructure.persistence.memory_session_repository import (
    InMemorySessionRepository,
)
from persistant.infrastructure.persistence.memory_study_note_repository import (
    InMemoryStudyNoteRepository,
)
from persistant.infrastructure.persistence.memory_user_repository import (
    InMemoryUserRepository,
)
from persistant.infrastructure.persistence.models import Base
from persistant.infrastructure.persistence.postgres_ai_credential_repository import (
    PostgresAiCredentialRepository,
)
from persistant.infrastructure.persistence.postgres_progress_repository import (
    PostgresCalendarActivityRepository,
    PostgresHabitRepository,
    PostgresJournalEntryRepository,
)
from persistant.infrastructure.persistence.postgres_study_note_repository import (
    PostgresStudyNoteRepository,
)
from persistant.infrastructure.persistence.postgres_user_repository import (
    PostgresUserRepository,
)
from persistant.infrastructure.security.bcrypt_password_hasher import (
    BcryptPasswordHasher,
)
from persistant.infrastructure.security.fernet_secret_cipher import FernetSecretCipher
from persistant.infrastructure.storage.local_avatar_storage import LocalAvatarStorage

_bearer_scheme = HTTPBearer(auto_error=False)


def get_app_settings(request: Request) -> Settings:
    """Resolve settings from application state, with env fallback."""
    settings = getattr(request.app.state, "settings", None)
    if isinstance(settings, Settings):
        return settings
    return get_settings()


def get_user_repository(request: Request) -> UserRepositoryPort:
    """Resolve the shared user repository from app state."""
    repo = getattr(request.app.state, "user_repository", None)
    if repo is None:
        raise RuntimeError("User repository is not configured on the application.")
    return repo  # type: ignore[no-any-return]


def get_session_repository(request: Request) -> SessionRepositoryPort:
    """Resolve the shared session repository from app state."""
    repo = getattr(request.app.state, "session_repository", None)
    if repo is None:
        raise RuntimeError("Session repository is not configured on the application.")
    return repo  # type: ignore[no-any-return]


def get_password_hasher(request: Request) -> PasswordHasherPort:
    """Resolve the password hasher from app state."""
    hasher = getattr(request.app.state, "password_hasher", None)
    if hasher is None:
        settings = get_app_settings(request)
        return BcryptPasswordHasher(rounds=settings.bcrypt_rounds)
    return hasher  # type: ignore[no-any-return]


def get_ai_credential_repository(request: Request) -> AiCredentialRepositoryPort:
    """Resolve the AI credential repository from app state."""
    repo = getattr(request.app.state, "ai_credential_repository", None)
    if repo is None:
        raise RuntimeError("AI credential repository is not configured.")
    return repo  # type: ignore[no-any-return]


def get_secret_cipher(request: Request) -> SecretCipherPort:
    """Resolve the secret cipher from app state."""
    cipher = getattr(request.app.state, "secret_cipher", None)
    if cipher is None:
        raise RuntimeError("Secret cipher is not configured.")
    return cipher  # type: ignore[no-any-return]


def get_access_token(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> str:
    """Extract the bearer access token from the Authorization header."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthenticatedError("Authentication required.")
    token = credentials.credentials.strip()
    if not token:
        raise UnauthenticatedError("Authentication required.")
    return token


def get_health_use_case(request: Request) -> GetHealthUseCase:
    """Construct the health-check use case."""
    return GetHealthUseCase(settings=get_app_settings(request))


def get_sign_up_use_case(request: Request) -> SignUpUseCase:
    """Construct the sign-up use case."""
    settings = get_app_settings(request)
    return SignUpUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        password_hasher=get_password_hasher(request),
        session_ttl_seconds=settings.session_ttl_seconds,
    )


def get_log_in_use_case(request: Request) -> LogInUseCase:
    """Construct the log-in use case."""
    settings = get_app_settings(request)
    return LogInUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        password_hasher=get_password_hasher(request),
        session_ttl_seconds=settings.session_ttl_seconds,
    )


def get_get_me_use_case(request: Request) -> GetMeUseCase:
    """Construct the get-me use case."""
    return GetMeUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
    )


def get_log_out_use_case(request: Request) -> LogOutUseCase:
    """Construct the log-out use case."""
    return LogOutUseCase(sessions=get_session_repository(request))


def get_avatar_storage(request: Request) -> AvatarStoragePort:
    """Resolve the avatar storage adapter from app state."""
    storage = getattr(request.app.state, "avatar_storage", None)
    if storage is None:
        raise RuntimeError("Avatar storage is not configured on the application.")
    return storage  # type: ignore[no-any-return]


def get_update_profile_use_case(request: Request) -> UpdateProfileUseCase:
    """Construct the update-profile use case."""
    return UpdateProfileUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
    )


def get_upload_avatar_use_case(request: Request) -> UploadAvatarUseCase:
    """Construct the upload-avatar use case."""
    return UploadAvatarUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        avatars=get_avatar_storage(request),
    )


def get_delete_avatar_use_case(request: Request) -> DeleteAvatarUseCase:
    """Construct the delete-avatar use case."""
    return DeleteAvatarUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        avatars=get_avatar_storage(request),
    )


def get_get_ai_credential_status_use_case(request: Request) -> GetAiCredentialStatusUseCase:
    """Construct the AI credential status use case."""
    return GetAiCredentialStatusUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        credentials=get_ai_credential_repository(request),
    )


def get_save_ai_credential_use_case(request: Request) -> SaveAiCredentialUseCase:
    """Construct the save AI credential use case."""
    return SaveAiCredentialUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        credentials=get_ai_credential_repository(request),
    )


def get_delete_ai_credential_use_case(request: Request) -> DeleteAiCredentialUseCase:
    """Construct the delete AI credential use case."""
    return DeleteAiCredentialUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        credentials=get_ai_credential_repository(request),
    )


def get_decrypted_ai_api_key_use_case(request: Request) -> GetDecryptedAiApiKeyUseCase:
    """Construct the decrypt-for-AI use case (never expose via HTTP)."""
    return GetDecryptedAiApiKeyUseCase(credentials=get_ai_credential_repository(request))


def get_get_dashboard_use_case(request: Request) -> GetDashboardUseCase:
    """Construct the dashboard overview use case."""
    return GetDashboardUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
    )


def get_calendar_repository(request: Request) -> CalendarActivityRepositoryPort:
    """Resolve calendar activity repository."""
    repo = getattr(request.app.state, "calendar_repository", None)
    if repo is None:
        raise RuntimeError("Calendar repository is not configured.")
    return repo  # type: ignore[no-any-return]


def get_habit_repository(request: Request) -> HabitRepositoryPort:
    """Resolve habit repository."""
    repo = getattr(request.app.state, "habit_repository", None)
    if repo is None:
        raise RuntimeError("Habit repository is not configured.")
    return repo  # type: ignore[no-any-return]


def get_journal_repository(request: Request) -> JournalEntryRepositoryPort:
    """Resolve journal repository."""
    repo = getattr(request.app.state, "journal_repository", None)
    if repo is None:
        raise RuntimeError("Journal repository is not configured.")
    return repo  # type: ignore[no-any-return]


def get_get_progress_hub_use_case(request: Request) -> GetProgressHubUseCase:
    """Construct progress hub use case."""
    return GetProgressHubUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        calendar=get_calendar_repository(request),
        habits=get_habit_repository(request),
        journal=get_journal_repository(request),
    )


def get_get_calendar_month_use_case(request: Request) -> GetCalendarMonthUseCase:
    """Construct calendar month use case."""
    return GetCalendarMonthUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        calendar=get_calendar_repository(request),
    )


def get_create_calendar_activity_use_case(request: Request) -> CreateCalendarActivityUseCase:
    """Construct create calendar activity use case."""
    return CreateCalendarActivityUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        calendar=get_calendar_repository(request),
    )


def get_update_calendar_activity_use_case(request: Request) -> UpdateCalendarActivityUseCase:
    """Construct update calendar activity use case."""
    return UpdateCalendarActivityUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        calendar=get_calendar_repository(request),
    )


def get_delete_calendar_activity_use_case(request: Request) -> DeleteCalendarActivityUseCase:
    """Construct delete calendar activity use case."""
    return DeleteCalendarActivityUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        calendar=get_calendar_repository(request),
    )


def get_list_habits_use_case(request: Request) -> ListHabitsUseCase:
    """Construct list habits use case."""
    return ListHabitsUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        habits=get_habit_repository(request),
    )


def get_create_habit_use_case(request: Request) -> CreateHabitUseCase:
    """Construct create habit use case."""
    return CreateHabitUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        habits=get_habit_repository(request),
    )


def get_delete_habit_use_case(request: Request) -> DeleteHabitUseCase:
    """Construct delete habit use case."""
    return DeleteHabitUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        habits=get_habit_repository(request),
    )


def get_check_in_habit_use_case(request: Request) -> CheckInHabitUseCase:
    """Construct habit check-in use case."""
    return CheckInHabitUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        habits=get_habit_repository(request),
    )


def get_list_journal_entries_use_case(request: Request) -> ListJournalEntriesUseCase:
    """Construct list journal use case."""
    return ListJournalEntriesUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        journal=get_journal_repository(request),
    )


def get_get_journal_entry_use_case(request: Request) -> GetJournalEntryUseCase:
    """Construct get journal entry use case."""
    return GetJournalEntryUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        journal=get_journal_repository(request),
    )


def get_create_journal_entry_use_case(request: Request) -> CreateJournalEntryUseCase:
    """Construct create journal entry use case."""
    return CreateJournalEntryUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        journal=get_journal_repository(request),
    )


def get_update_journal_entry_use_case(request: Request) -> UpdateJournalEntryUseCase:
    """Construct update journal entry use case."""
    return UpdateJournalEntryUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        journal=get_journal_repository(request),
    )


def get_delete_journal_entry_use_case(request: Request) -> DeleteJournalEntryUseCase:
    """Construct delete journal entry use case."""
    return DeleteJournalEntryUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        journal=get_journal_repository(request),
    )


def get_study_note_repository(request: Request) -> StudyNoteRepositoryPort:
    """Resolve study note repository."""
    repo = getattr(request.app.state, "study_note_repository", None)
    if repo is None:
        raise RuntimeError("Study note repository is not configured.")
    return repo  # type: ignore[no-any-return]


def get_list_study_notes_use_case(request: Request) -> ListStudyNotesUseCase:
    """Construct list study notes use case."""
    return ListStudyNotesUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        notes=get_study_note_repository(request),
    )


def get_get_study_note_use_case(request: Request) -> GetStudyNoteUseCase:
    """Construct get study note use case."""
    return GetStudyNoteUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        notes=get_study_note_repository(request),
    )


def get_create_study_note_use_case(request: Request) -> CreateStudyNoteUseCase:
    """Construct create study note use case."""
    return CreateStudyNoteUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        notes=get_study_note_repository(request),
    )


def get_update_study_note_use_case(request: Request) -> UpdateStudyNoteUseCase:
    """Construct update study note use case."""
    return UpdateStudyNoteUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        notes=get_study_note_repository(request),
    )


def get_delete_study_note_use_case(request: Request) -> DeleteStudyNoteUseCase:
    """Construct delete study note use case."""
    return DeleteStudyNoteUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        notes=get_study_note_repository(request),
    )


def get_llm_factory(request: Request) -> LlmFactory:
    """Return a factory that builds an LLM adapter from a decrypted API key.

    Tests may override via ``app.state.llm_factory`` (set in bootstrap).
    """
    override = getattr(request.app.state, "llm_factory", None)
    if override is not None:
        return override  # type: ignore[no-any-return]

    settings = get_app_settings(request)

    def factory(api_key: str) -> LlmPort:
        return LangChainLlmAdapter(settings=settings, api_key=api_key)

    return factory


def get_chat_use_case(request: Request) -> ChatUseCase:
    """Construct the chat use case with per-request LLM factory wiring."""
    return ChatUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        decrypt_key=get_decrypted_ai_api_key_use_case(request),
        llm_factory=get_llm_factory(request),
    )


def _resolve_fernet_key(settings: Settings) -> str:
    """Return a Fernet key from settings, or an ephemeral key for memory mode."""
    if settings.secrets_fernet_key.strip():
        return settings.secrets_fernet_key.strip()
    if settings.persistence_backend == "postgres":
        raise AppError(
            "CONFIG_ERROR",
            "SECRETS_FERNET_KEY is required when PERSISTENCE_BACKEND=postgres.",
            500,
        )
    return Fernet.generate_key().decode("utf-8")


async def _init_postgres(
    settings: Settings,
) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    """Create engine, session factory, and tables."""
    from sqlalchemy import text

    engine = create_engine(settings)
    session_factory = create_session_factory(engine)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar_url VARCHAR(512)")
        )
    return engine, session_factory


@asynccontextmanager
async def app_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Wire persistence adapters on startup and dispose engines on shutdown."""
    settings: Settings = app.state.settings
    overrides = getattr(app.state, "_bootstrap_overrides", {})

    cipher = overrides.get("secret_cipher") or FernetSecretCipher(_resolve_fernet_key(settings))
    app.state.secret_cipher = cipher
    session_override = overrides.get("session_repository")
    app.state.session_repository = session_override or InMemorySessionRepository()
    app.state.password_hasher = overrides.get("password_hasher") or BcryptPasswordHasher(
        rounds=settings.bcrypt_rounds
    )
    app.state.avatar_storage = overrides.get("avatar_storage") or LocalAvatarStorage(
        storage_dir=settings.avatar_storage_dir,
        url_prefix=f"{settings.api_prefix.rstrip('/')}/media/avatars",
    )
    app.state.llm_factory = overrides.get("llm_factory")

    engine: AsyncEngine | None = None
    if overrides.get("user_repository") is not None:
        app.state.user_repository = overrides["user_repository"]
        app.state.ai_credential_repository = (
            overrides.get("ai_credential_repository")
            or InMemoryAiCredentialRepository(cipher)
        )
        app.state.calendar_repository = (
            overrides.get("calendar_repository") or InMemoryCalendarActivityRepository()
        )
        app.state.habit_repository = overrides.get("habit_repository") or InMemoryHabitRepository()
        app.state.journal_repository = (
            overrides.get("journal_repository") or InMemoryJournalEntryRepository()
        )
        app.state.study_note_repository = (
            overrides.get("study_note_repository") or InMemoryStudyNoteRepository()
        )
    elif settings.persistence_backend == "postgres":
        engine, session_factory = await _init_postgres(settings)
        app.state.db_engine = engine
        app.state.session_factory = session_factory
        app.state.user_repository = PostgresUserRepository(session_factory)
        app.state.ai_credential_repository = PostgresAiCredentialRepository(
            session_factory,
            cipher,
        )
        app.state.calendar_repository = PostgresCalendarActivityRepository(session_factory)
        app.state.habit_repository = PostgresHabitRepository(session_factory)
        app.state.journal_repository = PostgresJournalEntryRepository(session_factory)
        app.state.study_note_repository = PostgresStudyNoteRepository(session_factory)
    else:
        app.state.user_repository = InMemoryUserRepository()
        app.state.ai_credential_repository = InMemoryAiCredentialRepository(cipher)
        app.state.calendar_repository = InMemoryCalendarActivityRepository()
        app.state.habit_repository = InMemoryHabitRepository()
        app.state.journal_repository = InMemoryJournalEntryRepository()
        app.state.study_note_repository = InMemoryStudyNoteRepository()

    try:
        yield
    finally:
        if engine is not None:
            await engine.dispose()


def bootstrap_auth_state(
    app_state: object,
    *,
    settings: Settings,
    user_repository: UserRepositoryPort | None = None,
    session_repository: SessionRepositoryPort | None = None,
    password_hasher: PasswordHasherPort | None = None,
    ai_credential_repository: AiCredentialRepositoryPort | None = None,
    secret_cipher: SecretCipherPort | None = None,
    llm_factory: LlmFactory | None = None,
) -> None:
    """Attach settings and optional test overrides; lifespan wires defaults.

    Args:
        app_state: FastAPI ``app.state`` object.
        settings: Application settings.
        user_repository: Optional override (tests).
        session_repository: Optional override (tests).
        password_hasher: Optional override (tests).
        ai_credential_repository: Optional override (tests).
        secret_cipher: Optional override (tests).
        llm_factory: Optional LLM factory override (tests; avoids real OpenAI).
    """
    app_state.settings = settings
    app_state._bootstrap_overrides = {
        "user_repository": user_repository,
        "session_repository": session_repository,
        "password_hasher": password_hasher,
        "ai_credential_repository": ai_credential_repository,
        "secret_cipher": secret_cipher,
        "llm_factory": llm_factory,
    }
