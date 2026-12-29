import json
import re

from django import template
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from apps.core.context import language_links
from apps.core.models import translated

register = template.Library()


@register.filter
def tr(obj, field):
    """{{ hospital|tr:"address" }}: a bilingual field in the active language."""
    return translated(obj, field)


@register.filter
def tel(number):
    """Phone number in the form tel: links need."""
    return re.sub(r"[^\d+]", "", number or "")


@register.simple_tag(takes_context=True)
def page_languages(context):
    return language_links(context["request"], context.get("page"))


@register.simple_tag(takes_context=True)
def absolute(context, path):
    return context["request"].build_absolute_uri(path) if path else ""


@register.simple_tag
def icon(name, css="size-5"):
    """Inline an icon from the sprite. Icons are decorative; put the label in text."""
    return format_html(
        '<svg class="{} shrink-0" aria-hidden="true" focusable="false">'
        '<use href="{}#{}"></use></svg>',
        css,
        static("img/icons.svg"),
        name,
    )


@register.simple_tag(takes_context=True)
def structured_data(context):
    """schema.org description of the hospital, built only from CMS values that are filled in."""
    hospital, social, request = context["hospital"], context["social"], context["request"]
    data = {
        "@context": "https://schema.org",
        "@type": "Hospital",
        "name": hospital.name,
        "url": request.build_absolute_uri("/"),
        "telephone": tel(hospital.phone),
        "email": hospital.email,
        "address": hospital.address.replace("\r", "").replace("\n", ", "),
        "sameAs": [link["url"] for link in social.links if link["key"] != "whatsapp"],
    }
    data = {key: value for key, value in data.items() if value}
    text = json.dumps(data, ensure_ascii=False)
    text = text.replace("<", "\\u003C").replace(">", "\\u003E").replace("&", "\\u0026")
    return mark_safe(f'<script type="application/ld+json">{text}</script>')  # noqa: S308 (escaped above)
