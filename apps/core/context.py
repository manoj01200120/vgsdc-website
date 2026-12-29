from django.conf import settings
from django.urls import translate_url
from django.utils.functional import SimpleLazyObject
from django.utils.translation import get_language
from wagtail.models import Site

from .models import BrandingSettings, HeroAnimationSettings, HospitalSettings, SocialSettings
from .navigation import build_menu


def language_links(request, page=None):
    """Links to the current page in every language, for the switcher and hreflang tags."""
    current = get_language()
    links = []
    translations = {}
    if page is not None and page.pk:
        translations = {
            item.locale.language_code: item
            for item in page.get_translations(inclusive=True).live().select_related("locale")
        }
    for code, name in [("en", "English"), ("kn", "ಕನ್ನಡ")]:
        if code in translations:
            item = translations[code]
            url, exact = item.get_url(request), not item.alias_of_id
        else:
            url, exact = translate_url("/", code), False
        links.append(
            {"code": code, "name": name, "url": url, "exact": exact, "active": code == current}
        )
    return links


def site_context(request):
    if request.path.startswith("/admin/") and not getattr(request, "is_preview", False):
        return {}
    site = SimpleLazyObject(lambda: Site.find_for_request(request))
    return {
        "hospital": SimpleLazyObject(lambda: HospitalSettings.for_request(request)),
        "branding": SimpleLazyObject(lambda: BrandingSettings.for_request(request)),
        "hero_animation": SimpleLazyObject(lambda: HeroAnimationSettings.for_request(request)),
        "social": SimpleLazyObject(lambda: SocialSettings.for_request(request)),
        "menu": SimpleLazyObject(lambda: build_menu(site, request.path)),
        "allow_indexing": settings.ALLOW_INDEXING,
    }
