"""The three staff roles. Run "manage.py setup_site" to create or refresh them."""

from django.apps import apps as django_apps
from django.contrib.auth.models import Group, Permission
from wagtail.models import (
    Collection,
    GroupApprovalTask,
    GroupCollectionPermission,
    GroupPagePermission,
    Page,
    Task,
)

ADMINISTRATORS = "Website Administrators"
EDITORS = "Content Editors"
FRONT_DESK = "Front Desk"

SETTINGS_MODELS = [
    "core.HospitalSettings",
    "core.BrandingSettings",
    "core.HeroAnimationSettings",
    "core.SocialSettings",
]
SNIPPET_MODELS = [
    "media_library.Video",
    "media_library.GalleryItem",
    "media_library.Testimonial",
    "cases.CaseCategory",
]
REQUEST_MODELS = ["engagement.AppointmentRequest", "engagement.ContactEnquiry"]


def _permissions(model_path, *actions):
    model = django_apps.get_model(model_path)
    wanted = [f"{action}_{model._meta.model_name}" for action in actions]
    found = Permission.objects.filter(
        content_type__app_label=model._meta.app_label, codename__in=wanted
    )
    return list(found)


def _named(app_label, codename):
    return Permission.objects.get(content_type__app_label=app_label, codename=codename)


def setup_roles():
    access_admin = _named("wagtailadmin", "access_admin")
    translate = _named("simple_translation", "submit_translation")
    root_page = Page.get_first_root_node()
    root_collection = Collection.get_first_root_node()

    admins = Group.objects.get_or_create(name=ADMINISTRATORS)[0]
    editors = Group.objects.get_or_create(name=EDITORS)[0]
    front_desk = Group.objects.get_or_create(name=FRONT_DESK)[0]

    admin_permissions = [access_admin, translate]
    editor_permissions = [access_admin, translate]
    front_desk_permissions = [access_admin]
    for model in SETTINGS_MODELS:
        admin_permissions += _permissions(model, "change")
    for model in SNIPPET_MODELS:
        admin_permissions += _permissions(model, "add", "change", "delete", "view", "publish")
        editor_permissions += _permissions(model, "add", "change", "view")
    for model in REQUEST_MODELS:
        admin_permissions += _permissions(model, "change", "delete", "view")
        front_desk_permissions += _permissions(model, "change", "view")
    admin_permissions += _permissions("accounts.User", "add", "change", "delete", "view")
    admin_permissions += _permissions(
        "wagtailredirects.Redirect", "add", "change", "delete", "view"
    )

    admins.permissions.set(admin_permissions)
    editors.permissions.set(editor_permissions)
    front_desk.permissions.set(front_desk_permissions)

    # Editors save drafts and submit them for approval. Administrators publish.
    page_actions = {
        admins: ["add", "change", "publish", "bulk_delete", "lock", "unlock"],
        editors: ["add", "change"],
    }
    for group, actions in page_actions.items():
        for action in actions:
            permission = _named("wagtailcore", f"{action}_page")
            GroupPagePermission.objects.get_or_create(
                group=group, page=root_page, permission=permission
            )

    library_permissions = {
        "wagtailimages": ["add_image", "change_image", "choose_image"],
        "wagtaildocs": ["add_document", "change_document", "choose_document"],
    }
    for group in (admins, editors):
        for app_label, codenames in library_permissions.items():
            for codename in codenames:
                GroupCollectionPermission.objects.get_or_create(
                    group=group,
                    collection=root_collection,
                    permission=_named(app_label, codename),
                )

    # Wagtail ships with "Editors" and "Moderators". Replace them so that only
    # the three documented roles exist and approvals reach the administrators.
    for task in GroupApprovalTask.objects.all():
        task.groups.set([admins])
    Task.objects.filter(name="Moderators approval").update(name="Administrator approval")
    Group.objects.filter(name__in=["Editors", "Moderators"], user=None).delete()
    return admins, editors, front_desk
