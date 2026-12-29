from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from wagtail import hooks
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.admin.site_summary import SummaryItem
from wagtail.admin.views import generic
from wagtail.admin.viewsets.base import ViewSetGroup
from wagtail.admin.viewsets.model import ModelViewSet
from wagtail.permission_policies import ModelPermissionPolicy

from .models import AppointmentRequest, ContactEnquiry


class NoAddPolicy(ModelPermissionPolicy):
    """Requests only come from the website, so nobody (superusers included) can add one."""

    def user_has_permission(self, user, action):
        return action != "add" and super().user_has_permission(user, action)

    def user_has_any_permission(self, user, actions):
        return super().user_has_any_permission(user, [a for a in actions if a != "add"])


class HandlingEditView(generic.EditView):
    def save_instance(self):
        self.form.instance.handled_by = self.request.user
        return super().save_instance()


class RequestViewSet(ModelViewSet):
    """Staff can update status and notes. What the visitor wrote is read-only."""

    copy_view_enabled = False
    inspect_view_enabled = True
    edit_view_class = HandlingEditView
    list_per_page = 30
    add_to_reference_index = False

    @property
    def permission_policy(self):
        return NoAddPolicy(self.model)


def read_only(*names):
    return [FieldPanel(name, read_only=True) for name in names]


class AppointmentViewSet(RequestViewSet):
    model = AppointmentRequest
    name = "appointments"
    icon = "calendar-check"
    menu_label = _("Appointments")
    menu_order = 10
    list_display = [
        "patient_name",
        "phone",
        "requested_with",
        "preferred_date",
        "status",
        "created_at",
    ]
    list_filter = ["status", "preferred_date", "created_at"]
    search_fields = ["patient_name", "phone", "reference"]
    list_export = [
        "reference",
        "patient_name",
        "phone",
        "email",
        "requested_with",
        "preferred_date",
        "status",
        "created_at",
    ]
    export_filename = "appointment-requests"
    panels = [
        MultiFieldPanel(
            [FieldPanel("status"), FieldPanel("staff_notes")], heading=_("Follow-up")
        ),
        MultiFieldPanel(
            read_only(
                "reference",
                "patient_name",
                "phone",
                "email",
                "requested_with",
                "preferred_date",
                "language",
                "created_at",
                "handled_by",
            ),
            heading=_("Request"),
        ),
    ]


class EnquiryViewSet(RequestViewSet):
    model = ContactEnquiry
    name = "enquiries"
    icon = "mail"
    menu_label = _("Enquiries")
    menu_order = 20
    list_display = ["name", "topic", "status", "created_at"]
    list_filter = ["status", "topic", "created_at"]
    search_fields = ["name", "phone", "email", "reference"]
    panels = [
        MultiFieldPanel(
            [FieldPanel("status"), FieldPanel("staff_notes")], heading=_("Follow-up")
        ),
        MultiFieldPanel(
            read_only(
                "reference",
                "name",
                "phone",
                "email",
                "topic",
                "message",
                "language",
                "created_at",
                "handled_by",
            ),
            heading=_("Enquiry"),
        ),
    ]


class RequestsGroup(ViewSetGroup):
    menu_label = _("Requests")
    menu_icon = "calendar-check"
    menu_order = 50
    items = (AppointmentViewSet, EnquiryViewSet)


@hooks.register("register_admin_viewset")
def register_requests():
    return RequestsGroup()


class NewRequestsItem(SummaryItem):
    order = 10
    template_name = "engagement/admin/summary_item.html"

    def __init__(self, request, model, route, label):
        super().__init__(request)
        self.model, self.route, self.label = model, route, label

    def get_context_data(self, parent_context):
        return {
            "total": self.model.objects.filter(status="new").count(),
            "url": reverse(f"{self.route}:index") + "?status=new",
            "label": self.label,
        }

    def is_shown(self):
        return NoAddPolicy(self.model).user_has_any_permission(self.request.user, ["change"])


@hooks.register("construct_homepage_summary_items")
def add_new_request_counts(request, summary_items):
    summary_items.append(
        NewRequestsItem(request, AppointmentRequest, "appointments", _("new appointment requests"))
    )
    summary_items.append(
        NewRequestsItem(request, ContactEnquiry, "enquiries", _("new enquiries"))
    )
