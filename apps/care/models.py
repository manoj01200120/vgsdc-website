"""Clinical directory: specialities, services, procedures, equipment and doctors.

Each entry is a Wagtail page, which gives it a clean URL, drafts, preview,
scheduled publishing, SEO fields and a Kannada version without extra code.
"""

from django import forms
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _
from modelcluster.fields import ParentalKey, ParentalManyToManyField
from wagtail.admin.panels import FieldPanel, FieldRowPanel, InlinePanel, MultiFieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Orderable

from apps.core.image_crops import CropImageChooser
from apps.core.models import (
    BasePage,
    OpeningTimeBase,
    in_same_language,
    localized_live,
)
from apps.media_library.models import Testimonial

BODY_FEATURES = ["h2", "h3", "bold", "italic", "ol", "ul", "link", "document-link", "hr"]


class DirectoryIndexPage(BasePage):
    """Shared behaviour of listing pages: an introduction followed by child pages."""

    intro = models.TextField(blank=True, max_length=500)

    content_panels = BasePage.content_panels + [FieldPanel("intro")]
    max_count_per_parent = 1
    parent_page_types = ["pages.HomePage"]
    child_model = None

    class Meta:
        abstract = True

    @property
    def summary(self):
        return self.intro

    def get_items(self):
        # Tree order, so staff can reorder entries by dragging them in the page list.
        return self.child_model.objects.child_of(self).live().public().select_related("image")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["items"] = self.get_items()
        return context


def image_chooser(placement):
    return CropImageChooser(f"{placement}-card", f"{placement}-detail", "share")


class DirectoryPage(BasePage):
    """Shared fields of one directory entry."""

    placement = ""  # Start of the names in apps/core/placements.py.

    summary = models.TextField(
        max_length=300, help_text=_("One or two sentences, used in lists and search results.")
    )
    image = models.ForeignKey(
        "wagtailimages.Image", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    body = RichTextField(blank=True, features=BODY_FEATURES)

    subpage_types = []

    class Meta:
        abstract = True


    @property
    def card_placement(self):
        return f"{self.placement}-card"

    @property
    def detail_placement(self):
        return f"{self.placement}-detail"


# --- Specialities ---------------------------------------------------------


class SpecialityIndexPage(DirectoryIndexPage):
    subpage_types = ["care.SpecialityPage"]
    template = "care/speciality_index.html"

    class Meta:
        verbose_name = _("specialities list")

    @property
    def child_model(self):
        return SpecialityPage


class SpecialityPage(DirectoryPage):
    content_panels = BasePage.content_panels + [
        FieldPanel("summary"),
        FieldPanel("image", widget=image_chooser("speciality")),
        FieldPanel("body"),
    ]
    parent_page_types = ["care.SpecialityIndexPage"]
    template = "care/speciality.html"
    placement = "speciality"

    class Meta:
        verbose_name = _("speciality")
        verbose_name_plural = _("specialities")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        key = self.translation_key
        context["services"] = in_same_language(ServicePage.objects, self).filter(
            speciality__translation_key=key
        )
        context["procedures"] = in_same_language(ProcedurePage.objects, self).filter(
            speciality__translation_key=key
        )
        context["doctors"] = (
            in_same_language(DoctorPage.objects, self)
            .filter(specialities__translation_key=key)
            .select_related("image")
            .distinct()
        )
        return context


class SpecialityChild(DirectoryPage):
    """A service or procedure that belongs to one speciality."""

    speciality = models.ForeignKey(
        SpecialityPage, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta:
        abstract = True

    @property
    def local_speciality(self):
        found = localized_live([self.speciality], self) if self.speciality_id else []
        return found[0] if found else None


# --- Services -------------------------------------------------------------


class ServiceIndexPage(DirectoryIndexPage):
    subpage_types = ["care.ServicePage"]
    template = "care/service_index.html"

    class Meta:
        verbose_name = _("medical services list")

    @property
    def child_model(self):
        return ServicePage


class ServicePage(SpecialityChild):
    is_featured = models.BooleanField(_("show on the homepage"), default=False)

    content_panels = BasePage.content_panels + [
        FieldPanel("summary"),
        FieldPanel("speciality"),
        FieldPanel("is_featured"),
        FieldPanel("image", widget=image_chooser("service")),
        FieldPanel("body"),
    ]
    parent_page_types = ["care.ServiceIndexPage"]
    template = "care/service.html"
    placement = "service"

    class Meta:
        verbose_name = _("medical service")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["doctors"] = (
            in_same_language(DoctorPage.objects, self)
            .filter(services__translation_key=self.translation_key)
            .select_related("image")
            .distinct()
        )
        return context


# --- Procedures -----------------------------------------------------------


class ProcedureIndexPage(DirectoryIndexPage):
    subpage_types = ["care.ProcedurePage"]
    template = "care/procedure_index.html"

    class Meta:
        verbose_name = _("procedures list")

    @property
    def child_model(self):
        return ProcedurePage


class ProcedurePage(SpecialityChild):
    preparation = RichTextField(
        _("how to prepare"), blank=True, features=["bold", "italic", "ol", "ul", "link"]
    )
    recovery = RichTextField(
        _("recovery and aftercare"), blank=True, features=["bold", "italic", "ol", "ul", "link"]
    )
    video = models.ForeignKey(
        "media_library.Video", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    content_panels = BasePage.content_panels + [
        FieldPanel("summary"),
        FieldPanel("speciality"),
        FieldPanel("image", widget=image_chooser("procedure")),
        FieldPanel("body"),
        FieldPanel("preparation"),
        FieldPanel("recovery"),
        FieldPanel("video"),
    ]
    parent_page_types = ["care.ProcedureIndexPage"]
    template = "care/procedure.html"
    placement = "procedure"

    class Meta:
        verbose_name = _("procedure")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["testimonials"] = Testimonial.objects.public().filter(
            procedure__translation_key=self.translation_key
        )
        return context


# --- Equipment ------------------------------------------------------------


class EquipmentIndexPage(DirectoryIndexPage):
    subpage_types = ["care.EquipmentPage"]
    template = "care/equipment_index.html"

    class Meta:
        verbose_name = _("medical equipment list")

    @property
    def child_model(self):
        return EquipmentPage


class EquipmentPage(DirectoryPage):
    manufacturer = models.CharField(max_length=120, blank=True)
    model_name = models.CharField(max_length=120, blank=True)

    content_panels = BasePage.content_panels + [
        FieldPanel("summary"),
        FieldRowPanel([FieldPanel("manufacturer"), FieldPanel("model_name")]),
        FieldPanel("image", widget=image_chooser("equipment")),
        FieldPanel("body"),
    ]
    parent_page_types = ["care.EquipmentIndexPage"]
    template = "care/equipment.html"
    placement = "equipment"

    class Meta:
        verbose_name = _("medical equipment")
        verbose_name_plural = _("medical equipment")


# --- Doctors --------------------------------------------------------------


class DoctorIndexPage(DirectoryIndexPage):
    subpage_types = ["care.DoctorPage"]
    template = "care/doctor_index.html"

    class Meta:
        verbose_name = _("doctors list")

    @property
    def child_model(self):
        return DoctorPage

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        specialities = in_same_language(SpecialityPage.objects, self)
        selected = specialities.filter(slug=request.GET.get("speciality", "")).first()
        if selected:
            context["items"] = (
                context["items"]
                .filter(specialities__translation_key=selected.translation_key)
                .distinct()
            )
        context["specialities"] = specialities
        context["selected"] = selected
        return context


class DoctorPage(BasePage):
    """The page title is the doctor's name."""

    image = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name=_("profile photograph"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    qualifications = models.CharField(max_length=250, blank=True)
    specialisation = models.CharField(
        max_length=160, blank=True, help_text=_("Shown under the name, such as “Obstetrician”.")
    )
    years_of_experience = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MaxValueValidator(70)]
    )
    summary = models.TextField(max_length=300, blank=True)
    biography = RichTextField(blank=True, features=["bold", "italic", "ol", "ul", "link"])
    languages = models.CharField(_("languages spoken"), max_length=160, blank=True)
    specialities = ParentalManyToManyField(SpecialityPage, blank=True, related_name="+")
    services = ParentalManyToManyField(
        ServicePage, verbose_name=_("related services"), blank=True, related_name="+"
    )
    is_featured = models.BooleanField(_("show on the homepage"), default=False)
    accepts_appointments = models.BooleanField(_("can be chosen for appointments"), default=True)

    content_panels = BasePage.content_panels + [
        FieldPanel("image", widget=CropImageChooser("doctor", "share")),
        MultiFieldPanel(
            [
                FieldPanel("specialisation"),
                FieldPanel("qualifications"),
                FieldPanel("years_of_experience"),
                FieldPanel("languages"),
            ],
            heading=_("Credentials"),
        ),
        FieldPanel("summary"),
        FieldPanel("biography"),
        InlinePanel("timings", label=_("consultation time"), heading=_("Consultation timings")),
        MultiFieldPanel(
            [
                FieldPanel("specialities", widget=forms.CheckboxSelectMultiple),
                FieldPanel("services", widget=forms.CheckboxSelectMultiple),
            ],
            heading=_("Areas of care"),
        ),
        FieldRowPanel([FieldPanel("is_featured"), FieldPanel("accepts_appointments")]),
    ]
    parent_page_types = ["care.DoctorIndexPage"]
    subpage_types = []
    template = "care/doctor.html"

    class Meta:
        verbose_name = _("doctor")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["specialities"] = localized_live(self.specialities.all(), self)
        context["services"] = localized_live(self.services.all(), self)
        return context


class ConsultationTiming(Orderable, OpeningTimeBase):
    doctor = ParentalKey(DoctorPage, on_delete=models.CASCADE, related_name="timings")
    note = models.CharField(max_length=80, blank=True)

    panels = [
        FieldPanel("day"),
        FieldRowPanel([FieldPanel("opens"), FieldPanel("closes")]),
        FieldPanel("note"),
    ]

    class Meta(Orderable.Meta):
        constraints = [
            models.CheckConstraint(
                condition=models.Q(opens__isnull=True, closes__isnull=True)
                | models.Q(closes__gt=models.F("opens")),
                name="consultation_valid_times",
            )
        ]
