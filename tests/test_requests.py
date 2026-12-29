import datetime
from io import StringIO

from django.core import mail
from django.core.management import call_command
from django.test import Client, override_settings
from django.utils import timezone

from apps.accounts.roles import ADMINISTRATORS, EDITORS, FRONT_DESK
from apps.care.models import DoctorPage, SpecialityPage
from apps.core.models import HospitalSettings
from apps.engagement.models import AppointmentRequest, ContactEnquiry

from .base import SiteTestCase, in_days

URL = "/book-appointment/"


def booking(**changes):
    return {
        "patient_name": "Asha R.",
        "phone": "+91 98765 43210",
        "email": "",
        "speciality": "obstetrics",
        "doctor": "",
        "preferred_date": in_days(3),
        "privacy": "on",
        "website": "",
    } | changes


def enquiry(**changes):
    return {
        "name": "Asha R.",
        "phone": "",
        "email": "asha@example.in",
        "topic": "general",
        "message": "What time do visiting hours start?",
        "privacy": "on",
        "website": "",
    } | changes


@override_settings(FORM_RATE_LIMIT=(100, 3600))
class AppointmentFormTests(SiteTestCase):
    def test_request_is_saved_and_acknowledged(self):
        response = self.client.post(URL, booking(doctor="sample-doctor-one"), follow=True)
        item = AppointmentRequest.objects.get()
        self.assertEqual(item.patient_name, "Asha R.")
        self.assertEqual(item.status, "new")
        self.assertEqual(item.doctor.slug, "sample-doctor-one")
        self.assertEqual(item.requested_with, "Sample Doctor One, Pregnancy and Childbirth")
        self.assertIsNotNone(item.privacy_accepted_at)
        self.assertContains(response, item.reference)

    def test_kannada_request(self):
        self.client.post("/kn" + URL, booking(patient_name="ಆಶಾ ರಾವ್"))
        item = AppointmentRequest.objects.get()
        self.assertEqual((item.language, item.patient_name), ("kn", "ಆಶಾ ರಾವ್"))

    def test_server_refuses_bad_input(self):
        cases = {
            "patient_name": ["", "=HYPERLINK(1)", "<script>", "x" * 101, "..."],
            "phone": ["", "12345", "phone", "+91 98765 43210 99999"],
            "email": ["nope", "=1+1@example.in"],
            "preferred_date": ["", in_days(-1), in_days(91), "tomorrow"],
            "speciality": ["not-a-speciality", ""],
            "doctor": ["not-a-doctor"],
            "privacy": [""],
        }
        for field, values in cases.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    response = self.client.post(URL, booking(**{field: value}))
                    self.assertEqual(response.status_code, 422)
                    self.assertContains(response, f'id="id_{field}_error"', status_code=422)
        self.assertFalse(AppointmentRequest.objects.exists())

    def test_input_is_escaped_when_shown_again(self):
        response = self.client.post(URL, booking(patient_name='"><script>alert(1)</script>'))
        self.assertNotContains(response, "<script>alert(1)", status_code=422)

    def test_link_from_doctor_and_homepage_fills_the_form(self):
        response = self.client.get(f"{URL}?doctor=sample-doctor-two&preferred_date={in_days(5)}")
        self.assertContains(response, '<option value="sample-doctor-two" selected>')
        self.assertContains(response, f'value="{in_days(5)}"')
        # Nonsense in the address must not break the page.
        self.assertEqual(self.client.get(f"{URL}?doctor=%00x&preferred_date=zz").status_code, 200)

    def test_doctor_closed_to_booking_is_not_offered(self):
        DoctorPage.objects.update(accepts_appointments=False)
        self.assertNotContains(self.client.get(URL), "Sample Doctor One")
        self.assertEqual(
            self.client.post(URL, booking(doctor="sample-doctor-one")).status_code, 422
        )

    def test_bots_are_ignored_quietly(self):
        self.assertEqual(self.client.post(URL, booking(website="http://spam")).status_code, 302)
        self.assertFalse(AppointmentRequest.objects.exists())

    def test_csrf_token_is_required(self):
        self.assertEqual(Client(enforce_csrf_checks=True).post(URL, booking()).status_code, 403)

    def test_form_asks_for_no_medical_information(self):
        form = self.client.get(URL).context["form"]
        self.assertEqual(
            set(form.fields),
            {"patient_name", "phone", "email", "speciality", "doctor", "preferred_date",
             "privacy", "website"},
        )  # fmt: skip

    def test_deleting_a_doctor_keeps_the_request(self):
        self.client.post(URL, booking(doctor="sample-doctor-one", speciality=""))
        DoctorPage.objects.get(slug="sample-doctor-one", locale__language_code="en").delete()
        item = AppointmentRequest.objects.get()
        self.assertIsNone(item.doctor)
        self.assertEqual(item.requested_with, "Sample Doctor One")

    def test_staff_alert_has_no_patient_details(self):
        HospitalSettings.objects.update(notification_email="desk@example.in")
        self.client.post(URL, booking())
        text = mail.outbox[0].subject + mail.outbox[0].body
        self.assertIn(AppointmentRequest.objects.get().reference, text)
        for private in ("Asha", "98765", "Pregnancy"):
            self.assertNotIn(private, text)

    def test_page_is_never_cached(self):
        self.assertEqual(self.client.get(URL)["Cache-Control"], "no-store")


class RateLimitTests(SiteTestCase):
    def test_sixth_request_is_refused(self):
        for _attempt in range(5):
            self.assertEqual(self.client.post(URL, booking()).status_code, 302)
        response = self.client.post(URL, booking())
        self.assertContains(response, "Too many requests", status_code=429)
        self.assertEqual(AppointmentRequest.objects.count(), 5)
        # Another visitor is not affected.
        self.assertEqual(
            self.client.post(URL, booking(), REMOTE_ADDR="203.0.113.9").status_code, 302
        )

    def test_forwarded_address_is_ignored_without_a_proxy(self):
        for number in range(6):
            response = self.client.post(URL, booking(), HTTP_X_REAL_IP=f"203.0.113.{number}")
        self.assertEqual(response.status_code, 429)


@override_settings(FORM_RATE_LIMIT=(100, 3600))
class EnquiryFormTests(SiteTestCase):
    def test_enquiry_is_saved(self):
        response = self.client.post("/contact/", enquiry(), follow=True)
        self.assertContains(response, ContactEnquiry.objects.get().reference)

    def test_bad_input(self):
        for changes in [
            {"email": "", "phone": ""}, {"message": "short"}, {"topic": "other"}, {"privacy": ""},
            {"message": "x" * 1501},
        ]:  # fmt: skip
            with self.subTest(changes):
                self.assertEqual(self.client.post("/contact/", enquiry(**changes)).status_code, 422)
        self.assertFalse(ContactEnquiry.objects.exists())


@override_settings(FORM_RATE_LIMIT=(100, 3600))
class StaffHandlingTests(SiteTestCase):
    def setUp(self):
        super().setUp()
        self.client.post(URL, booking())
        self.client.post("/contact/", enquiry())
        self.item = AppointmentRequest.objects.get()
        self.edit_url = f"/admin/appointments/edit/{self.item.pk}/"

    def test_front_desk_updates_status_but_not_patient_details(self):
        user = self.sign_in(FRONT_DESK)
        self.assertContains(self.client.get("/admin/appointments/"), "Asha R.")
        self.assertContains(self.client.get("/admin/"), "new appointment requests")
        self.assertContains(self.client.get(self.edit_url), "+91 98765 43210")
        self.client.post(
            self.edit_url,
            {"status": "confirmed", "staff_notes": "10 am", "patient_name": "Changed"},
        )
        self.item.refresh_from_db()
        self.assertEqual(self.item.status, "confirmed")
        self.assertEqual(self.item.handled_by, user)
        self.assertEqual(self.item.patient_name, "Asha R.")

    def test_front_desk_limits(self):
        self.sign_in(FRONT_DESK)
        self.client.post(f"/admin/appointments/delete/{self.item.pk}/")
        self.assertTrue(AppointmentRequest.objects.exists())
        for url in ("/admin/users/", "/admin/settings/core/brandingsettings/"):
            self.assertEqual(self.client.get(url).status_code, 302, url)

    def test_editors_cannot_see_requests(self):
        self.sign_in(EDITORS)
        for url in ("/admin/appointments/", self.edit_url, "/admin/enquiries/"):
            self.assertEqual(self.client.get(url).status_code, 302, url)
        self.assertNotContains(self.client.get("/admin/"), "new appointment requests")

    def test_nobody_can_add_a_request_by_hand(self):
        self.sign_in()
        self.assertEqual(self.client.get("/admin/appointments/new/").status_code, 302)
        self.assertNotContains(self.client.get("/admin/appointments/"), "/admin/appointments/new/")

    def test_filter_search_and_export(self):
        self.sign_in(ADMINISTRATORS)
        self.assertNotContains(self.client.get("/admin/appointments/?status=confirmed"), "Asha")
        self.assertContains(self.client.get("/admin/appointments/?q=Asha"), "Asha")
        export = self.client.get("/admin/appointments/?export=csv")
        self.assertIn("Asha R.", b"".join(export.streaming_content).decode())

    def test_administrator_can_delete(self):
        self.sign_in(ADMINISTRATORS)
        self.client.post(f"/admin/appointments/delete/{self.item.pk}/")
        self.assertFalse(AppointmentRequest.objects.exists())

    def test_retention_command(self):
        old = timezone.now() - datetime.timedelta(days=400)
        AppointmentRequest.objects.update(status="completed", updated_at=old)
        ContactEnquiry.objects.update(updated_at=old)  # Still new, so it must stay.
        call_command("purge_requests", days=365, stdout=StringIO())
        self.assertFalse(AppointmentRequest.objects.exists())
        self.assertTrue(ContactEnquiry.objects.exists())

    def test_speciality_is_linked(self):
        self.assertIsInstance(self.item.speciality, SpecialityPage)
