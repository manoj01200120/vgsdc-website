import io

import segno
from django.conf import settings
from django.db import connection
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.views.decorators.cache import cache_control, never_cache
from django.views.decorators.http import require_safe

from .models import BrandingSettings, HeroAnimationSettings, SocialSettings


@require_safe
@cache_control(max_age=3600)
def robots_txt(request):
    if settings.ALLOW_INDEXING:
        lines = [
            "User-agent: *",
            "Allow: /",
            "",
            f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}",
        ]
    else:
        lines = [
            "# Sample content: indexing is off until launch (ALLOW_INDEXING).",
            "User-agent: *",
            "Disallow: /",
        ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@require_safe
@cache_control(max_age=31536000, immutable=True)
def theme_css(request):
    """Brand colours, fonts and animation values from the CMS, as CSS variables.

    The link in base.html carries a version, so changes show immediately.
    """
    css = render_to_string(
        "core/theme.css",
        {
            "branding": BrandingSettings.for_request(request),
            "animation": HeroAnimationSettings.for_request(request),
        },
    )
    return HttpResponse(css, content_type="text/css")


@require_safe
@cache_control(max_age=300)
def social_qr(request, network, fmt):
    links = {link["key"]: link["url"] for link in SocialSettings.for_request(request).links}
    if network not in links or fmt not in ("svg", "png"):
        raise Http404
    code = segno.make(links[network], error="m", micro=False)
    output = io.BytesIO()
    if fmt == "svg":
        code.save(output, kind="svg", scale=8, border=3, dark="#0B2550", light="#FFFFFF")
        return HttpResponse(output.getvalue(), content_type="image/svg+xml")
    code.save(output, kind="png", scale=16, border=4)
    response = HttpResponse(output.getvalue(), content_type="image/png")
    response["Content-Disposition"] = f'attachment; filename="{network}-qr.png"'
    return response


@require_safe
@never_cache
def healthz(request):
    """For uptime monitoring: confirms that the app and the database respond."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")


def not_found(request, exception=None):
    return render(request, "404.html", status=404)


def server_error(request):
    # Avoid the normal page layout: it needs the database, which may be the cause.
    return HttpResponse(render_to_string("500.html"), status=500)
