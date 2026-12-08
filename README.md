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

SQLite is used locally. Product images use local `media/` storage unless R2 is enabled with the four required settings below. Install `requirements-production.txt` in the environment where the app runs (it includes `django-storages` and its S3 client).

### Configure Cloudflare R2 for product images

1. In Cloudflare, create an R2 bucket and create an **S3 API token** with read/write access to that bucket. Use its **Access Key ID** and **Secret Access Key**; a general Cloudflare API token is not an S3 credential.
2. Set these environment variables in `.env` for local development, or in your hosting provider's environment settings:

   ```dotenv
   R2_BUCKET_NAME=your-bucket-name
   R2_ACCESS_KEY_ID=your-access-key-id
   R2_SECRET_ACCESS_KEY=your-secret-access-key
   R2_ENDPOINT_URL=https://your-account-id.r2.cloudflarestorage.com
   ```

   Find the account ID in the R2 dashboard. The endpoint must be the account-level S3 endpoint, not the bucket's public URL. Keep the secret key out of source control.
3. For public product images, enable public access for the bucket or connect a custom domain to it, then set `R2_PUBLIC_DOMAIN` to the hostname only (for example `images.example.com`, with no `https://`). If left blank, the app uses signed URLs for a private bucket.
4. Restart the app and upload a product image in the Django admin. New image uploads will be stored in R2; existing files in `media/` are not moved automatically.

Leave all `R2_*` values blank to continue using local filesystem storage. In production, also follow the deployment steps below.

## Deployment notes

- Create the three shops and set each WhatsApp number to country code plus digits (e.g. `919876543210`).
- Create B2B accounts under Business customers and link each to a Django user.
- Stock is indicative. Enquiries do not reserve or deduct stock.
- Product pages include a simple room preview that repeats the product image on a sample wall or floor; it is illustrative, not a photographic room visualizer.
- Set a random `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, PostgreSQL, HTTPS, and off-server database backups.
- Run `python manage.py migrate`, `python manage.py collectstatic --noinput`, then serve with `gunicorn config.wsgi:application` behind an HTTPS reverse proxy.
- Do not use Django's development server in production.

The PWA manifest, icons, service worker, and offline page are included. The service worker caches the app shell and offline page; stock confirmation and enquiries need a network connection.
