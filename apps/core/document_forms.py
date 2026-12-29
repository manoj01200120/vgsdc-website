from django.conf import settings
from wagtail.documents.forms import BaseDocumentForm

from .validators import UploadValidator


class SafeDocumentForm(BaseDocumentForm):
    """Documents must really be PDFs, not merely named .pdf."""

    def clean_file(self):
        upload = self.cleaned_data["file"]
        if "file" in self.changed_data:
            UploadValidator(["pdf"], settings.WAGTAILDOCS_MAX_UPLOAD_SIZE)(upload)
        return upload
