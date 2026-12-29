import re
from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _

validate_hex_colour = RegexValidator(
    r"^#[0-9a-fA-F]{6}\Z", _("Enter a colour as # followed by six characters, such as #1D5FBF.")
)


def validate_phone(value):
    """Accept Indian and international numbers written with spaces or hyphens."""
    if not re.fullmatch(r"\+?[0-9][0-9 \-]{6,18}", value):
        raise ValidationError(_("Enter a valid phone number, such as +91 98765 43210."))
    if not 8 <= len(re.sub(r"\D", "", value)) <= 15:
        raise ValidationError(_("Enter a phone number with 8 to 15 digits."))


@deconstructible
class HostValidator:
    """Allow https links to the named hosts (and their subdomains) only."""

    def __init__(self, *hosts, path_prefix="/"):
        self.hosts = hosts
        self.path_prefix = path_prefix

    def __call__(self, value):
        try:
            parts = urlsplit(value)
            host = parts.hostname or ""
        except ValueError:
            host, parts = "", None
        host_ok = any(host == h or host.endswith("." + h) for h in self.hosts)
        if not (parts and parts.scheme == "https" and host_ok) or not parts.path.startswith(
            self.path_prefix
        ):
            raise ValidationError(
                _("Enter an https:// link on %(hosts)s."), params={"hosts": ", ".join(self.hosts)}
            )

    def __eq__(self, other):
        return (
            isinstance(other, HostValidator)
            and self.hosts == other.hosts
            and self.path_prefix == other.path_prefix
        )


@deconstructible
class UploadValidator:
    """Check extension, size and the file's leading bytes, so a renamed file is refused."""

    SIGNATURES = {
        "mp4": lambda head: head[4:8] == b"ftyp",
        "webm": lambda head: head.startswith(b"\x1a\x45\xdf\xa3"),
        "vtt": lambda head: head.removeprefix(b"\xef\xbb\xbf").startswith(b"WEBVTT"),
        "pdf": lambda head: head.startswith(b"%PDF-"),
    }

    def __init__(self, extensions, max_bytes):
        self.extensions = list(extensions)
        self.max_bytes = max_bytes

    def __call__(self, upload):
        extension = Path(upload.name).suffix.lower().lstrip(".")
        if extension not in self.extensions:
            raise ValidationError(
                _("This file type is not allowed. Use: %(types)s."),
                params={"types": ", ".join(self.extensions)},
            )
        if upload.size > self.max_bytes:
            raise ValidationError(
                _("This file is too large. The limit is %(limit)s MB."),
                params={"limit": self.max_bytes // (1024 * 1024)},
            )
        upload.open()
        upload.seek(0)
        head = upload.read(64)
        upload.seek(0)
        if not self.SIGNATURES[extension](head):
            raise ValidationError(_("The contents of this file do not match its file type."))

    def __eq__(self, other):
        return (
            isinstance(other, UploadValidator)
            and self.extensions == other.extensions
            and self.max_bytes == other.max_bytes
        )


def contrast_ratio(first, second):
    """WCAG contrast ratio between two #RRGGBB colours."""

    def luminance(colour):
        channels = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)
