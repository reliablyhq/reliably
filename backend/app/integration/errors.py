__all__ = ["IntegrationAlreadyExistsError", "IntegrationNotFoundError"]


class IntegrationAlreadyExistsError(Exception):
    pass


class IntegrationNotFoundError(Exception):
    pass
