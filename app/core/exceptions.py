class ApplicationError(Exception):
    """Exceção base para erros controlados da aplicação."""


class ExternalAPIError(ApplicationError):
    """Erro ao consultar uma API externa."""


class LocationNotFoundError(ApplicationError):
    """Nenhuma localidade foi encontrada."""
