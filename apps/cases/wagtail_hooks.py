from django.utils.translation import gettext_lazy as _
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import CaseCategory


@register_snippet
class CaseCategoryViewSet(SnippetViewSet):
    model = CaseCategory
    icon = "tag"
    menu_label = _("Case categories")
    menu_name = "case_categories"
    menu_order = 260
    add_to_admin_menu = True
    list_display = ["name", "name_kn"]
    search_fields = ["name", "name_kn"]
