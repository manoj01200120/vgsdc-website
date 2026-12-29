from django.core.cache import cache
from django.db.models.signals import post_delete
from django.dispatch import receiver
from wagtail.models import Page
from wagtail.signals import page_published, page_slug_changed, page_unpublished, post_page_move

from .navigation import MENU_CACHE_KEYS


@receiver([page_published, page_unpublished, page_slug_changed, post_page_move])
def clear_menu(sender, **kwargs):
    cache.delete_many(MENU_CACHE_KEYS)


@receiver(post_delete)
def clear_menu_after_delete(sender, **kwargs):
    if issubclass(sender, Page):
        cache.delete_many(MENU_CACHE_KEYS)
