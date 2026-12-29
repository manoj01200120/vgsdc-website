# Progress

Last updated: 29 December 2026. Status: complete and tested locally. Not deployed.

| Phase | Status | Notes |
| --- | --- | --- |
| 1. Architecture and plan | Done | Django 5.2 LTS, Wagtail 7.4 LTS, PostgreSQL |
| 2. Project setup | Done | Split settings, environment variables, Tailwind build |
| 3. Models and CMS | Done | Pages, snippets, settings, three roles, two-factor sign-in |
| 4. Design and wave background | Done | Full-screen WebGL waves on every page, controlled from the CMS. Scroll reveals, hover effects and page cross-fades |
| Image cropping | Done | Per image and place, with live preview. Optional homepage photograph |
| 5. Public pages | Done | All fourteen, plus detail pages |
| 6. Appointments and enquiries | Done | Validation, rate limits, staff screens, export |
| 7. Case library, testimonials, gallery | Done | Search, categories, consent checks |
| 8. English and Kannada | Done | Kannada needs review by a fluent speaker |
| 9. SEO, performance, security | Done | See ARCHITECTURE.md |
| 10. Sample content | Done | All labelled, removable with one command |
| 11. Tests | Done | See below |
| 12. Documentation | Done | |

## How it was tested

- Automated tests: `python manage.py test`, 104 tests passing. They cover every public page and internal link, both languages, forms, uploads, roles, two-factor sign-in, lockout, CMS create, edit, preview, publish, unpublish and delete, consent rules and production settings.
- Chromium: 25 pages at 390, 820 and 1440 pixels wide, with no console errors, sideways scrolling or broken images.
- Chromium, by script: sign-in with a second factor, all settings screens, editing and publishing a doctor, both forms, menus, gallery viewer, video and animation pause.
- Production settings behind Nginx with HTTPS, using a temporary certificate.
- Backup and restore into a second database, comparing row and file counts.

Not tested: a real server, real email delivery, Safari, Firefox and physical phones. The Google map and
YouTube or Vimeo players could not be loaded, because the build environment blocks those sites.

## Waiting for the client

- Hospital details, logo, colours, photographs and final theme
- Doctor names, qualifications, timings and photographs
- Approved services, procedures and equipment
- Consented testimonials, videos and cases
- Privacy policy review and a decision on how long to keep requests
- Domain name, server and email account

## Ideas for later (not in the brief)

- SMS or WhatsApp confirmations for appointments
- A separate moderation step for Kannada text
