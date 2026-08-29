"""Bcrypt-backed password hasher."""

import bcrypt


class BcryptPasswordHasher:
    """Hash and verify passwords using bcrypt.

    Args:
        rounds: Bcrypt cost factor (higher is slower / stronger).
    """

    def __init__(self, rounds: int = 12) -> None:
        self._rounds = rounds

    def hash(self, password: str) -> str:
        """Hash a plaintext password.

        Args:
            password: Plaintext password.

        Returns:
            Encoded bcrypt hash string.
        """
        hashed = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt(rounds=self._rounds),
        )
        return hashed.decode("utf-8")

    def verify(self, password: str, password_hash: str) -> bool:
        """Verify a plaintext password against a stored hash.

        Args:
            password: Plaintext password candidate.
            password_hash: Previously stored bcrypt hash.

        Returns:
            bool: True when the password matches.
        """
        try:
            return bcrypt.checkpw(
                password.encode("utf-8"),
                password_hash.encode("utf-8"),
            )
        except (ValueError, TypeError):
            return False
