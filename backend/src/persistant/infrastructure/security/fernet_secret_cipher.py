"""Fernet-based secret cipher for encrypting user API keys at rest."""

from cryptography.fernet import Fernet, InvalidToken

from persistant.domain.exceptions import AppError


class FernetSecretCipher:
    """Symmetric cipher backed by a Fernet key from configuration.

    Args:
        fernet_key: URL-safe base64-encoded 32-byte Fernet key.
    """

    def __init__(self, fernet_key: str) -> None:
        key = fernet_key.strip().encode("utf-8")
        try:
            self._fernet = Fernet(key)
        except (ValueError, TypeError) as exc:
            raise AppError(
                "CONFIG_ERROR",
                "SECRETS_FERNET_KEY is missing or invalid.",
                500,
            ) from exc

    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext to a Fernet token string.

        Args:
            plaintext: Secret value to protect.

        Returns:
            URL-safe ciphertext string.
        """
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt a Fernet token string.

        Args:
            ciphertext: Value produced by ``encrypt``.

        Returns:
            Original plaintext.

        Raises:
            AppError: When ciphertext is corrupt or the key does not match.
        """
        try:
            return self._fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
        except InvalidToken as exc:
            raise AppError(
                "CRYPTO_ERROR",
                "Unable to decrypt stored credential.",
                500,
            ) from exc
