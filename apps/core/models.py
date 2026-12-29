"""Site-wide settings and the base class for every page.

Settings and other non-page content store Kannada beside English in "<field>_kn"
columns. Templates read them with {{ object|tr:"field" }}, which falls back to
English when the Kannada column is empty. Pages use Wagtail's own translations.
"""

import re

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import (
    FieldPanel,
    FieldRowPanel,
    HelpPanel,
    InlinePanel,
    MultiFieldPanel,
    ObjectList,
    TabbedInterface,
)
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.models import Orderable, Page

from .forms import ColourInput
from .image_crops import CropImageChooser
from .validators import HostValidator, contrast_ratio, validate_hex_colour, validate_phone


def translated(obj, field):
    """Value of a bilingual field in the active language, falling back to English."""
    if get_language() == "kn":
        kannada = getattr(obj, f"{field}_kn", "")
        if kannada:
            return kannada
    return getattr(obj, field, "")


class Weekday(models.IntegerChoices):
    MONDAY = 0, _("Monday")
    TUESDAY = 1, _("Tuesday")
    WEDNESDAY = 2, _("Wednesday")
    THURSDAY = 3, _("Thursday")
    FRIDAY = 4, _("Friday")
    SATURDAY = 5, _("Saturday")
    SUNDAY = 6, _("Sunday")


class OpeningTimeBase(models.Model):
    """A day with a start and end time, shared by hospital hours and doctor timings."""

    day = models.PositiveSmallIntegerField(choices=Weekday.choices)
    opens = models.TimeField(_("from"), null=True, blank=True)
    closes = models.TimeField(_("to"), null=True, blank=True)

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if bool(self.opens) != bool(self.closes):
            raise ValidationError(_("Enter both times, or leave both empty."))
        if self.opens and self.closes and self.closes <= self.opens:
            raise ValidationError({"closes": _("The end time must be after the start time.")})


# --- Settings -------------------------------------------------------------


@register_setting(icon="home", order=100)
class HospitalSettings(ClusterableModel, BaseSiteSetting):
    name = models.CharField(_("hospital name"), max_length=120, default="VGSDC")
    name_kn = models.CharField(_("hospital name (Kannada)"), max_length=120, blank=True)
    tagline = models.CharField(max_length=160, blank=True)
    tagline_kn = models.CharField(_("tagline (Kannada)"), max_length=160, blank=True)
    footer_text = models.TextField(blank=True, max_length=400)
    footer_text_kn = models.TextField(_("footer text (Kannada)"), blank=True, max_length=400)

    phone = models.CharField(
        _("main phone number"), max_length=20, blank=True, validators=[validate_phone]
    )
    emergency_phone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    email = models.EmailField(_("public email address"), blank=True)
    address = models.TextField(blank=True, max_length=400)
    address_kn = models.TextField(_("address (Kannada)"), blank=True, max_length=400)
    hours_note = models.CharField(
        max_length=160, blank=True, help_text=_("Shown under the working hours.")
    )
    hours_note_kn = models.CharField(_("hours note (Kannada)"), max_length=160, blank=True)
    map_url = models.URLField(
        _("Google Maps link"),
        max_length=600,
        blank=True,
        validators=[HostValidator("google.com", "goo.gl")],
        help_text=_("In Google Maps choose Share, then copy the link."),
    )
    map_embed_url = models.URLField(
        _("Google Maps embed address"),
        max_length=1200,
        blank=True,
        validators=[HostValidator("www.google.com", path_prefix="/maps")],
        help_text=_(
            'In Google Maps choose Share, then Embed a map. Paste only the address inside src="…".'
        ),
    )
    notification_email = models.EmailField(
        _("staff notification address"),
        blank=True,
        help_text=_(
            "Receives a short alert for each new request. Alerts never contain patient details."
        ),
    )
    show_sample_notice = models.BooleanField(
        _("show the sample content notice"),
        default=True,
        help_text=_("Turn off once all sample content has been replaced."),
    )

    edit_handler = TabbedInterface(
        [
            ObjectList(
                [
                    FieldPanel("name"),
                    FieldPanel("name_kn"),
                    FieldPanel("tagline"),
                    FieldPanel("tagline_kn"),
                    FieldPanel("footer_text"),
                    FieldPanel("footer_text_kn"),
                    FieldPanel("show_sample_notice"),
                ],
                heading=_("Hospital"),
            ),
            ObjectList(
                [
                    FieldPanel("phone"),
                    FieldPanel("emergency_phone"),
                    FieldPanel("email"),
                    FieldPanel("address"),
                    FieldPanel("address_kn"),
                    FieldPanel("map_url"),
                    FieldPanel("map_embed_url"),
                    FieldPanel("notification_email"),
                ],
                heading=_("Contact"),
            ),
            ObjectList(
                [
                    InlinePanel("working_hours", label=_("day"), heading=_("Working hours")),
                    FieldPanel("hours_note"),
                    FieldPanel("hours_note_kn"),
                ],
                heading=_("Working hours"),
            ),
        ]
    )

    class Meta:
        verbose_name = _("hospital information")

    def __str__(self):
        return self.name


class WorkingHours(Orderable, OpeningTimeBase):
    settings = ParentalKey(HospitalSettings, on_delete=models.CASCADE, related_name="working_hours")

    panels = [
        FieldPanel("day"),
        FieldRowPanel([FieldPanel("opens"), FieldPanel("closes")]),
        HelpPanel(_("Leave both times empty to show the day as closed.")),
    ]

    class Meta(Orderable.Meta):
        verbose_name_plural = _("working hours")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(opens__isnull=True, closes__isnull=True)
                | models.Q(closes__gt=models.F("opens")),
                name="working_hours_valid_times",
            )
        ]

    def __str__(self):
        return self.get_day_display()


class FontChoice(models.TextChoices):
    ANEK = "anek", _("Anek (modern, designed for English and Kannada)")
    SERIF = "serif", _("Source Serif and Noto Serif Kannada (classic)")
    NOTO = "noto", _("Noto Sans (neutral)")


FONT_STACKS = {
    FontChoice.ANEK: '"Anek Latin Variable", "Anek Kannada Variable", system-ui, sans-serif',
    FontChoice.SERIF: '"Source Serif 4 Variable", "Noto Serif Kannada Variable", Georgia, serif',
    FontChoice.NOTO: '"Noto Sans Variable", "Noto Sans Kannada Variable", system-ui, sans-serif',
}


@register_setting(icon="view", order=110)
class BrandingSettings(BaseSiteSetting):
    logo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("A transparent PNG or WebP. Until one is chosen, a temporary mark is shown."),
    )
    logo_on_dark = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Optional light version for the dark footer."),
    )
    favicon = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Square image, at least 192 × 192 pixels."),
    )
    default_social_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Shown when a page without its own image is shared on social media."),
    )
    colour_primary = models.CharField(
        _("primary colour"),
        max_length=7,
        default="#1D5FBF",
        validators=[validate_hex_colour],
        help_text=_("Buttons and links."),
    )
    colour_ink = models.CharField(
        _("dark colour"),
        max_length=7,
        default="#0B2550",
        validators=[validate_hex_colour],
        help_text=_("Text, footer and dark sections."),
    )
    colour_tint = models.CharField(
        _("pale colour"),
        max_length=7,
        default="#EAF2FC",
        validators=[validate_hex_colour],
        help_text=_("Soft section backgrounds."),
    )
    colour_glow = models.CharField(
        _("highlight colour"),
        max_length=7,
        default="#8DBBF2",
        validators=[validate_hex_colour],
        help_text=_("Decoration and details on dark sections."),
    )
    heading_font = models.CharField(
        max_length=10, choices=FontChoice.choices, default=FontChoice.ANEK
    )
    body_font = models.CharField(max_length=10, choices=FontChoice.choices, default=FontChoice.ANEK)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("logo", widget=CropImageChooser("logo")),
                FieldPanel("logo_on_dark", widget=CropImageChooser("logo-dark")),
                FieldPanel("favicon", widget=CropImageChooser("favicon")),
                FieldPanel("default_social_image", widget=CropImageChooser("share")),
            ],
            heading=_("Logo and images"),
        ),
        MultiFieldPanel(
            [
                FieldPanel("colour_primary", widget=ColourInput),
                FieldPanel("colour_ink", widget=ColourInput),
                FieldPanel("colour_tint", widget=ColourInput),
                FieldPanel("colour_glow", widget=ColourInput),
            ],
            heading=_("Colours"),
        ),
        MultiFieldPanel(
            [FieldPanel("heading_font"), FieldPanel("body_font")], heading=_("Typography")
        ),
    ]

    class Meta:
        verbose_name = _("branding")

    def clean(self):
        """Refuse colour choices that would make text hard to read (WCAG AA)."""
        super().clean()
        errors = {}
        message = _("Text would be hard to read (contrast %(ratio).1f, needs %(needed)s).")
        for field, against, needed in [
            ("colour_primary", "#FFFFFF", 4.5),
            ("colour_primary", self.colour_tint, 4.5),
            ("colour_ink", self.colour_tint, 7),
            ("colour_ink", self.colour_glow, 4.5),
        ]:
            try:
                ratio = contrast_ratio(getattr(self, field), against)
            except (ValueError, IndexError):
                continue  # The colour format error is already reported by the field.
            if ratio < needed:
                errors[field] = ValidationError(message, params={"ratio": ratio, "needed": needed})
        if errors:
            raise ValidationError(errors)

    @property
    def heading_stack(self):
        return FONT_STACKS[self.heading_font]

    @property
    def body_stack(self):
        return FONT_STACKS[self.body_font]


@register_setting(icon="radio-full", order=120)
class HeroAnimationSettings(BaseSiteSetting):
    """Controls the concentric waves behind every public page."""

    enabled = models.BooleanField(
        _("animate the background"),
        default=True,
        help_text=_("When off, the rings are shown as a still picture."),
    )
    ring_count = models.PositiveSmallIntegerField(
        _("number of rings"),
        default=9,
        validators=[MinValueValidator(4), MaxValueValidator(12)],
        help_text=_("4 to 12."),
    )
    cycle_seconds = models.PositiveSmallIntegerField(
        _("seconds per movement"),
        default=14,
        validators=[MinValueValidator(6), MaxValueValidator(40)],
        help_text=_("6 to 40. Higher is slower and calmer."),
    )
    travel = models.PositiveSmallIntegerField(
        _("inward and outward movement"),
        default=45,
        validators=[MaxValueValidator(100)],
        help_text=_("0 to 100."),
    )
    shadow = models.PositiveSmallIntegerField(
        _("shadow depth"),
        default=55,
        validators=[MaxValueValidator(100)],
        help_text=_("0 to 100."),
    )
    colour_outer = models.CharField(
        _("outer ring colour"), max_length=7, default="#FFFFFF", validators=[validate_hex_colour]
    )
    colour_inner = models.CharField(
        _("inner ring colour"), max_length=7, default="#3F86DE", validators=[validate_hex_colour]
    )
    follow_pointer = models.BooleanField(
        _("tilt slightly towards the pointer"), default=True, help_text=_("Desktop only.")
    )
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        FieldPanel("enabled"),
        FieldPanel("follow_pointer"),
        FieldPanel(
            "ring_count", help_text=_("4 to 12, counted from corner to corner of the screen.")
        ),
        FieldPanel(
            "cycle_seconds",
            heading=_("seconds per wave"),
            help_text=_("6 to 40. Higher is slower and calmer."),
        ),
        FieldPanel(
            "travel", heading=_("wave height"), help_text=_("0 to 100. At 0 the surface is flat.")
        ),
        FieldPanel("shadow"),
        FieldPanel("colour_outer", heading=_("surface colour"), widget=ColourInput),
        FieldPanel("colour_inner", heading=_("shadow colour"), widget=ColourInput),
        HelpPanel(
            _(
                "The waves appear behind every public page. Very dark colours are lightened so "
                "that text stays readable. Visitors can always pause the movement, and it starts "
                "paused for people who ask their device for reduced motion."
            )
        ),
    ]

    class Meta:
        verbose_name = _("homepage animation")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ring_count__range=(4, 12)), name="hero_ring_count_range"
            )
        ]


@register_setting(icon="link-external", order=130)
class SocialSettings(BaseSiteSetting):
    instagram = models.URLField(blank=True, validators=[HostValidator("instagram.com")])
    facebook = models.URLField(blank=True, validators=[HostValidator("facebook.com", "fb.com")])
    x = models.URLField("X", blank=True, validators=[HostValidator("x.com", "twitter.com")])
    linkedin = models.URLField(
        "LinkedIn", blank=True, validators=[HostValidator("linkedin.com", "lnkd.in")]
    )
    whatsapp_number = models.CharField(
        _("WhatsApp number"),
        max_length=20,
        blank=True,
        validators=[validate_phone],
        help_text=_("Include the country code, such as +91 98765 43210."),
    )
    whatsapp_message = models.CharField(_("WhatsApp opening message"), max_length=200, blank=True)
    whatsapp_message_kn = models.CharField(
        _("WhatsApp opening message (Kannada)"), max_length=200, blank=True
    )
    show_qr_codes = models.BooleanField(_("show QR codes on the contact page"), default=True)

    panels = [
        FieldPanel("instagram"),
        FieldPanel("facebook"),
        FieldPanel("x"),
        FieldPanel("linkedin"),
        MultiFieldPanel(
            [
                FieldPanel("whatsapp_number"),
                FieldPanel("whatsapp_message"),
                FieldPanel("whatsapp_message_kn"),
            ],
            heading="WhatsApp",
        ),
        FieldPanel("show_qr_codes"),
        HelpPanel(template="core/admin/qr_help.html", heading=_("QR codes for print")),
    ]

    class Meta:
        verbose_name = _("social media")

    def clean(self):
        super().clean()
        if self.whatsapp_number and not self.whatsapp_number.startswith("+"):
            raise ValidationError(
                {"whatsapp_number": _("Start the number with + and the country code.")}
            )

    @property
    def whatsapp_url(self):
        from urllib.parse import urlencode

        if not self.whatsapp_number:
            return ""
        url = "https://wa.me/" + re.sub(r"\D", "", self.whatsapp_number)
        message = translated(self, "whatsapp_message")
        return f"{url}?{urlencode({'text': message})}" if message else url

    @property
    def links(self):
        """Configured networks only, so the site never shows a dead icon."""
        networks = [
            ("instagram", "Instagram", self.instagram),
            ("facebook", "Facebook", self.facebook),
            ("x", "X", self.x),
            ("linkedin", "LinkedIn", self.linkedin),
            ("whatsapp", "WhatsApp", self.whatsapp_url),
        ]
        return [{"key": key, "label": label, "url": url} for key, label, url in networks if url]


# --- Image crops ----------------------------------------------------------


class ImageCrop(models.Model):
    """The part of an image to show in one placement. See placements.py and image_crops.py."""

    image = models.ForeignKey("wagtailimages.Image", on_delete=models.CASCADE, related_name="crops")
    placement = models.CharField(max_length=30)
    shape = models.CharField(max_length=10, blank=True)
    left = models.PositiveIntegerField()
    top = models.PositiveIntegerField()
    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    file_hash = models.CharField(max_length=40, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    # A crop is part of the image. It must not count as a place where the image is used.
    wagtail_reference_index_ignore = True

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["image", "placement"], name="one_crop_per_placement"),
            models.CheckConstraint(
                condition=models.Q(width__gt=0, height__gt=0), name="image_crop_not_empty"
            ),
        ]

    def __str__(self):
        return f"{self.image_id}: {self.placement}"

    def fits(self, image):
        """False once a different file has been uploaded: the old crop would cut the wrong part."""
        return self.file_hash == image.file_hash

    def as_dict(self):
        return {"shape": self.shape, "area": [self.left, self.top, self.width, self.height]}


# --- Pages ----------------------------------------------------------------


class MenuGroup(models.TextChoices):
    TOP = "top", _("On its own")
    ABOUT = "about", _("Under “About”")
    CARE = "care", _("Under “Care”")
    PATIENTS = "patients", _("Under “For patients”")
    FOOTER = "footer", _("Footer only")


class BasePage(Page):
    """Fields every public page shares: menu position, sharing image, sample label."""

    social_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Shown when this page is shared. 1200 × 630 pixels works best."),
    )
    menu_group = models.CharField(
        _("menu position"), max_length=10, choices=MenuGroup.choices, default=MenuGroup.TOP
    )
    is_sample = models.BooleanField(
        _("sample content"),
        default=False,
        help_text=_("Labels this page as sample content. Untick once the real details are in."),
    )

    promote_panels = [
        MultiFieldPanel(
            [
                FieldPanel("slug"),
                FieldPanel("seo_title"),
                FieldPanel("search_description"),
                FieldPanel("social_image", widget=CropImageChooser("share")),
            ],
            heading=_("Search engines and sharing"),
        ),
        MultiFieldPanel([FieldPanel("show_in_menus"), FieldPanel("menu_group")], heading=_("Menu")),
        FieldPanel("is_sample"),
    ]

    class Meta:
        abstract = True

    @property
    def summary_text(self):
        """Fallback description for search engines and cards."""
        return self.search_description or getattr(self, "summary", "") or ""

    def get_sitemap_urls(self, request=None):
        # An alias shows another language's text, so only the original is listed.
        return [] if self.alias_of_id else super().get_sitemap_urls(request)


def in_same_language(queryset, page):
    """Live, public items of a page queryset in the given page's language."""
    return queryset.live().public().filter(locale_id=page.locale_id)


def localized_live(pages, page):
    """Map linked pages to the given page's language and drop unpublished ones.

    Relationships are stored against whichever language the editor picked, so
    they are matched on translation_key rather than on primary key.
    """
    pages = list(pages)
    if not pages:
        return []
    model = type(pages[0])
    found = in_same_language(model.objects.all(), page).filter(
        translation_key__in=[item.translation_key for item in pages]
    )
    by_key = {item.translation_key: item for item in found}
    return [by_key[item.translation_key] for item in pages if item.translation_key in by_key]
