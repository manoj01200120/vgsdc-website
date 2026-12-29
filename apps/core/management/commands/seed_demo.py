import datetime
from pathlib import Path

from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from wagtail.models import Locale, Site

from apps.care import models as care
from apps.cases.models import CaseCategory, CaseIndexPage, ClinicalCasePage
from apps.core.demo import content, images
from apps.core.demo.builder import add_page
from apps.core.models import HospitalSettings, SocialSettings, WorkingHours
from apps.media_library.models import GalleryItem, Testimonial, Video
from apps.pages.models import HomePage, StandardPage


class Command(BaseCommand):
    help = "Fill the site with labelled sample content. Never overwrites existing content."

    @transaction.atomic
    def handle(self, **options):
        call_command("setup_site", stdout=self.stdout)
        self.home = HomePage.objects.get(locale__language_code="en", depth=2)
        self.add_settings()
        self.add_text_pages()
        self.add_directory()
        self.add_doctors()
        self.add_media()
        self.add_cases()
        self.add_home_sections()
        self.stdout.write(self.style.SUCCESS("Sample content is ready."))

    def index(self, model):
        return model.objects.get(locale=self.home.locale)

    def add_settings(self):
        site = Site.objects.get(is_default_site=True)
        hospital = HospitalSettings.for_site(site)
        if not hospital.phone:
            hospital.tagline = "Women's healthcare"
            hospital.tagline_kn = "ಮಹಿಳಾ ಆರೋಗ್ಯ ಸೇವೆ"
            hospital.footer_text = "Gynaecology, maternity and women's healthcare. Sample text."
            hospital.footer_text_kn = "ಸ್ತ್ರೀರೋಗ, ಹೆರಿಗೆ ಮತ್ತು ಮಹಿಳಾ ಆರೋಗ್ಯ ಸೇವೆ. ಮಾದರಿ ಪಠ್ಯ."
            hospital.phone = "+91 00000 00000"
            hospital.emergency_phone = "+91 00000 00001"
            hospital.email = "info@example.in"
            hospital.address = "Sample address, Sample Street\nKarnataka, India"
            hospital.address_kn = "ಮಾದರಿ ವಿಳಾಸ, ಮಾದರಿ ರಸ್ತೆ\nಕರ್ನಾಟಕ, ಭಾರತ"
            hospital.map_url = "https://www.google.com/maps/search/?api=1&query=Karnataka"
            hospital.map_embed_url = "https://www.google.com/maps?q=Karnataka&output=embed"
            hospital.hours_note = "Sample hours, to be confirmed by the hospital."
            hospital.hours_note_kn = "ಮಾದರಿ ಸಮಯ. ಆಸ್ಪತ್ರೆ ಖಚಿತಪಡಿಸಬೇಕಿದೆ."
            hospital.working_hours = [
                WorkingHours(
                    day=day,
                    opens=datetime.time(9),
                    closes=datetime.time(13) if day == 5 else datetime.time(18),
                )
                for day in range(6)
            ] + [WorkingHours(day=6)]
            hospital.save()
        social = SocialSettings.for_site(site)
        if not social.links:
            social.instagram = "https://www.instagram.com/"
            social.facebook = "https://www.facebook.com/"
            social.x = "https://x.com/"
            social.linkedin = "https://www.linkedin.com/"
            social.whatsapp_number = "+91 00000 00000"
            social.whatsapp_message = "Hello, I would like some information."
            social.whatsapp_message_kn = "ನಮಸ್ಕಾರ, ನನಗೆ ಸ್ವಲ್ಪ ಮಾಹಿತಿ ಬೇಕು."
            social.save()

    def add_text_pages(self):
        kannada = Locale.objects.get(language_code="kn")
        about = StandardPage.objects.get(slug="about", locale=self.home.locale)
        privacy = StandardPage.objects.get(slug="privacy-policy", locale=self.home.locale)
        for page, body in [
            (about, content.ABOUT_BODY["en"]),
            (about.get_translation(kannada), content.ABOUT_BODY["kn"]),
            (privacy, content.PRIVACY_BODY),
        ]:
            if not page.body:
                page.body = body
                page.is_sample = True
                page.save_revision().publish()
        title, intro, body = content.VISION["en"]
        title_kn, intro_kn, body_kn = content.VISION["kn"]
        add_page(
            about,
            StandardPage,
            "vision-and-mission",
            title,
            {"title": title_kn, "intro": intro_kn, "body": body_kn},
            intro=intro,
            body=body,
            menu_group="about",
            show_in_menus=True,
            is_sample=True,
        )

    def add_entry(self, parent, model, slug, text, position, **fields):
        title, summary, body, title_kn, summary_kn, body_kn = text
        translation = {"title": title_kn, "summary": summary_kn, "body": body_kn}
        translation |= fields.pop("translation", {})
        return add_page(
            parent,
            model,
            slug,
            title,
            translation,
            summary=summary,
            body=body,
            image=images.placeholder(
                title,
                position=(0.25 + 0.5 * (position % 2), 0.35 + 0.1 * (position % 3)),
                rings=5 + position % 4,
                tone=0.15 * (position % 4),
            ),
            is_sample=True,
            **fields,
        )

    def add_directory(self):
        self.specialities, self.services, self.procedures = {}, {}, {}
        parent = self.index(care.SpecialityIndexPage)
        for number, (slug, text) in enumerate(content.SPECIALITIES.items()):
            self.specialities[slug] = self.add_entry(
                parent, care.SpecialityPage, slug, text, number
            )
        parent = self.index(care.ServiceIndexPage)
        for number, (slug, (speciality, *text)) in enumerate(content.SERVICES.items()):
            self.services[slug] = self.add_entry(
                parent,
                care.ServicePage,
                slug,
                text,
                number,
                speciality=self.specialities[speciality],
                is_featured=True,
            )
        parent = self.index(care.ProcedureIndexPage)
        for number, (slug, (speciality, *text)) in enumerate(content.PROCEDURES.items()):
            self.procedures[slug] = self.add_entry(
                parent,
                care.ProcedurePage,
                slug,
                text,
                number,
                speciality=self.specialities[speciality],
                preparation=content.PREPARE[0],
                recovery=content.RECOVER[0],
                translation={"preparation": content.PREPARE[1], "recovery": content.RECOVER[1]},
            )
        parent = self.index(care.EquipmentIndexPage)
        for number, (slug, text) in enumerate(content.EQUIPMENT.items()):
            self.add_entry(parent, care.EquipmentPage, slug, text, number + 1)

    def add_doctors(self):
        parent = self.index(care.DoctorIndexPage)
        role, qualifications, biography = content.DOCTOR_TEXT["en"]
        role_kn, qualifications_kn, biography_kn = content.DOCTOR_TEXT["kn"]
        for number, (slug, name, name_kn, specialities, services) in enumerate(content.DOCTORS):
            add_page(
                parent,
                care.DoctorPage,
                slug,
                name,
                {
                    "title": name_kn,
                    "specialisation": role_kn,
                    "qualifications": qualifications_kn,
                    "biography": biography_kn,
                },
                image=images.portrait(f"{name} portrait", tone=number * 0.4),
                specialisation=role,
                qualifications=qualifications,
                biography=biography,
                is_featured=True,
                is_sample=True,
                specialities=[self.specialities[item] for item in specialities],
                services=[self.services[item] for item in services],
                children={
                    "timings": [
                        care.ConsultationTiming(
                            day=day, opens=datetime.time(10), closes=datetime.time(13)
                        )
                        for day in (number, number + 2, number + 3)
                    ]
                },
            )

    def add_media(self):
        self.video = Video.objects.filter(title="Sample video").first()
        if not self.video:
            path = Path(images.__file__).parent / "sample-video.webm"
            with path.open("rb") as source:
                self.video = Video.objects.create(
                    title="Sample video",
                    title_kn="ಮಾದರಿ ವೀಡಿಯೊ",
                    file=File(source, name="sample-video.webm"),
                    poster=images.placeholder("Video cover", tone=0.8),
                    consent_confirmed=True,
                )
        if not GalleryItem.objects.exists():
            for number, (title, title_kn, category) in enumerate(content.GALLERY):
                GalleryItem.objects.create(
                    title=title,
                    title_kn=title_kn,
                    category=category,
                    image=images.placeholder(title, position=(0.5, 0.5), tone=0.2 * number),
                    sort_order=number * 10,
                    consent_confirmed=True,
                    is_sample=True,
                )
            GalleryItem.objects.create(
                title="Sample educational video",
                title_kn="ಮಾದರಿ ಶೈಕ್ಷಣಿಕ ವೀಡಿಯೊ",
                category="education",
                video=self.video,
                sort_order=60,
                consent_confirmed=True,
                is_sample=True,
            )
        if not Testimonial.objects.exists():
            for number, (name, quote, language, english, procedure) in enumerate(
                content.TESTIMONIALS
            ):
                Testimonial.objects.create(
                    display_name=name,
                    quote=quote,
                    language=language,
                    translation=english,
                    procedure=self.procedures.get(procedure),
                    is_featured=True,
                    sort_order=number * 10,
                    consent_confirmed=True,
                    is_sample=True,
                )
            Testimonial.objects.create(
                display_name="Sample video testimonial",
                video=self.video,
                sort_order=90,
                consent_confirmed=True,
                is_sample=True,
            )

    def add_cases(self):
        parent = self.index(CaseIndexPage)
        if not parent.disclaimer:
            parent.disclaimer = (
                "Cases are published for education. "
                "They do not replace advice from your own doctor."
            )
            parent.save_revision().publish()
        categories = {
            slug: CaseCategory.objects.get_or_create(
                slug=slug, defaults={"name": name, "name_kn": name_kn}
            )[0]
            for slug, name, name_kn in content.CASE_CATEGORIES
        }
        for number, (slug, title, category, summary) in enumerate(content.CASES):
            add_page(
                parent,
                ClinicalCasePage,
                slug,
                title,
                category=categories[category],
                summary=summary,
                description=content.CASE_BODY,
                image=images.placeholder(title.removeprefix("Sample case: "), tone=number * 0.5),
                video=self.video if "video" in slug else None,
                is_anonymised=True,
                consent_confirmed=True,
                approved_by="Demonstration data (no patient)",
                is_sample=True,
            )

    def add_home_sections(self):
        about = StandardPage.objects.get(slug="about", locale=self.home.locale)
        booking = self.home.get_children().get(slug="book-appointment")
        kannada = Locale.objects.get(language_code="kn")
        for language, home in [("en", self.home), ("kn", self.home.get_translation(kannada))]:
            if home.sections:
                continue
            text = content.HOME_SECTIONS[language]
            offset = 2 if language == "kn" else 0

            def section(name, text=text, **extra):
                return name, {"heading": text[name][0], "intro": text[name][1], **extra}

            home.sections = [
                (
                    "welcome",
                    {
                        "heading": text["welcome"][0],
                        "text": text["welcome"][1],
                        "image": images.placeholder(
                            "Welcome", position=(0.5, 0.5), rings=8, centred=True
                        ),
                        "link_text": text["welcome"][2],
                        "link_page": about,
                    },
                ),
                section("specialities", limit=6),
                section("services", limit=6),
                section("doctors", limit=3),
                section(
                    "facilities",
                    items=[
                        {
                            "title": item[offset],
                            "text": item[offset + 1],
                            "image": images.placeholder(item[0]),
                        }
                        for item in content.FACILITIES
                    ],
                ),
                section("testimonials", limit=3),
                section("banner", button_text=text["banner"][2], button_page=booking),
                section("contact"),
            ]
            home.is_sample = True
            home.save_revision().publish()
