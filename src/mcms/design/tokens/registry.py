"""Registries used by :mod:`mcms.design.tokens`."""

from collections.abc import Iterable

from mcms.core.registry import Registry
from mcms.design.tokens.token import Token


class TokenRegistry(Registry[Token]):
    """
    Registry of design tokens.

    The registry stores tokens by their unique identifier and
    provides lookup and iteration facilities for the active theme.
    """

    def register_token(
        self,
        token: Token,
    ) -> None:
        """
        Register a token.

        Raises:
            DuplicateItemError
        """
        super().register(
            token.identifier,
            token,
        )

    def unregister_token(
        self,
        identifier: str,
    ) -> None:
        """
        Remove a field type from the registry.

        Parameters
        ----------
        identifier:
            Identifier of the field type.
        """
        super().unregister(identifier)

    def register_many(
        self,
        tokens: Iterable[Token],
    ) -> None:
        """Register each of ``tokens``."""
        for token in tokens:
            self.register_token(token)
