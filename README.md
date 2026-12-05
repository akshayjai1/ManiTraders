# Mani Tile & Trade Catalog

Django-first catalog and enquiry PWA for three shops. Phase 1 includes categories, products, shop-level stock, business customer accounts and share links, enquiry capture, WhatsApp follow-up, and an installable mobile web app. Billing and stock deductions are deferred to ERPNext integration in phase 2.

## Run locally (PowerShell)

Requires Python 3.12 or newer.

```powershell
cd inventory-catalog
python -m venv .venv
$venvPython = if (Test-Path .venv\Scripts\python.exe) { ".venv\Scripts\python.exe" } else { ".venv\bin\python.exe" }
& $venvPython -m pip install -r requirements.txt
Copy-Item .env.example .env
& $venvPython manage.py migrate
& $venvPython manage.py createsuperuser
& $venvPython manage.py runserver
```

Open `http://127.0.0.1:8000/`; staff manage shops, categories, products, inventory, and business customers at `/admin/`. Product images must be JPG, PNG, or WebP files.

SQLite is used locally. For deployment, install `requirements-production.txt`, set `DATABASE_URL` for PostgreSQL, and set `R2_*` values to use Cloudflare R2 for images; otherwise uploads go to `media/`. For public R2 images, configure an R2 public/custom domain and set `R2_PUBLIC_DOMAIN`; without a public domain, the app generates signed image URLs.

## Deployment notes

- Create the three shops and set each WhatsApp number to country code plus digits (e.g. `919876543210`).
- Create B2B accounts under Business customers and link each to a Django user.
- Stock is indicative. Enquiries do not reserve or deduct stock.
- Product pages include a simple room preview that repeats the product image on a sample wall or floor; it is illustrative, not a photographic room visualizer.
- Set a random `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, PostgreSQL, HTTPS, and off-server database backups.
- Run `python manage.py migrate`, `python manage.py collectstatic --noinput`, then serve with `gunicorn config.wsgi:application` behind an HTTPS reverse proxy.
- Do not use Django's development server in production.

The PWA manifest, icons, service worker, and offline page are included. The service worker caches the app shell and offline page; stock confirmation and enquiries need a network connection.
