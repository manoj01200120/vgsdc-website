from urllib.parse import urlsplit

from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from wagtail.models import Locale, Page, Site

from apps.accounts.roles import setup_roles
from apps.core.demo import content
from apps.core.demo.builder import add_page, update_translation
from apps.core.models import (
    BrandingSettings,
    HeroAnimationSettings,
    HospitalSettings,
    SocialSettings,
)
from apps.pages.models import HomePage


class Command(BaseCommand):
    help = "Create languages, staff roles, settings and the main pages. Safe to run again."

    @transaction.atomic
    def handle(self, **options):
        english = Locale.objects.get_or_create(language_code="en")[0]
        Locale.objects.get_or_create(language_code="kn")
        setup_roles()

        home = HomePage.objects.filter(locale=english).first() or self.create_home(english)
        site = Site.objects.filter(is_default_site=True).first() or Site(is_default_site=True)
        site.root_page = home
        site.site_name = site.site_name or "VGSDC"
        # Links in the sitemap, canonical tags and social previews use this address.
        address = urlsplit(settings.WAGTAILADMIN_BASE_URL)
        site.hostname = address.hostname
        site.port = address.port or (443 if address.scheme == "https" else 80)
        site.save()
        for model in (HospitalSettings, BrandingSettings, HeroAnimationSettings, SocialSettings):
            model.for_site(site)

        for kind, slug, group, in_menu, text, kannada in content.SECTIONS:
            fields = {
                "intro": text[1],
                "menu_group": group,
                "show_in_menus": in_menu,
                "search_description": text[1],
            }
            translation = None
            if kannada:
                translation = {
                    "title": kannada[0],
                    "intro": kannada[1],
                    "search_description": kannada[1],
                }
            if slug in content.THANK_YOU:
                fields["thank_you"], translation["thank_you"] = content.THANK_YOU[slug]
            add_page(home, apps.get_model(kind), slug, text[0], translation, **fields)
        self.stdout.write(self.style.SUCCESS("Site structure and staff roles are ready."))

    def create_home(self, english):
        root = Page.get_first_root_node()
        # Remove Wagtail's untouched "Welcome to your new Wagtail site!" page only.
        welcome = Page.objects.child_of(root).filter(slug="home", numchild=0).first()
        if welcome and type(welcome.specific) is Page:
            Site.objects.filter(root_page=welcome).delete()
            welcome.delete()
            root = Page.get_first_root_node()
        home = HomePage(slug="home", locale=english, **content.HOME["en"])
        root.add_child(instance=home)
        home.save_revision().publish()
        update_translation(home, content.HOME["kn"])
        return home
