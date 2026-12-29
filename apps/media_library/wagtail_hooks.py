from django import forms
from django.utils.translation import gettext_lazy as _
from wagtail import hooks
from wagtail.admin.forms import WagtailAdminModelForm
from wagtail.admin.panels import ObjectList
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from .models import GalleryItem, Testimonial, Video


class ApprovalForm(WagtailAdminModelForm):
    """Explain a missing consent beside the checkbox instead of failing on publish."""

    def clean(self):
        cleaned = super().clean()
        if "action-publish" in self.data and not cleaned.get("consent_confirmed"):
            self.add_error(
                "consent_confirmed",
                forms.ValidationError(_("Confirm approval and consent before publishing.")),
            )
        return cleaned


class VideoViewSet(SnippetViewSet):
    model = Video
    icon = "media"
    menu_label = _("Videos")
    list_display = ["title", "language", "consent_confirmed", "created_at"]
    list_filter = ["language", "consent_confirmed"]


class GalleryItemViewSet(SnippetViewSet):
    model = GalleryItem
    icon = "image"
    menu_label = _("Gallery")
    list_display = ["title", "category", "live", "consent_confirmed"]
    list_filter = ["category", "live"]
    search_fields = ["title", "caption"]
    edit_handler = ObjectList(GalleryItem.panels, base_form_class=ApprovalForm)


class TestimonialViewSet(SnippetViewSet):
    model = Testimonial
    icon = "openquote"
    menu_label = _("Testimonials")
    list_display = ["display_name", "language", "procedure", "live", "is_featured"]
    list_filter = ["language", "live", "is_featured"]
    search_fields = ["display_name", "quote"]
    edit_handler = ObjectList(Testimonial.panels, base_form_class=ApprovalForm)


@register_snippet
class MediaLibraryGroup(SnippetViewSetGroup):
    items = (GalleryItemViewSet, VideoViewSet, TestimonialViewSet)
    menu_label = _("Media library")
    menu_icon = "media"
    menu_name = "media_library"
    menu_order = 250


@hooks.register("construct_main_menu")
def hide_generic_snippets_menu(request, menu_items):
    """Every snippet already has its own entry in the sidebar."""
    menu_items[:] = [item for item in menu_items if item.name != "snippets"]
