"""Appointment requests and contact enquiries, with the pages that collect them."""

import secrets

from django.conf import settings
from django.db import models
from django.shortcuts import redirect
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField

from apps.core.models import BasePage
from apps.core.ratelimit import is_rate_limited

# Without letters and digits that are easily confused when read over the phone.
REFERENCE_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def new_reference():
    return "".join(secrets.choice(REFERENCE_ALPHABET) for _i in range(8))


class HandledRequest(models.Model):
    """Fields staff use to follow up on something a visitor sent."""

    reference = models.CharField(
        max_length=8, unique=True, default=new_reference, editable=False
    )
    language = models.CharField(
        _("website language"), max_length=5, choices=settings.LANGUAGES, default="en"
    )
    privacy_accepted_at = models.DateTimeField(_("privacy notice accepted"))
    staff_notes = models.TextField(
        blank=True,
        max_length=1000,
        help_text=_("Scheduling notes only. Do not record medical information here."),
    )
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("last updated by"),
        null=True,
        blank=True,
        editable=False,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    created_at = models.DateTimeField(_("received"), auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class AppointmentRequest(HandledRequest):
    class Status(models.TextChoices):
        NEW = "new", _("New")
        CONTACTED = "contacted", _("Contacted")
        CONFIRMED = "confirmed", _("Confirmed")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    patient_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    doctor = models.ForeignKey(
        "care.DoctorPage",
        verbose_name=_("preferred doctor"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    speciality = models.ForeignKey(
        "care.SpecialityPage",
        verbose_name=_("preferred speciality"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    requested_with = models.CharField(
        max_length=300,
        editable=False,
        help_text=_("Kept as text so the request still makes sense if a page is deleted."),
    )
    preferred_date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("appointment request")
        indexes = [
            models.Index(fields=["status", "preferred_date"]),
            models.Index(fields=["-created_at"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    status__in=["new", "contacted", "confirmed", "completed", "cancelled"]
                ),
                name="appointment_status_valid",
            )
        ]

    def __str__(self):
        return f"{self.reference}: {self.patient_name}"


class ContactEnquiry(HandledRequest):
    class Status(models.TextChoices):
        NEW = "new", _("New")
        ANSWERED = "answered", _("Answered")
        CLOSED = "closed", _("Closed")

    class Topic(models.TextChoices):
        GENERAL = "general", _("General question")
        SERVICES = "services", _("Services and facilities")
        FEEDBACK = "feedback", _("Feedback")
        CAREERS = "careers", _("Careers")

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    topic = models.CharField(max_length=10, choices=Topic.choices, default=Topic.GENERAL)
    message = models.TextField(max_length=1500)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("contact enquiry")
        verbose_name_plural = _("contact enquiries")
        indexes = [models.Index(fields=["status", "-created_at"])]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(phone="") | ~models.Q(email=""),
                name="enquiry_has_contact_route",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["new", "answered", "closed"]),
                name="enquiry_status_valid",
            ),
        ]

    def __str__(self):
        return f"{self.reference}: {self.name}"


# --- Pages ----------------------------------------------------------------


class RequestFormPage(BasePage):
    """A page with a form: validates, limits repeats, saves, then redirects to a thank-you."""

    intro = models.TextField(blank=True, max_length=500)
    thank_you = RichTextField(
        _("message after sending"), blank=True, features=["bold", "italic", "link"]
    )

    content_panels = BasePage.content_panels + [FieldPanel("intro"), FieldPanel("thank_you")]
    max_count_per_parent = 1
    parent_page_types = ["pages.HomePage"]
    subpage_types = []
    request_kind = ""

    class Meta:
        abstract = True

    @property
    def summary(self):
        return self.intro

    def make_form(self, request, data=None):
        raise NotImplementedError

    def serve(self, request, *args, **kwargs):
        from .notifications import notify_staff

        status = 200
        session_key = f"sent_{self.request_kind}"
        if request.method == "POST":
            form = self.make_form(request, request.POST)
            if is_rate_limited(request, self.request_kind):
                form.add_error(
                    None,
                    _("Too many requests were sent from this connection. Please call us instead."),
                )
                status = 429
            elif form.is_valid():
                # A filled honeypot gets the same answer as a real visitor but nothing is saved.
                if form.is_spam:
                    request.session[session_key] = new_reference()
                else:
                    item = form.save(language=get_language() or "en")
                    request.session[session_key] = item.reference
                    notify_staff(request, item)
                return redirect(f"{self.get_url(request)}?sent=1")
            else:
                status = 422
        else:
            form = self.make_form(request)

        context = self.get_context(request)
        context["form"] = form
        # The reference is read from the visitor's own session, never from the address.
        context["reference"] = request.session.get(session_key) if "sent" in request.GET else None
        response = self.render_form(request, context)
        response.status_code = status
        response.headers["Cache-Control"] = "no-store"
        return response

    def render_form(self, request, context):
        from django.template.response import TemplateResponse

        return TemplateResponse(request, self.get_template(request), context)

    def serve_preview(self, request, mode_name):
        context = self.get_context(request)
        context["form"] = self.make_form(request)
        request.is_preview = True
        return self.render_form(request, context)


class AppointmentPage(RequestFormPage):
    template = "engagement/appointment.html"
    request_kind = "appointment"

    class Meta:
        verbose_name = _("appointment booking page")

    def make_form(self, request, data=None):
        from .forms import AppointmentForm

        initial = {
            key: request.GET.get(key, "") for key in ("doctor", "speciality", "preferred_date")
        }
        return AppointmentForm(data, page=self, initial=initial)


class ContactPage(RequestFormPage):
    template = "engagement/contact.html"
    request_kind = "enquiry"

    class Meta:
        verbose_name = _("contact page")

    def make_form(self, request, data=None):
        from .forms import EnquiryForm

        return EnquiryForm(data)
