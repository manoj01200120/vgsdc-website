import ipaddress
import time

from django.conf import settings
from django.core.cache import cache
from django.utils.crypto import salted_hmac


def client_ip(request):
    """Visitor address. X-Real-IP is trusted only when Nginx is configured to overwrite it."""
    if settings.BEHIND_PROXY and request.META.get("HTTP_X_REAL_IP"):
        return request.META["HTTP_X_REAL_IP"]
    return request.META.get("REMOTE_ADDR", "")


def _bucket(address):
    """One IPv6 home network has a whole /64, so count it as a single visitor."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return "unknown"
    if ip.version == 6:
        return str(ipaddress.ip_network((ip, 64), strict=False))
    return str(ip)


def is_rate_limited(request, scope):
    """Record one attempt and report whether this visitor has exceeded the limit.

    The address is stored only as a keyed hash and expires with the window.
    """
    limit, window = settings.FORM_RATE_LIMIT
    digest = salted_hmac("form-rate-limit", _bucket(client_ip(request))).hexdigest()
    key = f"form-limit:{scope}:{digest}"
    now = time.time()
    attempts = [stamp for stamp in cache.get(key, []) if stamp > now - window]
    if len(attempts) >= limit:
        return True
    cache.set(key, [*attempts, now], window)
    return False
