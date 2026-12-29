"""Homepage sections and page body blocks. Editors can add, reorder and remove them."""

from django.utils.translation import gettext_lazy as _
from wagtail import blocks

from apps.care.models import DoctorPage, ServicePage, SpecialityPage
from apps.core.image_crops import CropImageBlock
from apps.core.models import in_same_language
from apps.media_library.models import Testimonial

TEXT_FEATURES = ["bold", "italic", "link", "ul", "ol"]


class SectionBlock(blocks.StructBlock):
    heading = blocks.CharBlock(max_length=120)
    intro = blocks.TextBlock(max_length=400, required=False)


class PageListBlock(SectionBlock):
    """A section filled automatically from published pages in the visitor's language."""

    limit = blocks.IntegerBlock(min_value=1, max_value=12, default=6, label=_("how many to show"))

    def find(self, page):
        raise NotImplementedError

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["items"] = self.find(context["page"])[: value["limit"]]
        return context


class WelcomeBlock(SectionBlock):
    text = blocks.RichTextBlock(features=TEXT_FEATURES)
    image = CropImageBlock(required=False, placements=["welcome"])
    link_text = blocks.CharBlock(max_length=60, required=False)
    link_page = blocks.PageChooserBlock(required=False)

    class Meta:
        icon = "home"
        template = "pages/blocks/welcome.html"


class SpecialitiesBlock(PageListBlock):
    def find(self, page):
        return in_same_language(SpecialityPage.objects, page)

    class Meta:
        icon = "list-ul"
        template = "pages/blocks/specialities.html"


class ServicesBlock(PageListBlock):
    def find(self, page):
        return in_same_language(ServicePage.objects, page).filter(is_featured=True)

    class Meta:
        icon = "clipboard-list"
        template = "pages/blocks/services.html"


class DoctorsBlock(PageListBlock):
    def find(self, page):
        return (
            in_same_language(DoctorPage.objects, page)
            .filter(is_featured=True)
            .select_related("image")
        )

    class Meta:
        icon = "group"
        template = "pages/blocks/doctors.html"


class TestimonialsBlock(PageListBlock):
    def find(self, page):
        return (
            Testimonial.objects.public()
            .filter(is_featured=True)
            .select_related("video", "video__poster", "procedure")
        )

    class Meta:
        icon = "openquote"
        template = "pages/blocks/testimonials.html"


class FacilityBlock(blocks.StructBlock):
    title = blocks.CharBlock(max_length=80)
    text = blocks.TextBlock(max_length=240)
    image = CropImageBlock(required=False, placements=["facility"])


class FacilitiesBlock(SectionBlock):
    items = blocks.ListBlock(FacilityBlock(), min_num=1, max_num=8)

    class Meta:
        icon = "site"
        template = "pages/blocks/facilities.html"


class BannerBlock(SectionBlock):
    image = CropImageBlock(required=False, placements=["banner"])
    button_text = blocks.CharBlock(max_length=60, required=False)
    button_page = blocks.PageChooserBlock(required=False)

    class Meta:
        icon = "pick"
        label = _("Banner")
        template = "pages/blocks/banner.html"


class ContactBlock(SectionBlock):
    class Meta:
        icon = "mail"
        label = _("Contact and social media")
        template = "pages/blocks/contact.html"


class TextSectionBlock(blocks.StructBlock):
    text = blocks.RichTextBlock(features=["h2", "h3", *TEXT_FEATURES])

    class Meta:
        icon = "pilcrow"
        label = _("Text")
        template = "pages/blocks/text.html"


class HomeSections(blocks.StreamBlock):
    welcome = WelcomeBlock()
    specialities = SpecialitiesBlock()
    services = ServicesBlock()
    doctors = DoctorsBlock()
    facilities = FacilitiesBlock()
    testimonials = TestimonialsBlock()
    banner = BannerBlock()
    contact = ContactBlock()
    text = TextSectionBlock()


class ImageBlock(blocks.StructBlock):
    image = CropImageBlock(placements=["text-image"])
    caption = blocks.CharBlock(max_length=200, required=False)

    class Meta:
        icon = "image"
        template = "pages/blocks/image.html"


class StatementBlock(blocks.StructBlock):
    label = blocks.CharBlock(max_length=60)
    text = blocks.TextBlock(max_length=600)

    class Meta:
        icon = "openquote"
        label = _("Statement (vision or mission)")
        template = "pages/blocks/statement.html"


class PrinciplesBlock(blocks.StructBlock):
    heading = blocks.CharBlock(max_length=120)
    items = blocks.ListBlock(
        blocks.StructBlock(
            [
                ("title", blocks.CharBlock(max_length=80)),
                ("text", blocks.TextBlock(max_length=300)),
            ]
        )
    )

    class Meta:
        icon = "list-ul"
        label = _("Titled points")
        template = "pages/blocks/principles.html"


class BodyBlocks(blocks.StreamBlock):
    text = TextSectionBlock()
    image = ImageBlock()
    statement = StatementBlock()
    principles = PrinciplesBlock()
