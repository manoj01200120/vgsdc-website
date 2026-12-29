import json
import re

from django import template
from django.templatetags.static import static
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe

from apps.core.context import language_links
from apps.core.image_crops import renditions, saved_crop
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
def placed_picture(context, image, placement, sizes="100vw", alt=None, **attrs):
    """A responsive <picture>, cut exactly as saved in the CMS crop editor."""
    made = renditions(image, placement, ["webp", "jpeg"], context.get("request"))

    def srcset(kind):
        # Small originals are not enlarged, so two sizes can turn out the same.
        by_width = {item.width: item for item in made[kind]}
        return ", ".join(f"{item.url} {width}w" for width, item in sorted(by_width.items()))

    largest = made["jpeg"][-1]
    attrs = {
        "src": largest.url,
        "srcset": srcset("jpeg"),
        "sizes": sizes,
        "width": largest.width,
        "height": largest.height,
        "alt": image.default_alt_text if alt is None else alt,
        **attrs,
    }
    return format_html(
        '<picture><source type="image/webp" srcset="{}" sizes="{}"><img{}></picture>',
        srcset("webp"),
        sizes,
        format_html_join("", ' {}="{}"', attrs.items()),
    )


@register.simple_tag(takes_context=True)
def placed_image(context, image, placement, format="webp", box=None):
    """One rendition, for use with "as". "box" is a larger limit, such as 1800x1400."""
    if not image:
        return None
    limit = tuple(int(side) for side in box.split("x")) if box else None
    return renditions(image, placement, [format], context.get("request"), box=limit)[format][-1]


@register.simple_tag(takes_context=True)
def placed_shape(context, image, placement):
    """The shape chosen in the crop editor, where a placement allows several."""
    crop = saved_crop(image, placement, context.get("request"))
    return crop.shape if crop else ""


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
