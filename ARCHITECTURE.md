# Architecture

One Django project, rendered on the server, with a small amount of plain JavaScript. There is no
separate frontend application, API or background worker.

```
Visitor -> Nginx (HTTPS, static files, uploads) -> Gunicorn -> Django + Wagtail -> PostgreSQL
```

## Folders

| Path | Contents |
| --- | --- |
| `config/` | URLs and settings: `base` (shared), `dev`, `test`, `production` |
| `apps/accounts` | User model, the three staff roles, protection of superuser accounts |
| `apps/core` | Site settings, `BasePage`, menu, languages, theme stylesheet, QR codes, security headers, rate limiting, setup and sample-content commands |
| `apps/pages` | `HomePage`, `StandardPage` and their StreamField blocks |
| `apps/care` | Specialities, services, procedures, equipment and doctors |
| `apps/media_library` | Videos, gallery and testimonials |
| `apps/cases` | Clinical case library |
| `apps/engagement` | Appointment requests and contact enquiries |
| `templates/` | HTML, mirroring the apps. Shared parts are in `includes/` |
| `assets/css/` | Tailwind source. Compiled to `static/css/app.css` |
| `deploy/`, `scripts/` | Server configuration, backup, restore and asset building |
| `tests/` | Automated tests, grouped by public site, forms, CMS and security |

Apps may import from `core`. `pages`, `cases` and `engagement` may import from `care` and
`media_library`. `core` must not import the other apps, except in its management commands.

## Data model

| Model | Kind | Key relations and rules |
| --- | --- | --- |
| `HospitalSettings`, `WorkingHours` | Site setting | Name, contact, map, hours |
| `BrandingSettings`, `HeroAnimationSettings`, `SocialSettings` | Site setting | Colours are checked for readable contrast |
| `SpecialityPage` | Page | |
| `ServicePage`, `ProcedurePage` | Page | Belong to one speciality |
| `DoctorPage`, `ConsultationTiming` | Page | Many specialities and services; end time after start time |
| `EquipmentPage` | Page | |
| `Video` | Snippet | Exactly one source: link or uploaded file |
| `GalleryItem` | Snippet with drafts | Exactly one of image or video |
| `Testimonial` | Snippet with drafts | Text, video or both; optional procedure; language |
| `CaseCategory`, `ClinicalCasePage`, `CaseImage` | Snippet, page | Approval fields required before going live |
| `ImageCrop` | Plain model | One per image and placement. Ignored once the image file is replaced |
| `AppointmentRequest`, `ContactEnquiry` | Plain model | Never a page, never public. Survive deletion of the doctor page |

**Why pages?** Anything with its own address is a Wagtail page. That provides URLs, drafts, preview,
scheduling, SEO fields, history and translation without extra code. Items that only appear inside other
pages are snippets.

Constraints and indexes are declared in each model's `Meta`, so PostgreSQL enforces them too.

## Languages

- Pages: Wagtail translations. English is at `/`, Kannada at `/kn/`. An untranslated page is an *alias*
  that shows English text, sets its language correctly and points search engines to the original.
- Links between pages may point to either language. Always read them through `localized_live()` or
  compare `translation_key`, never the primary key.
- Settings and snippets: each text has a `_kn` column. Templates use `{{ object|tr:"field" }}`.
- Fixed labels: gettext in `locale/kn`. CMS screens stay in English.

## Theme and animation

`/theme.css` turns the CMS colours, fonts and animation values into CSS variables. Tailwind's theme in
`app.css` reads those variables, so utilities such as `bg-primary` follow the CMS. The link carries a
version from the settings' save time, so browsers cache it for a year and still update at once.

The wave background is on every public page. `templates/includes/waves.html` holds a fixed canvas and
passes the CMS values as `data-` attributes. `hero.js` paints it with one WebGL shader: rings are born in
the middle and travel outward while a swell raises and lowers them, and the loop closes after nine swells.
The script also handles pausing, reduced motion, hidden tabs, the pointer tilt and slow devices. It keeps
the wave position between pages. Without JavaScript or WebGL, `.waves` in `app.css` shows still rings.

Text sits on `.veil`, `.veil-tint` or `.veil-ink`, which let the waves show through. The shader lightens
dark CMS colours. Do not put muted or link-coloured text straight on the waves.

`motion.js` reveals content on scroll. Mark an element with `data-reveal` (or `="left"`, `"right"`,
`"image"`), or a list with `data-reveal-each`. Do not mark forms people are filling in or long articles.
Page cross-fades and hover effects are CSS only. All of it is off for people who prefer reduced motion.

## Image crops

`apps/core/placements.py` lists every place that shows an image, with its shape. Templates use
`{% placed_picture image "doctor" %}` or `{% placed_image %}`, never `{% image %}` for photographs.
A saved crop becomes the Wagtail filter `area-LEFT-TOP-WIDTH-HEIGHT-SIZE` (in 100,000ths, see
`image_crops.py`), so each crop has its own rendition and the upload is never changed. Without a crop,
Wagtail's automatic `fill` and focal point apply. The editor is `static/js/image-crop.js` with Cropper.js,
and it saves to `/admin/image-crops/<id>/`, which needs permission to change that image.

To add a place: add it to `placements.py`, use it in the template, and give the field
`CropImageChooser("name")`, or `CropImageBlock(placements=["name"])` in a StreamField.

## Security

| Concern | Measure |
| --- | --- |
| Sign-in | 12-character minimum, PBKDF2 hashing, mandatory TOTP second factor, lockout after 5 failures for 30 minutes (`django-axes`), Nginx limit on the login page |
| Permissions | Three roles in `apps/accounts/roles.py`. Only a superuser can create, edit or delete superusers |
| Forms | CSRF tokens, server-side validation, honeypot, 5 submissions per hour per form and address |
| Visitor addresses | Kept only as keyed hashes that expire, for rate limiting. `django-axes` stores the address of failed staff sign-ins |
| XSS | Template escaping, limited rich text, and a public Content Security Policy with no inline code |
| SQL injection | Django ORM only. No raw SQL built from input |
| Uploads | Allowed types, size limits and content checks. SVG refused. Nginx serves uploads as inert files |
| Secrets | Environment or `.env` only. Production refuses a weak key, wildcard hosts or a non-PostgreSQL database |
| Transport | HTTPS redirect, HSTS, secure `__Host-` cookies |
| Privacy | Staff alert emails contain only a reference number |

The CMS policy still allows inline scripts, because Wagtail's own screens need them.

Rate limits and the menu cache live in a PostgreSQL cache table, shared by all Gunicorn processes, so no
Redis is needed.

## Consent checks

Three layers protect patients: the editor form explains what is missing, the model's `save()` refuses to
go live (covering scheduled and bulk publishing), and public queries filter on the approval fields.
