from django.core.management.base import BaseCommand
from django.db import transaction
from wagtail.images import get_image_model

from apps.care.models import DoctorPage, EquipmentPage, ProcedurePage, ServicePage, SpecialityPage
from apps.cases.models import ClinicalCasePage
from apps.core.demo.images import PREFIX
from apps.media_library.models import GalleryItem, Testimonial, Video

PAGES = [DoctorPage, ProcedurePage, ServicePage, SpecialityPage, EquipmentPage, ClinicalCasePage]


class Command(BaseCommand):
    help = (
        "Delete entries still marked as sample content (doctors, services, cases, media). "
        "Main pages, settings and anything with the sample box unticked are kept."
    )

    def add_arguments(self, parser):
        parser.add_argument("--yes", action="store_true", help="Delete. Without it, only list.")

    @transaction.atomic
    def handle(self, yes, **options):
        querysets = [model.objects.filter(is_sample=True) for model in PAGES]
        querysets += [Testimonial.objects.filter(is_sample=True)]
        querysets += [GalleryItem.objects.filter(is_sample=True)]
        for queryset in querysets:
            name = queryset.model._meta.verbose_name_plural
            self.stdout.write(f"{queryset.count():4} {name}")
            if yes:
                for item in queryset.order_by("pk"):
                    # A page may already be gone because deleting its original removed the alias.
                    if type(item).objects.filter(pk=item.pk).exists():
                        item.delete()
        if yes:
            video = Video.objects.filter(title="Sample video").first()
            if video and not video.gallery_items.exists() and not video.testimonials.exists():
                video.delete()
            unused = [
                image
                for image in get_image_model().objects.filter(title__startswith=PREFIX)
                if not image.get_usage().exists()
            ]
            for image in unused:
                image.delete()
            self.stdout.write(self.style.SUCCESS("Sample entries deleted."))
        else:
            self.stdout.write("Nothing deleted. Run again with --yes to delete these.")
