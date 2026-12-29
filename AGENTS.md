# Guide for AI coding agents and new developers

Read [ARCHITECTURE.md](ARCHITECTURE.md) first, then [PROGRESS.md](PROGRESS.md) for open work. Setup steps
are in [README.md](README.md).

## Before you finish any change

```bash
python manage.py makemigrations --check --dry-run
python manage.py test --parallel        # or name one module: tests.test_requests
ruff check .                            # from requirements-dev.txt
npm run build                           # only if templates or styles changed; commit static/
```

Then update `PROGRESS.md`.

## Rules

1. **Never invent** doctors, credentials, patient quotes, statistics or medical claims. Label placeholders with `is_sample`.
2. **Do not weaken the consent checks** in `apps/cases` and `apps/media_library`, or add medical fields to public forms.
3. **Never commit** `.env`, passwords, database dumps, or anything from `media/`.
4. Do not add an admin link to the public website.
5. Do not deploy, buy services or send real messages without the owner's approval.
6. Do not build EMR features.
7. Editable text belongs in the CMS, not in templates. Fixed labels use `{% trans %}` and need a Kannada entry.
8. The public Content Security Policy forbids inline `<script>`, `<style>`, `style=""` and `onclick`. Put code in `static/js` and use classes.
9. Do not edit `static/css/app.css`, `assets/css/fonts.css` or `static/img/icons.svg` by hand. They are generated.
10. Do not edit migrations that have been released. Add a new one.

## Common tasks

- **New field on a page:** add it to the model and `content_panels`, make a migration, show it in the template, add a test.
- **New homepage section:** add a block in `apps/pages/blocks.py`, list it in `HomeSections`, and add a template in `templates/pages/blocks/`.
- **New directory type:** copy the `EquipmentIndexPage` and `EquipmentPage` pair in `apps/care/models.py`.
- **New setting or snippet:** also add it to `apps/accounts/roles.py`, then run `setup_site`.
- **New icon:** add it to `scripts/build_assets.mjs` and run `npm run build`.
- **New outside service in a frame:** extend `PUBLIC_POLICY` in `apps/core/middleware.py` and load it only on request.

## Traps

- A linked page may be in the other language. Use `localized_live()`.
- In `PublicForm`, set querysets in `prepare()`. Validation runs at the end of `__init__`.
- `manage.py test` always uses `config.settings.test` and creates its own database.
- Tailwind only sees class names written out in full, in `templates/`, `apps/` and `static/js/`.
