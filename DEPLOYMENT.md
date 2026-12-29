# Deployment

Nothing has been deployed. These steps are for one Ubuntu server with Nginx and PostgreSQL. They use
`example.in`; replace it with the real domain everywhere.

## 1. Prepare the server

```bash
sudo apt install python3-venv postgresql nginx certbot git
sudo adduser --system --group --home /srv/vgsdc --shell /bin/bash vgsdc
sudo usermod -aG vgsdc www-data          # lets Nginx read uploads
sudo -u postgres createuser --pwprompt vgsdc
sudo -u postgres createdb --owner=vgsdc vgsdc
```

Put the code in `/srv/vgsdc/app`, then, as the `vgsdc` user in that folder:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env && chmod 600 .env
```

## 2. Fill in `.env`

```ini
SECRET_KEY=<64 random characters>
DATABASE_URL=postgres://vgsdc:<password>@localhost:5432/vgsdc
DJANGO_SETTINGS_MODULE=config.settings.production
ALLOWED_HOSTS=example.in
CSRF_TRUSTED_ORIGINS=https://example.in
WAGTAILADMIN_BASE_URL=https://example.in
ALLOW_INDEXING=False
BEHIND_PROXY=True
SECURE_HSTS_SECONDS=3600
MEDIA_ROOT=/srv/vgsdc/media
STATIC_ROOT=/srv/vgsdc/staticfiles
EMAIL_URL=smtp+tls://<user>:<password>@<host>:587
DEFAULT_FROM_EMAIL=website@example.in
```

Set `WAGTAILADMIN_BASE_URL` before `setup_site`: links in the sitemap and social previews use it.

## 3. Create the site

```bash
.venv/bin/python manage.py check --deploy
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createcachetable
.venv/bin/python manage.py setup_site        # or seed_demo for a demonstration
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py collectstatic --noinput
```

Sign in at once and set up the second factor. Until you do, someone with the password could enrol their
own phone.

## 4. Start the services

```bash
sudo cp deploy/vgsdc*.service deploy/vgsdc*.timer /etc/systemd/system/
sudo cp deploy/nginx.conf /etc/nginx/sites-available/vgsdc    # then edit the domain
sudo certbot certonly --webroot -w /var/www/html -d example.in -d www.example.in
sudo ln -s /etc/nginx/sites-available/vgsdc /etc/nginx/sites-enabled/
sudo systemctl daemon-reload
sudo systemctl enable --now vgsdc vgsdc-publish.timer vgsdc-maintenance.timer
sudo nginx -t && sudo systemctl reload nginx
```

Request the certificate before enabling the Nginx site, because its configuration refers to the
certificate files. Renewal is automatic; add `--deploy-hook "systemctl reload nginx"`.

- `vgsdc` runs the website.
- `vgsdc-publish.timer` publishes scheduled content every five minutes.
- `vgsdc-maintenance.timer` makes a backup and clears old sessions every night.

`https://example.in/healthz` answers `ok` when the app and database work. Use it for uptime monitoring.

## 5. Backups

`scripts/backup.sh /srv/vgsdc/backups` saves the database and uploads together, checks the dump, records
checksums and keeps the newest 14 (`KEEP=30` keeps more).

- **Copy backups to another place every day.** A copy on the same server does not survive losing that server.
- They contain patients' names and phone numbers. Encrypt the copies and limit who can read them.
- Practise a restore every three months:

```bash
sudo -u postgres createdb --owner=vgsdc vgsdc_restore
RESTORE_DATABASE_URL=postgres://vgsdc:<password>@localhost/vgsdc_restore \
  scripts/restore.sh /srv/vgsdc/backups/<date> /srv/vgsdc/media_restore
```

The script refuses a database or folder that already has content. To switch over, point `DATABASE_URL`
and `MEDIA_ROOT` at the restored copies and restart the service.

## 6. Updates

```bash
scripts/backup.sh /srv/vgsdc/backups
git pull
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py setup_site
.venv/bin/python manage.py collectstatic --noinput
sudo systemctl restart vgsdc
```

Install Django and Wagtail security releases promptly. Django 5.2 is supported until April 2028. Wagtail
7.4 LTS is supported until the next LTS release, so plan that upgrade about a year after May 2026.

## 7. Launch checklist

- [ ] Sample entries replaced, or removed with `remove_demo --yes`
- [ ] Sample text replaced on the homepage, About, and Vision and Mission pages
- [ ] Real address, phone numbers, hours, map and social links entered
- [ ] Logo, favicon and sharing image added
- [ ] Privacy policy reviewed by a lawyer, including retention and contact details
- [ ] Kannada text reviewed by a fluent speaker, and medical text by a clinician
- [ ] Written consent on file for every testimonial, photograph, video and case
- [ ] Staff accounts created with the right role, each with its own second factor
- [ ] A second superuser exists, in case one phone is lost
- [ ] Staff notification address set, and a test request received
- [ ] Backup copied elsewhere and one restore practised
- [ ] "Show the sample content notice" turned off
- [ ] `ALLOW_INDEXING=True`, then restart, so search engines can list the site
- [ ] After a week of stable HTTPS, `SECURE_HSTS_SECONDS=31536000`

## Recovery

- **Lost phone:** a superuser opens Settings > Users, chooses Manage 2FA beside the person and removes the device.
- **Only superuser locked out:** on the server run `manage.py shell` and delete that user's `TOTPDevice`.
- **Locked after wrong passwords:** wait 30 minutes, or run `manage.py axes_reset_username <name>`.
