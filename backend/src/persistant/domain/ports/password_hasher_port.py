"""Port for password hashing and verification."""

from typing import Protocol


class PasswordHasherPort(Protocol):
    """Contract for password hash adapters (e.g. bcrypt)."""

    def hash(self, password: str) -> str:
        """Hash a plaintext password.

        Args:
            password: Plaintext password.

        Returns:
            Encoded password hash string.
        """
        ...

    def verify(self, password: str, password_hash: str) -> bool:
        """Verify a plaintext password against a stored hash.

        Args:
            password: Plaintext password candidate.
            password_hash: Previously stored hash.

        Returns:
            bool: True when the password matches.
        """
        ...
