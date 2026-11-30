# Beit Chaya Mushka

Static school donation website, RU / EN / HE. Requires Python 3.

## Run locally

From this project folder:

```sh
python3 build.py
python3 -m http.server 8181 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8181/ru/. Stop with Ctrl+C.

## Edit

`templates/`: HTML and donation form. `translations.json`: translations.
`dist/style.css` and `dist/app.js`: styles and scripts.
`media.json` and `dist/assets/`: media. Rebuild after editing; do not edit generated HTML.

## Deploy

Set `ORIGIN` in `localization.py` and school URLs in template metadata to `https://donationchayamushka.ru`. Rebuild, then upload the contents of `dist/` to `www/donationchayamushka.ru/`.
Enable Let's Encrypt with automatic renewal and HTTPS redirect in the hosting panel.
Payment forms use a live external checkout; do not submit test payments.

## Original resources

`source-assets/`: original supplied media and documents, kept for reference. Not included in the `dist/` deployment.

## Production and staging hosting

The school uses separate public directories on the Congress REG.RU account:

| Environment | Public directory |
| --- | --- |
| Production | `/var/www/u3590863/data/www/donationchayamushka.ru` |
| Staging | `/var/www/u3590863/data/www/staging.donationchayamushka.ru` |

Staging URL: https://staging.donationchayamushka.ru/

Environment configuration files are stored outside the public directories, in
`/var/www/u3590863/data/config/haya-mushka-school/production.env` and
`/var/www/u3590863/data/config/haya-mushka-school/staging.env`, with owner-only permissions.
They describe the deployment environment, origin and document root. This static website
does not read `.env` files at runtime. Never upload environment files to `www`.

Only deploy `dist` assets into the selected environment. For staging, use its own
origin in canonical links, hreflang links and sitemap URLs, and keep the noindex
meta tag and `robots.txt` exclusion. Changes in staging do not update production.
Production was activated on 2026-11-30. Its root and www DNS records now point to
31.31.197.39, and its trusted HTTPS certificate has been verified. DNS caches may
temporarily retain the previous address. See `deployment/school-production-receipt.json`.
See `deployment/environments.json` for the exact paths.
