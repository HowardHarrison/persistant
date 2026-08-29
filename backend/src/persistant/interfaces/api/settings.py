"""Settings HTTP routes (authenticated AI credential management)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from persistant.application.dto.ai_credential import SaveAiCredentialCommand
from persistant.application.use_cases.ai_credentials import (
    DeleteAiCredentialUseCase,
    GetAiCredentialStatusUseCase,
    SaveAiCredentialUseCase,
)
from persistant.interfaces.api.deps import (
    get_access_token,
    get_delete_ai_credential_use_case,
    get_get_ai_credential_status_use_case,
    get_save_ai_credential_use_case,
)
from persistant.interfaces.schemas.settings import (
    AiCredentialStatusResponse,
    SaveAiCredentialRequest,
)

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get(
    "/ai-credential",
    response_model=AiCredentialStatusResponse,
    summary="Get AI API key configuration status",
)
async def get_ai_credential_status(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        GetAiCredentialStatusUseCase,
        Depends(get_get_ai_credential_status_use_case),
    ],
) -> AiCredentialStatusResponse:
    """Return whether the caller has a stored AI API key (no plaintext)."""
    result = await use_case.execute(access_token)
    return AiCredentialStatusResponse(
        configured=result.configured,
        provider=result.provider,
        key_hint=result.key_hint,
    )


@router.put(
    "/ai-credential",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Save encrypted AI API key",
    response_class=Response,
)
async def save_ai_credential(
    body: SaveAiCredentialRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[SaveAiCredentialUseCase, Depends(get_save_ai_credential_use_case)],
) -> Response:
    """Encrypt and store the caller's AI API key."""
    await use_case.execute(
        SaveAiCredentialCommand(
            access_token=access_token,
            provider=body.provider,
            api_key=body.api_key,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/ai-credential",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove stored AI API key",
    response_class=Response,
)
async def delete_ai_credential(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        DeleteAiCredentialUseCase,
        Depends(get_delete_ai_credential_use_case),
    ],
) -> Response:
    """Delete the caller's stored AI API key."""
    await use_case.execute(access_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
