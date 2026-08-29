"""Helpers for masking API keys in UI responses."""


def build_key_hint(api_key: str) -> str:
    """Build a short masked hint from an API key (safe for clients).

    Args:
        api_key: Plaintext API key.

    Returns:
        Hint such as ``sk-...abcd`` or ``****abcd``.
    """
    cleaned = api_key.strip()
    if len(cleaned) <= 4:
        return "****"
    suffix = cleaned[-4:]
    if cleaned.startswith("sk-") and len(cleaned) > 8:
        return f"sk-...{suffix}"
    return f"****{suffix}"
