"""Helpers that create a page and its Kannada counterpart."""

from wagtail.models import Locale


def add_page(parent, model, slug, title, translation=None, **fields):
    """Create a page once. Existing pages are returned untouched, so edits are never lost."""
    existing = model.objects.child_of(parent).filter(slug=slug).first()
    if existing:
        return existing
    many = {name: fields.pop(name) for name in ("specialities", "services") if name in fields}
    children = fields.pop("children", {})
    page = model(title=title, slug=slug, locale=parent.locale, **fields)
    for name, items in children.items():
        setattr(page, name, items)
    parent.add_child(instance=page)
    if many:
        for name, items in many.items():
            setattr(page, name, items)
        page.save()
    page.save_revision().publish()
    update_translation(page, translation)
    return page


def update_translation(page, translation):
    """Add the Kannada page. Without text it becomes an alias that shows the English."""
    kannada = Locale.objects.get(language_code="kn")
    if page.has_translation(kannada):
        return page.get_translation(kannada)
    copy = page.copy_for_translation(kannada, copy_parents=True, alias=not translation)
    if translation:
        for field, value in translation.items():
            setattr(copy, field, value)
        copy.save_revision().publish()
    return copy
