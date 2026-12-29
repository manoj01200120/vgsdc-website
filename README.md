# VGSDC hospital website

A bilingual (English and Kannada) website and content management system for a gynaecology and
women's healthcare hospital. Built with Django 5.2 LTS, Wagtail 7.4 LTS, PostgreSQL and Tailwind CSS.

**Everything marked "Sample content" is a placeholder.** Names, contact details, pictures, doctors,
testimonials and cases must be replaced by the hospital before launch.

| Read this | For |
| --- | --- |
| [docs/CMS_GUIDE.md](docs/CMS_GUIDE.md) | Hospital staff: how to edit the website |
| [REQUIREMENTS.md](REQUIREMENTS.md) | What was asked for and where it lives |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the code is organised |
| [PROGRESS.md](PROGRESS.md) | What is finished and what is still open |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Putting it on a server, backups and launch checks |
| [AGENTS.md](AGENTS.md) | Rules for AI coding agents and new developers |

## Run it on your computer

You need **Python 3.12 or 3.13**, **PostgreSQL 14 or newer** and Git. Node.js is only needed to change styles.

### 1. Install the packages

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Create the database

Open `psql` as the PostgreSQL administrator (`psql -U postgres`) and run, with your own password:

```sql
CREATE ROLE vgsdc LOGIN PASSWORD 'choose-a-password' CREATEDB;
CREATE DATABASE vgsdc OWNER vgsdc;
```

`CREATEDB` lets the automated tests create their temporary database. Leave it out on a live server.

### 3. Add your settings

Copy `.env.example` to `.env`. Set `DATABASE_URL` with the password you chose, and set `SECRET_KEY`
to the output of:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

`.env` is ignored by Git. Never commit it.

### 4. Create the tables, sample content and your admin account

```bash
python manage.py migrate
python manage.py createcachetable
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

- Website: <http://localhost:8000/>
- Kannada: <http://localhost:8000/kn/>
- CMS: <http://localhost:8000/admin/>

At the first CMS sign-in, scan the QR code with an authenticator app (Google Authenticator, Microsoft
Authenticator or similar). Later sign-ins ask for a six-digit code. For a throwaway local copy you can
set `ADMIN_2FA_REQUIRED=False` in `.env`. The live settings ignore that and always require a code.

To start without sample entries, run `setup_site` instead of `seed_demo`.

## Commands

| Command | What it does |
| --- | --- |
| `python manage.py setup_site` | Creates languages, staff roles, settings and main pages. Safe to repeat |
| `python manage.py seed_demo` | The same, plus labelled sample content. Never overwrites |
| `python manage.py remove_demo` | Lists sample entries. Add `--yes` to delete them |
| `python manage.py publish_scheduled` | Publishes content whose scheduled time has come |
| `python manage.py purge_requests --days 365` | Deletes finished requests older than a year |
| `python manage.py test` | Runs the automated tests. Add `--parallel` for speed |
| `scripts/backup.sh`, `scripts/restore.sh` | Back up and restore (Linux and macOS) |

## Change the design

Colours, fonts, logo and the homepage animation are changed in the CMS, without code.

For layout and styles, edit `templates/` and `assets/css/app.css`, then rebuild:

```bash
npm install
npm run build
```

The compiled files in `static/` are committed, so the website runs without Node.js.

To check every page in a real browser at phone, tablet and desktop widths:

```bash
npm install --no-save playwright && npx playwright install chromium
node scripts/browser_check.mjs http://localhost:8000
```

## Change Kannada interface text

Page content is translated in the CMS. Fixed labels, such as buttons, are in
`locale/kn/LC_MESSAGES/django.po`. After editing, run `python manage.py compilemessages -l kn`
(needs GNU gettext).

## Licences of bundled assets

Anek, Noto and Source Serif fonts: SIL Open Font License. Lucide icons: ISC. Cropper.js: MIT. Simple Icons: CC0;
the brand marks belong to their owners. Sample pictures, the sample video and the ring animation were
made for this project.
