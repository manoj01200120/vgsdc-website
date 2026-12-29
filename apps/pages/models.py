from django.db import models
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.fields import StreamField

from apps.care.models import SpecialityPage
from apps.core.image_crops import CropImageChooser
from apps.core.models import BasePage, in_same_language

from .blocks import BodyBlocks, HomeSections


class HomePage(BasePage):
    announcement = models.CharField(
        max_length=200, blank=True, help_text=_("Optional notice above the menu on the homepage.")
    )
    hero_title = models.CharField(_("main heading"), max_length=90)
    hero_text = models.TextField(_("introduction"), max_length=260, blank=True)
    hero_button_text = models.CharField(_("button text"), max_length=40, blank=True)
    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name=_("photograph"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Optional. Shown beside the main heading, or below it on phones."),
    )
    sections = StreamField(HomeSections(), blank=True)

    content_panels = BasePage.content_panels + [
        FieldPanel("announcement"),
        MultiFieldPanel(
            [
                FieldPanel("hero_title"),
                FieldPanel("hero_text"),
                FieldPanel("hero_button_text"),
                FieldPanel("hero_image", widget=CropImageChooser("hero", "share")),
            ],
            heading=_("Top of the page"),
        ),
        FieldPanel("sections"),
    ]
    parent_page_types = ["wagtailcore.Page"]
    template = "pages/home.html"

    class Meta:
        verbose_name = _("homepage")

    @property
    def summary(self):
        return self.hero_text

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["hero_specialities"] = in_same_language(SpecialityPage.objects, self)
        return context


class StandardPage(BasePage):
    """About, Vision and Mission, Privacy Policy and any other text page."""

    intro = models.TextField(blank=True, max_length=500)
    body = StreamField(BodyBlocks(), blank=True)

    content_panels = BasePage.content_panels + [FieldPanel("intro"), FieldPanel("body")]
    parent_page_types = ["pages.HomePage", "pages.StandardPage"]
    subpage_types = ["pages.StandardPage"]
    template = "pages/standard.html"

    class Meta:
        verbose_name = _("text page")

    @property
    def summary(self):
        return self.intro
