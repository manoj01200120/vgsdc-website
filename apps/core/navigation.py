from django.conf import settings
from django.core.cache import cache
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from wagtail.models import Locale

from .models import MenuGroup

MENU_CACHE_KEYS = [f"menu:{code}" for code, _name in settings.LANGUAGES]


def _load(site):
    root = site.root_page.localized
    # Only the first two levels can be in the menu: /about/ and /about/vision-and-mission/.
    pages = (
        root.get_descendants()
        .live()
        .public()
        .filter(show_in_menus=True, depth__lte=root.depth + 2)
        .specific()
    )
    return [
        {
            "title": page.title,
            "url": page.get_url(current_site=site),
            "group": getattr(page, "menu_group", MenuGroup.TOP),
            "kind": page.specific_class.__name__,
        }
        for page in pages
    ]


def menu_items(site):
    key = f"menu:{Locale.get_active().language_code}"
    items = cache.get(key)
    if items is None:
        items = _load(site)
        cache.set(key, items, 300)
    return items


def build_menu(site, path):
    """Main menu entries in display order. Grouped pages become a dropdown."""
    items = menu_items(site)
    labels = {
        MenuGroup.ABOUT: _("About"),
        MenuGroup.CARE: _("Care"),
        MenuGroup.PATIENTS: _("For patients"),
    }
    entries, footer, groups = [], [], {}
    by_kind = {}
    for item in items:
        item = {**item, "active": path == item["url"]}
        by_kind.setdefault(item["kind"], item)
        group = item["group"]
        if group == MenuGroup.FOOTER:
            footer.append(item)
        elif group in labels:
            if group not in groups:
                groups[group] = {"title": labels[group], "children": [], "active": False}
                entries.append(groups[group])
            groups[group]["children"].append(item)
            groups[group]["active"] |= path.startswith(item["url"])
        else:
            item["active"] = path.startswith(item["url"])
            entries.append(item)
    privacy = next((item["url"] for item in footer if "privacy" in item["url"]), "#")
    return {
        "privacy_url": privacy,
        "entries": entries,
        "footer": footer,
        "by_kind": by_kind,
        "language": get_language(),
    }
