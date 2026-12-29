from django.core.exceptions import PermissionDenied
from wagtail import hooks


@hooks.register("before_edit_user")
@hooks.register("before_delete_user")
def protect_superusers(request, user):
    """Stop a Website Administrator from taking over a superuser account."""
    if user.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
