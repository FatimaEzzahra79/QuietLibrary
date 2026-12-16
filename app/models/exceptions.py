"""Exceptions métier explicites, indépendantes de Flask."""


class QuietLibraryError(Exception):
    """Erreur de base du domaine."""


class ValidationError(QuietLibraryError):
    """Une ou plusieurs valeurs saisies sont invalides."""

    def __init__(self, messages: str | list[str]):
        if isinstance(messages, str):
            messages = [messages]
        self.messages = list(messages)
        super().__init__(" ".join(self.messages))


class BusinessError(QuietLibraryError):
    """Une règle de gestion empêche l'opération demandée."""


class ConflictError(BusinessError):
    """La salle est déjà réservée sur le créneau demandé."""


class AuthenticationError(QuietLibraryError):
    """Les identifiants fournis ne permettent pas de se connecter."""


class NotFoundError(QuietLibraryError):
    """La ressource demandée n'existe pas."""
