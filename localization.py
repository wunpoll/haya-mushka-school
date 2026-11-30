"""Render translated static HTML and locale-aware navigation."""
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TRANSLATIONS = json.loads((ROOT / 'translations.json').read_text())
LANGUAGES = {'ru': 'Русский', 'en': 'English', 'he': 'עברית'}
ORIGIN = 'https://beit-chaya-mushka-school.jurenites.chatgpt.site'


class Localize(HTMLParser):
    def __init__(self, language):
        super().__init__(convert_charrefs=True)
        self.language = language
        self.parts = []

    def translate(self, text):
        if self.language == 'ru' or not re.search('[А-Яа-яЁё]', text):
            return text
        key = ' '.join(text.split())
        if key not in TRANSLATIONS:
            raise ValueError('Missing translation: ' + key)
        leading = ' ' if text[:1].isspace() else ''
        trailing = ' ' if text[-1:].isspace() else ''
        return leading + TRANSLATIONS[key][self.language] + trailing

    def handle_starttag(self, tag, attrs):
        result = []
        values = dict(attrs)
        classes = set(values.get('class', '').split())
        for key, value in attrs:
            if value is not None:
                if key in {'alt', 'aria-label', 'placeholder'} or (tag == 'meta' and key == 'content'):
                    value = self.translate(value)
                if key == 'href':
                    if value == '/' or value.startswith('/#') or value.startswith('/donate/'):
                        value = '/' + self.language + value
                    value = value.replace('hanukkah-hilton-2026-evening.jurenites.chatgpt.site/ru/',
                                          'hanukkah-hilton-2026-evening.jurenites.chatgpt.site/' + self.language + '/')
                if tag == 'html' and key == 'lang':
                    value = self.language
            result.append((key, value))
        if tag == 'html':
            result.append(('dir', 'rtl' if self.language == 'he' else 'ltr'))
        numeric = {'money-amount', 'budget-amount', 'amount-value', 'video-duration', 'phone'}
        if 'dir' not in values and (numeric & classes or values.get('href', '').startswith(('tel:', 'mailto:'))):
            result.append(('dir', 'ltr'))
        self.parts.append('<' + tag + ''.join(' ' + key + ('' if value is None else '="' + escape(value, quote=True) + '"') for key, value in result) + '>')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.parts[-1] = self.parts[-1][:-1] + '/>'

    def handle_endtag(self, tag):
        self.parts.append('</' + tag + '>')

    def handle_data(self, data):
        self.parts.append(escape(self.translate(data), quote=False))

    def handle_decl(self, decl):
        self.parts.append('<!' + decl + '>')

    def handle_comment(self, data):
        self.parts.append('<!--' + data + '-->')


def localize(source, language, page):
    parser = Localize(language)
    parser.feed(source)
    parser.close()
    html = ''.join(parser.parts)
    suffix = 'donate/' if page == 'donate' else ''
    label = {'ru': 'Язык', 'en': 'Language', 'he': 'שפה'}[language]
    links = ''.join(
        f'<a href="/{code}/{suffix}" lang="{code}" hreflang="{code}" dir="ltr"'
        + (' aria-current="page"' if code == language else '') + f'>{name}</a>'
        for code, name in LANGUAGES.items()
    )
    dropdown = f'<div class="language-control"><details class="language"><summary aria-label="{label}">{language.upper()} <span class="chevron" aria-hidden="true"></span></summary><div class="language-menu">{links}</div></details></div>'
    html = html.replace('</header>', dropdown + '</header>', 1)
    canonical = ORIGIN + '/' + language + '/' + suffix
    metadata = f'<link rel="canonical" href="{canonical}"><meta property="og:url" content="{canonical}">'
    metadata += ''.join(f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}/{code}/{suffix}">' for code in LANGUAGES)
    metadata += f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}/ru/{suffix}">'
    # Social crawlers consume server-rendered metadata, without running JavaScript.
    html = re.sub(r'<meta\s+(?:property|name)="(?:og:|twitter:)[^"]+"[^>]*>', '', html)
    title = unescape(re.search(r'<title>(.*?)</title>', html, re.S).group(1))
    description = unescape(re.search(r'<meta name="description" content="([^"]*)"', html).group(1))
    image = ORIGIN + '/assets/school-share-' + language + '-v1.jpg'
    alt = {
        'ru': 'Бейт Хая Мушка. Школа для 150 девочек. Логотип школы.',
        'en': 'Beit Chaya Mushka. A school for 150 girls. School logo.',
        'he': 'בית חיה מושקא. בית ספר ל־150 תלמידות. סמל בית הספר.',
    }[language]
    locales = {'ru': 'ru_RU', 'en': 'en_US', 'he': 'he_IL'}
    properties = {
        'og:type': 'website', 'og:title': title, 'og:description': description,
        'og:image': image, 'og:image:secure_url': image, 'og:image:type': 'image/jpeg',
        'og:image:width': '1200', 'og:image:height': '630', 'og:image:alt': alt,
        'og:locale': locales[language],
    }
    metadata += ''.join('<meta property="' + name + '" content="' + escape(value, quote=True) + '">' for name, value in properties.items())
    metadata += ''.join('<meta property="og:locale:alternate" content="' + value + '">' for code, value in locales.items() if code != language)
    twitter = {'twitter:card': 'summary_large_image', 'twitter:title': title, 'twitter:description': description, 'twitter:image': image, 'twitter:image:alt': alt}
    metadata += ''.join('<meta name="' + name + '" content="' + escape(value, quote=True) + '">' for name, value in twitter.items())
    html = html.replace('</head>', metadata + '</head>', 1)
    return html
