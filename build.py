"""Synchronize the shared donation form and protect final word pairs."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from typography import keep_word_pairs
from branding import brand_school_names
from localization import localize, LANGUAGES, ORIGIN

ROOT = Path(__file__).resolve().parent


def video_card(item, hero=False):
    classes = 'video-card hero-video' if hero else 'video-card'
    slug = escape(item['slug'], quote=True)
    title = escape(item['title'])
    poster = escape(item.get('poster', item['slug'] + '.jpg'), quote=True)
    seconds = int(item['duration'])
    duration = f'{seconds // 60}:{seconds % 60:02}'
    return (
        f'<figure class="{classes}" data-video-card>'
        f'<div class="video-frame">'
        f'<video id="video-{slug}" muted controls playsinline preload="none" width="1280" height="720" '
        f'poster="/assets/videos/{poster}" aria-label="{title}">'
        f'<source src="/assets/videos/{slug}.mp4" type="video/mp4">'
        f'Ваш браузер не поддерживает видео. <a href="/assets/videos/{slug}.mp4">Открыть видео</a>'
        f'</video><button class="video-play" type="button" hidden aria-controls="video-{slug}" '
        f'aria-label="Смотреть видео: {title}"><span class="video-play-symbol" aria-hidden="true">'
        f'<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 4.5v15l12-7.5z"/></svg>'
        f'</span></button></div>'
        f'<figcaption><span class="video-title">{title}</span>'
        f'<span class="video-duration" aria-label="Длительность {seconds // 60} мин {seconds % 60} сек">{duration}</span></figcaption>'
        f'<p class="video-error" role="status" hidden>Не удалось запустить видео. '
        f'<a href="/assets/videos/{slug}.mp4">Открыть файл</a></p></figure>'
    )


def media_section():
    media = json.loads((ROOT / 'media.json').read_text())
    template = (ROOT / 'templates/school-media.html').read_text()
    cards = '\n'.join(video_card(item) for item in media if not item['featured'])
    template = template.replace('{{gallery_videos}}', cards)
    return '<!-- SCHOOL_MEDIA_START -->\n' + template.strip() + '\n<!-- SCHOOL_MEDIA_END -->'


def main():
    card = (ROOT / 'templates/donation-form.html').read_text().strip()
    block = '<!-- DONATION_FORM_START -->\n' + card + '\n<!-- DONATION_FORM_END -->'
    for page_name, template in [('home', 'page.html'), ('donate', 'donate-page.html')]:
        source = (ROOT / 'templates' / template).read_text()
        source, count = re.subn(
            r'<!-- DONATION_FORM_START -->.*?<!-- DONATION_FORM_END -->',
            lambda _: block, source, flags=re.S,
        )
        if count != 1:
            raise ValueError(f'Expected one donation form in {template}')
        if '<!-- HERO_VIDEO_START -->' in source:
            featured = [item for item in json.loads((ROOT / 'media.json').read_text()) if item['featured']]
            if len(featured) != 1:
                raise ValueError('Expected one main school video')
            source = re.sub(
                r'<!-- HERO_VIDEO_START -->.*?<!-- HERO_VIDEO_END -->',
                lambda _: '<!-- HERO_VIDEO_START -->' + video_card(featured[0], hero=True) + '<!-- HERO_VIDEO_END -->',
                source, flags=re.S,
            )
        if '<!-- SCHOOL_MEDIA_START -->' in source:
            source = re.sub(
                r'<!-- SCHOOL_MEDIA_START -->.*?<!-- SCHOOL_MEDIA_END -->',
                lambda _: media_section(), source, flags=re.S,
            )
        for name in ('style.css', 'app.js', 'favicon.svg', 'favicon.ico', 'apple-touch-icon.png'):
            version = sha256((ROOT / 'dist' / name).read_bytes()).hexdigest()[:12]
            source = re.sub(r'/' + re.escape(name) + r'(?:\?v=[^"\s]*)?', '/' + name + '?v=' + version, source)
        source = brand_school_names(source)
        for language in LANGUAGES:
            rendered = keep_word_pairs(localize(source, language, page_name))
            folder = ROOT / 'dist' / language
            if page_name == 'donate':
                folder /= 'donate'
            folder.mkdir(parents=True, exist_ok=True)
            (folder / 'index.html').write_text(rendered)
            if language == 'ru':
                alias = ROOT / 'dist' / ('donate/index.html' if page_name == 'donate' else 'index.html')
                alias.write_text(rendered)
    urls = [f'{ORIGIN}/{language}/{suffix}' for language in LANGUAGES for suffix in ['', 'donate/']]
    (ROOT / 'dist/sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{url}</loc></url>' for url in urls) + '</urlset>\n')
    (ROOT / 'dist/robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + ORIGIN + '/sitemap.xml\n')
    print('Built Russian, English and Hebrew home and donation pages, with Russian root aliases.')


if __name__ == '__main__':
    main()
