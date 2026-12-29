"""Digital clinical case library: anonymised, consented and approved material only."""

from django import forms
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import models
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from modelcluster.fields import ParentalKey
from wagtail.admin.forms import WagtailAdminPageForm
from wagtail.admin.panels import (
    FieldPanel,
    FieldRowPanel,
    HelpPanel,
    InlinePanel,
    MultiFieldPanel,
)
from wagtail.fields import RichTextField
from wagtail.models import Orderable, PageManager
from wagtail.query import PageQuerySet
from wagtail.search import index

from apps.core.image_crops import CropImageChooser
from apps.core.models import BasePage


class CaseCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    name_kn = models.CharField(_("name (Kannada)"), max_length=80, blank=True)
    slug = models.SlugField(max_length=80, unique=True)

    panels = [FieldPanel("name"), FieldPanel("name_kn"), FieldPanel("slug")]

    class Meta:
        ordering = ["name"]
        verbose_name = _("case category")
        verbose_name_plural = _("case categories")

    def __str__(self):
        return self.name


class CaseIndexPage(BasePage):
    intro = models.TextField(blank=True, max_length=500)
    disclaimer = models.TextField(blank=True, max_length=500)

    content_panels = BasePage.content_panels + [FieldPanel("intro"), FieldPanel("disclaimer")]
    max_count_per_parent = 1
    parent_page_types = ["pages.HomePage"]
    subpage_types = ["cases.ClinicalCasePage"]
    template = "cases/case_index.html"

    class Meta:
        verbose_name = _("clinical case library")

    @property
    def summary(self):
        return self.intro

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        cases = ClinicalCasePage.objects.child_of(self).live().public().approved()
        categories = CaseCategory.objects.annotate(
            total=Count("cases", filter=Q(cases__in=cases))
        ).filter(total__gt=0)

        query = request.GET.get("q", "").strip()[:100]
        category = categories.filter(slug=request.GET.get("category", "")).first()
        results = cases.select_related("category", "image").order_by("-publication_date", "title")
        if category:
            results = results.filter(category=category)
        if query:
            results = results.search(query, order_by_relevance=False)

        context.update(
            query=query,
            categories=categories,
            selected=category,
            items=Paginator(results, 9).get_page(request.GET.get("page")),
        )
        return context


class ClinicalCaseForm(WagtailAdminPageForm):
    """Show missing approvals next to their checkboxes when someone presses Publish."""

    def clean(self):
        cleaned = super().clean()
        if "action-publish" in self.data:
            for field in ClinicalCasePage.APPROVAL_FIELDS:
                if field in self.fields and not cleaned.get(field):
                    self.add_error(field, forms.ValidationError(_("Required before publishing.")))
        return cleaned


class ClinicalCaseQuerySet(PageQuerySet):
    def approved(self):
        return self.filter(is_anonymised=True, consent_confirmed=True).exclude(approved_by="")


class ClinicalCasePage(BasePage):
    APPROVAL_FIELDS = ["is_anonymised", "consent_confirmed", "approved_by"]

    category = models.ForeignKey(CaseCategory, on_delete=models.PROTECT, related_name="cases")
    summary = models.TextField(_("short description"), max_length=300)
    image = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name=_("cover image"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    description = RichTextField(
        features=["h2", "h3", "bold", "italic", "ol", "ul", "link", "document-link"]
    )
    video = models.ForeignKey(
        "media_library.Video",
        verbose_name=_("educational video"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    publication_date = models.DateField(default=timezone.localdate, db_index=True)

    is_anonymised = models.BooleanField(
        _("fully anonymised"),
        default=False,
        help_text=_(
            "No name, face, date of birth, record number, exact date or other identifying detail "
            "appears in the text, images, file names or video."
        ),
    )
    consent_confirmed = models.BooleanField(
        _("patient consent on file"),
        default=False,
        help_text=_("Written consent for educational publication is held by the hospital."),
    )
    approved_by = models.CharField(
        max_length=120, blank=True, help_text=_("Clinician who approved publication. Not public.")
    )

    content_panels = BasePage.content_panels + [
        MultiFieldPanel(
            [
                HelpPanel(
                    _(
                        "Never enter anything that could identify a patient. A case cannot be "
                        "published until all three items below are complete."
                    )
                ),
                FieldPanel("is_anonymised"),
                FieldPanel("consent_confirmed"),
                FieldPanel("approved_by"),
            ],
            heading=_("Approval"),
        ),
        FieldRowPanel([FieldPanel("category"), FieldPanel("publication_date")]),
        FieldPanel("summary"),
        FieldPanel("image", widget=CropImageChooser("case-card", "case-cover", "share")),
        FieldPanel("description"),
        InlinePanel("images", label=_("image"), heading=_("Approved images")),
        FieldPanel("video"),
    ]
    search_fields = BasePage.search_fields + [
        index.SearchField("summary"),
        index.SearchField("description"),
        index.RelatedFields("category", [index.SearchField("name"), index.SearchField("name_kn")]),
        index.FilterField("publication_date"),
        index.FilterField("category_id"),
        index.FilterField("is_anonymised"),
        index.FilterField("consent_confirmed"),
        index.FilterField("approved_by"),
    ]
    base_form_class = ClinicalCaseForm
    parent_page_types = ["cases.CaseIndexPage"]
    subpage_types = []
    template = "cases/case.html"

    objects = PageManager.from_queryset(ClinicalCaseQuerySet)()

    class Meta:
        verbose_name = _("clinical case")

    @property
    def is_approved(self):
        return bool(self.is_anonymised and self.consent_confirmed and self.approved_by)

    def save(self, *args, **kwargs):
        # Last line of defence, covering scheduled and bulk publishing as well as the editor.
        if self.live and not self.is_approved:
            raise ValidationError(
                _("A case cannot be live without anonymisation, consent and approval.")
            )
        return super().save(*args, **kwargs)


class CaseImage(Orderable):
    case = ParentalKey(ClinicalCasePage, on_delete=models.CASCADE, related_name="images")
    image = models.ForeignKey("wagtailimages.Image", on_delete=models.PROTECT, related_name="+")
    caption = models.CharField(max_length=250, blank=True)

    panels = [
        FieldPanel("image", widget=CropImageChooser("case-image")),
        FieldPanel("caption"),
    ]
