import datetime
import re
import unicodedata

from django import forms
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.care.models import DoctorPage, SpecialityPage
from apps.core.models import in_same_language
from apps.core.validators import validate_phone

from .models import AppointmentRequest, ContactEnquiry


def validate_person_name(value):
    """Letters in any script, plus the marks and punctuation names use.

    Blocking other characters also keeps spreadsheet formulas out of staff exports.
    """
    for char in value:
        if unicodedata.category(char)[0] not in "LM" and char not in " .'’-\u200c\u200d":
            raise forms.ValidationError(_("Use letters only, please."))
    if not any(unicodedata.category(char)[0] == "L" for char in value):
        raise forms.ValidationError(_("Enter a name."))


class SlugModelChoiceField(forms.ModelChoiceField):
    def __init__(self, **kwargs):
        super().__init__(None, to_field_name="slug", required=False, **kwargs)


class PublicForm(forms.Form):
    """Shared by both public forms: honeypot, privacy acknowledgement, accessible errors."""

    website = forms.CharField(required=False)  # Honeypot: hidden from people, tempting to bots.
    privacy = forms.BooleanField(
        error_messages={"required": _("Please confirm that you have read the privacy notice.")}
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ""
        self.prepare()
        # Reading self.errors validates the form, so this must come after prepare().
        for name, field in self.fields.items():
            field.widget.attrs["class"] = (
                "check" if isinstance(field.widget, forms.CheckboxInput) else "field"
            )
            if field.required:
                field.widget.attrs["aria-required"] = "true"
            if self.is_bound and name in self.errors:
                field.widget.attrs["aria-invalid"] = "true"
                field.widget.attrs["aria-describedby"] = f"id_{name}_error"

    def prepare(self):
        """Hook for choices and limits that validation depends on."""

    @property
    def is_spam(self):
        return bool(self.cleaned_data.get("website"))

    def clean_phone(self):
        return re.sub(r"\s+", " ", self.cleaned_data["phone"])

    def clean_email(self):
        email = self.cleaned_data["email"]
        if email and not email[0].isalnum():
            raise forms.ValidationError(_("Enter a valid email address."))
        return email


class AppointmentForm(PublicForm):
    patient_name = forms.CharField(
        label=_("Patient name"),
        max_length=100,
        validators=[validate_person_name],
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    phone = forms.CharField(
        label=_("Phone number"),
        max_length=20,
        validators=[validate_phone],
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel", "inputmode": "tel"}),
    )
    email = forms.EmailField(
        label=_("Email address (optional)"),
        required=False,
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    speciality = SlugModelChoiceField(
        label=_("Preferred speciality"), empty_label=_("No preference")
    )
    doctor = SlugModelChoiceField(label=_("Preferred doctor"), empty_label=_("No preference"))
    preferred_date = forms.DateField(
        label=_("Preferred date"),
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )

    def __init__(self, *args, page, **kwargs):
        self.page = page
        super().__init__(*args, **kwargs)

    def prepare(self):
        self.fields["speciality"].queryset = in_same_language(SpecialityPage.objects, self.page)
        self.fields["doctor"].queryset = in_same_language(DoctorPage.objects, self.page).filter(
            accepts_appointments=True
        )
        self.first_date = timezone.localdate()
        self.last_date = self.first_date + datetime.timedelta(
            days=settings.APPOINTMENT_MAX_DAYS_AHEAD
        )
        self.fields["preferred_date"].widget.attrs.update(
            min=self.first_date.isoformat(), max=self.last_date.isoformat()
        )

    def clean_preferred_date(self):
        date = self.cleaned_data["preferred_date"]
        if date < self.first_date:
            raise forms.ValidationError(_("Choose today or a later date."))
        if date > self.last_date:
            raise forms.ValidationError(
                _("Choose a date within the next %(days)s days."),
                params={"days": settings.APPOINTMENT_MAX_DAYS_AHEAD},
            )
        return date

    def clean(self):
        cleaned = super().clean()
        if not self.errors.get("doctor") and not self.errors.get("speciality"):
            if not cleaned.get("doctor") and not cleaned.get("speciality"):
                self.add_error("speciality", _("Choose a speciality or a doctor."))
        return cleaned

    def save(self, language):
        data = self.cleaned_data
        chosen = [item.title for item in (data["doctor"], data["speciality"]) if item]
        return AppointmentRequest.objects.create(
            patient_name=data["patient_name"],
            phone=data["phone"],
            email=data["email"],
            doctor=data["doctor"],
            speciality=data["speciality"],
            requested_with=", ".join(chosen)[:300],
            preferred_date=data["preferred_date"],
            language=language,
            privacy_accepted_at=timezone.now(),
        )


class EnquiryForm(PublicForm):
    name = forms.CharField(
        label=_("Your name"),
        max_length=100,
        validators=[validate_person_name],
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    phone = forms.CharField(
        label=_("Phone number"),
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel", "inputmode": "tel"}),
        validators=[validate_phone],
    )
    email = forms.EmailField(
        label=_("Email address"),
        required=False,
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    topic = forms.ChoiceField(label=_("Topic"), choices=ContactEnquiry.Topic.choices)
    message = forms.CharField(
        label=_("Message"), max_length=1500, min_length=10, widget=forms.Textarea(attrs={"rows": 5})
    )

    def clean(self):
        cleaned = super().clean()
        if not self.errors.get("phone") and not self.errors.get("email"):
            if not cleaned.get("phone") and not cleaned.get("email"):
                self.add_error("phone", _("Enter a phone number or an email address."))
        return cleaned

    def save(self, language):
        fields = ("name", "phone", "email", "topic", "message")
        return ContactEnquiry.objects.create(
            **{field: self.cleaned_data[field] for field in fields},
            language=language,
            privacy_accepted_at=timezone.now(),
        )
