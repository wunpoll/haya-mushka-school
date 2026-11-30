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
