"""Port for encrypting secrets at rest (e.g. user AI API keys)."""

from typing import Protocol


class SecretCipherPort(Protocol):
    """Symmetric encrypt/decrypt for application secrets."""

    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext to a storable ciphertext string.

        Args:
            plaintext: Secret value to protect.

        Returns:
            Opaque ciphertext suitable for database storage.
        """
        ...

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt a previously encrypted value.

        Args:
            ciphertext: Value produced by ``encrypt``.

        Returns:
            Original plaintext.
        """
        ...
