__all__ = ["import_models"]  # pragma: no cover


def import_models() -> None:  # pragma: no cover
    from app.account.models import User  # noqa
    from app.organization.models import Organization, OrganizationUsers  # noqa
