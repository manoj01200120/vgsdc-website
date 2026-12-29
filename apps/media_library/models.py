"""Videos, gallery items and testimonials, with a consent gate on publishing."""

import re
from urllib.parse import parse_qs, urlsplit

from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import models
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import (
    FieldPanel,
    HelpPanel,
    MultiFieldPanel,
    PublishingPanel,
)
from wagtail.models import DraftStateMixin, PreviewableMixin, RevisionMixin
from wagtail.search import index

from apps.core.image_crops import CropImageChooser
from apps.core.models import BasePage
from apps.core.validators import HostValidator, UploadValidator


class ContentLanguage(models.TextChoices):
    ENGLISH = "en", "English"
    KANNADA = "kn", "ಕನ್ನಡ"
    HINDI = "hi", "हिन्दी"
    TAMIL = "ta", "தமிழ்"
    TELUGU = "te", "తెలుగు"
    MALAYALAM = "ml", "മലയാളം"
    MARATHI = "mr", "मराठी"
    URDU = "ur", "اردو"


def consent_field():
    return models.BooleanField(
        _("approval and consent confirmed"),
        default=False,
        help_text=_(
            "Tick only when the hospital has approved this item and holds written consent from "
            "anyone who appears in it or is quoted. Required before publishing."
        ),
    )


class ApprovalMixin(models.Model):
    """Nothing involving a patient goes live until consent has been recorded."""

    consent_confirmed = consent_field()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        # Last line of defence, covering scheduled and bulk publishing as well as the editor.
        if self.live and self.approval_error:
            raise ValidationError(self.approval_error)
        super().save(*args, **kwargs)

    @property
    def approval_error(self):
        if not self.consent_confirmed:
            return _("This cannot be published until approval and consent are confirmed.")
        return None


class LiveQuerySet(models.QuerySet):
    def public(self):
        return self.filter(live=True, consent_confirmed=True)


# --- Videos ---------------------------------------------------------------

_YOUTUBE_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def video_embed_url(url):
    """Privacy-friendly player address for a YouTube or Vimeo link, or "" if unrecognised."""
    parts = urlsplit(url)
    host = (parts.hostname or "").removeprefix("www.").removeprefix("m.")
    segments = [segment for segment in parts.path.split("/") if segment]
    if host == "youtu.be" and segments:
        video_id = segments[0]
    elif host == "youtube.com" and segments[:1] == ["watch"]:
        video_id = parse_qs(parts.query).get("v", [""])[0]
    elif host == "youtube.com" and len(segments) == 2 and segments[0] in ("embed", "shorts"):
        video_id = segments[1]
    elif host in ("vimeo.com", "player.vimeo.com") and segments and segments[-1].isdigit():
        return f"https://player.vimeo.com/video/{segments[-1]}?dnt=1&autoplay=1"
    else:
        return ""
    if not _YOUTUBE_ID.fullmatch(video_id):
        return ""
    return f"https://www.youtube-nocookie.com/embed/{video_id}?autoplay=1&rel=0"


class Video(index.Indexed, models.Model):
    """One approved video, reusable in the gallery, procedures, testimonials and cases."""

    title = models.CharField(max_length=160)
    title_kn = models.CharField(_("title (Kannada)"), max_length=160, blank=True)
    url = models.URLField(
        _("YouTube or Vimeo link"),
        blank=True,
        validators=[HostValidator("youtube.com", "youtu.be", "vimeo.com")],
    )
    file = models.FileField(
        _("or upload a video"),
        upload_to="videos/%Y/",
        blank=True,
        validators=[UploadValidator(["mp4", "webm"], settings.MAX_VIDEO_UPLOAD_SIZE)],
        help_text=_("MP4 or WebM, up to 200 MB."),
    )
    captions = models.FileField(
        upload_to="captions/%Y/",
        blank=True,
        validators=[UploadValidator(["vtt"], 1024 * 1024)],
        help_text=_("Optional WebVTT subtitles for an uploaded video."),
    )
    poster = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name=_("cover image"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    language = models.CharField(
        max_length=2, choices=ContentLanguage.choices, default=ContentLanguage.ENGLISH
    )
    consent_confirmed = consent_field()
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        FieldPanel("title"),
        FieldPanel("title_kn"),
        MultiFieldPanel(
            [FieldPanel("url"), FieldPanel("file"), FieldPanel("captions")], heading=_("Video")
        ),
        FieldPanel("poster", widget=CropImageChooser("video-cover")),
        FieldPanel("language"),
        FieldPanel("consent_confirmed"),
        HelpPanel(_("A video without confirmed consent is never shown on the website.")),
    ]
    search_fields = [index.SearchField("title"), index.AutocompleteField("title")]

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # Exactly one source.
            models.CheckConstraint(
                condition=(models.Q(url="") & ~models.Q(file=""))
                | (~models.Q(url="") & models.Q(file="")),
                name="video_one_source",
            )
        ]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if bool(self.url) == bool(self.file):
            raise ValidationError(_("Add either a link or an uploaded file, not both."))
        if self.url and not self.embed_url:
            raise ValidationError({"url": _("This does not look like a link to a single video.")})

    @property
    def embed_url(self):
        return video_embed_url(self.url) if self.url else ""


# --- Gallery --------------------------------------------------------------


class GalleryCategory(models.TextChoices):
    HOSPITAL = "hospital", _("Hospital")
    FACILITIES = "facilities", _("Facilities")
    EDUCATION = "education", _("Health education")
    PROCEDURES = "procedures", _("Procedures")
    EVENTS = "events", _("Events")


class GalleryItem(ApprovalMixin, PreviewableMixin, DraftStateMixin, RevisionMixin, models.Model):
    title = models.CharField(max_length=160)
    title_kn = models.CharField(_("title (Kannada)"), max_length=160, blank=True)
    caption = models.CharField(max_length=300, blank=True)
    caption_kn = models.CharField(_("caption (Kannada)"), max_length=300, blank=True)
    category = models.CharField(
        max_length=12, choices=GalleryCategory.choices, default=GalleryCategory.HOSPITAL
    )
    image = models.ForeignKey(
        "wagtailimages.Image", null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    video = models.ForeignKey(
        Video, null=True, blank=True, on_delete=models.PROTECT, related_name="gallery_items"
    )
    sort_order = models.PositiveIntegerField(
        default=100, help_text=_("Lower numbers are shown first.")
    )
    is_sample = models.BooleanField(_("sample content"), default=False)
    _revisions = GenericRelation(
        "wagtailcore.Revision", related_query_name="gallery_item", for_concrete_model=False
    )

    objects = LiveQuerySet.as_manager()

    panels = [
        FieldPanel("title"),
        FieldPanel("title_kn"),
        FieldPanel("caption"),
        FieldPanel("caption_kn"),
        MultiFieldPanel(
            [FieldPanel("image", widget=CropImageChooser("gallery")), FieldPanel("video")],
            heading=_("Choose a photograph or a video"),
        ),
        FieldPanel("category"),
        FieldPanel("sort_order"),
        FieldPanel("consent_confirmed"),
        FieldPanel("is_sample"),
        PublishingPanel(),
    ]

    class Meta:
        ordering = ["sort_order", "-pk"]
        indexes = [models.Index(fields=["live", "category", "sort_order"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(image__isnull=False, video__isnull=True)
                | models.Q(image__isnull=True, video__isnull=False),
                name="gallery_item_one_medium",
            )
        ]

    def __str__(self):
        return self.title

    @property
    def revisions(self):
        return self._revisions

    def clean(self):
        super().clean()
        if bool(self.image_id) == bool(self.video_id):
            raise ValidationError(_("Choose either a photograph or a video."))

    def get_preview_template(self, request, mode_name):
        return "media_library/preview_gallery_item.html"


# --- Testimonials ---------------------------------------------------------


class Testimonial(ApprovalMixin, PreviewableMixin, DraftStateMixin, RevisionMixin, models.Model):
    display_name = models.CharField(
        max_length=80,
        help_text=_("As the patient agreed to be named, such as initials or a first name."),
    )
    quote = models.TextField(_("testimonial"), blank=True, max_length=1200)
    language = models.CharField(
        max_length=2, choices=ContentLanguage.choices, default=ContentLanguage.ENGLISH
    )
    translation = models.TextField(
        _("English translation"),
        blank=True,
        max_length=1200,
        help_text=_("Optional, for testimonials in another language."),
    )
    video = models.ForeignKey(
        Video, null=True, blank=True, on_delete=models.PROTECT, related_name="testimonials"
    )
    procedure = models.ForeignKey(
        "care.ProcedurePage",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Also shows the testimonial on this procedure's page."),
    )
    is_featured = models.BooleanField(_("show on the homepage"), default=False)
    sort_order = models.PositiveIntegerField(
        default=100, help_text=_("Lower numbers are shown first.")
    )
    is_sample = models.BooleanField(_("sample content"), default=False)
    _revisions = GenericRelation(
        "wagtailcore.Revision", related_query_name="testimonial", for_concrete_model=False
    )

    objects = LiveQuerySet.as_manager()

    panels = [
        FieldPanel("display_name"),
        FieldPanel("quote"),
        FieldPanel("language"),
        FieldPanel("translation"),
        FieldPanel("video"),
        FieldPanel("procedure"),
        FieldPanel("is_featured"),
        FieldPanel("sort_order"),
        FieldPanel("consent_confirmed"),
        FieldPanel("is_sample"),
        PublishingPanel(),
    ]

    class Meta:
        ordering = ["sort_order", "-pk"]
        indexes = [models.Index(fields=["live", "is_featured", "sort_order"])]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(quote="") | models.Q(video__isnull=False),
                name="testimonial_has_content",
            )
        ]

    def __str__(self):
        return self.display_name

    @property
    def revisions(self):
        return self._revisions

    def clean(self):
        super().clean()
        if not self.quote and not self.video_id:
            raise ValidationError(_("Add the testimonial text, a video, or both."))

    def get_preview_template(self, request, mode_name):
        return "media_library/preview_testimonial.html"


# --- Pages ----------------------------------------------------------------


class GalleryPage(BasePage):
    intro = models.TextField(blank=True, max_length=500)

    content_panels = BasePage.content_panels + [
        FieldPanel("intro"),
        HelpPanel(_("Add photographs and videos under Media library, then Gallery.")),
    ]
    max_count_per_parent = 1
    parent_page_types = ["pages.HomePage"]
    subpage_types = []
    template = "media_library/gallery.html"

    class Meta:
        verbose_name = _("photo and video gallery")

    @property
    def summary(self):
        return self.intro

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        items = GalleryItem.objects.public().select_related("image", "video", "video__poster")
        used = set(items.order_by().values_list("category", flat=True).distinct())
        selected = request.GET.get("category", "")
        if selected in used:
            items = items.filter(category=selected)
            context["selected"] = selected
        context["categories"] = [c for c in GalleryCategory.choices if c[0] in used]
        context["items"] = Paginator(items, 24).get_page(request.GET.get("page"))
        return context


class TestimonialIndexPage(BasePage):
    intro = models.TextField(blank=True, max_length=500)

    content_panels = BasePage.content_panels + [
        FieldPanel("intro"),
        HelpPanel(_("Add testimonials under Media library, then Testimonials.")),
    ]
    max_count_per_parent = 1
    parent_page_types = ["pages.HomePage"]
    subpage_types = []
    template = "media_library/testimonial_index.html"

    class Meta:
        verbose_name = _("patient testimonials")

    @property
    def summary(self):
        return self.intro

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        items = Testimonial.objects.public().select_related("video", "video__poster", "procedure")
        used = set(items.order_by().values_list("language", flat=True).distinct())
        selected = request.GET.get("language", "")
        if selected in used:
            items = items.filter(language=selected)
            context["selected"] = selected
        context["testimonial_languages"] = [c for c in ContentLanguage.choices if c[0] in used]
        context["items"] = Paginator(items, 12).get_page(request.GET.get("page"))
        return context
