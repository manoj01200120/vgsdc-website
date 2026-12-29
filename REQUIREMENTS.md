# Requirements

A summary of the client brief, and where each part is implemented. For open items see
[PROGRESS.md](PROGRESS.md).

| # | Requirement | Where |
| --- | --- | --- |
| 1 | Django, Wagtail, PostgreSQL, Tailwind CSS, Gunicorn and Nginx | `requirements.txt`, `config/`, `deploy/` |
| 2 | Responsive blue and white design, easy to recolour | `assets/css/app.css`, CMS: Settings > Branding |
| 3 | Full-screen concentric 3D wave background on every page, with pause and reduced-motion support | `static/js/hero.js`, `templates/includes/waves.html`, `app.css`, CMS: Settings > Homepage animation |
| 4 | Fourteen public pages | `apps/pages`, `apps/care`, `apps/media_library`, `apps/cases`, `apps/engagement` |
| 5 | Full content management at `/admin/`, not linked from the website | Wagtail, `wagtail_hooks.py` in each app |
| 6 | Doctor profiles | `apps/care/models.py`: `DoctorPage`, `ConsultationTiming` |
| 7 | Appointment requests with staff status handling | `apps/engagement` |
| 8 | Searchable, categorised clinical case library | `apps/cases` |
| 9 | Text, video, procedure and local-language testimonials; gallery | `apps/media_library` |
| 10 | Social links, call and WhatsApp buttons, enquiry form, map, QR codes | `apps/core`, `apps/engagement` |
| 11 | English and Kannada | Wagtail locales, `*_kn` fields, `locale/` |
| 12 | Structured database with constraints and indexes | `models.py` and `migrations/` in each app |
| 13 | Security | See "Security" in [ARCHITECTURE.md](ARCHITECTURE.md) |
| 14 | SEO and performance | `templates/includes/meta.html`, `apps/core/sitemap.py`, `apps/core/views.py` |
| 15 | Tests | `tests/`, `scripts/browser_check.mjs` |
| 16 | Documentation | This folder |

## Rules that must always hold

- No invented patient testimonials, doctor credentials or medical claims. Placeholders are labelled.
- A clinical case cannot go live until it is marked anonymised, consented and approved by a named clinician.
- Testimonials, gallery items and videos are not shown without confirmed approval and consent.
- Public forms never ask for medical history or clinical records.
- This is not an electronic medical record system and must not become one without a new brief.

## Choices made where the brief was open

- An appointment request needs a doctor **or** a speciality. Dates run from today to 90 days ahead (`APPOINTMENT_MAX_DAYS_AHEAD`).
- Requests are not automatic bookings. Staff call to confirm.
- Editors write drafts and submit them; administrators publish.
- New pages also appear under `/kn/` in English, with a notice, until someone translates them.
- Google Maps, YouTube and Vimeo load only after a visitor chooses to open them.
