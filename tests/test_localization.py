from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1] / 'dist'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, text):
        self.text.append(text)


class LocalizationTests(unittest.TestCase):
    def test_languages_and_payment_contract(self):
        for language in ['ru', 'en', 'he']:
            for suffix in ['', 'donate/']:
                with self.subTest(language=language, page=suffix):
                    page = Page(ROOT / language / suffix / 'index.html')
                    html = next(attrs for tag, attrs in page.tags if tag == 'html')
                    self.assertEqual(html['lang'], language)
                    self.assertEqual(html['dir'], 'rtl' if language == 'he' else 'ltr')
                    menu = [attrs for tag, attrs in page.tags if tag == 'a' and 'hreflang' in attrs]
                    self.assertEqual([a['href'] for a in menu], [f'/{code}/{suffix}' for code in ['ru', 'en', 'he']])
                    self.assertEqual([a['hreflang'] for a in menu if 'aria-current' in a], [language])
                    forms = [a for tag, a in page.tags if tag == 'form']
                    self.assertEqual(len(forms), 1)
                    self.assertEqual(forms[0]['action'], 'https://yookassa.ru/integration/simplepay/payment')
                    self.assertEqual(forms[0]['method'], 'post')
                    fields = {a['name']: a for tag, a in page.tags if tag == 'input' and 'name' in a}
                    self.assertEqual(fields['shopId']['value'], '347774')
                    self.assertEqual(fields['customerNumber']['value'], 'Пожертвование')
                    self.assertEqual(fields['sum']['min'], '1')
                    self.assertTrue(any(tag == 'input' and a.get('type') == 'checkbox' and 'required' in a for tag, a in page.tags))
                    if language != 'ru':
                        remaining = [t for t in page.text if re.search('[А-Яа-яЁё]', t) and t.strip() != 'Русский']
                        self.assertEqual(remaining, [])

    def test_links_assets_ids_and_muted_media(self):
        for path in ROOT.rglob('*.html'):
            page = Page(path)
            ids = [a['id'] for _, a in page.tags if 'id' in a]
            self.assertEqual(len(ids), len(set(ids)), str(path))
            source = path.read_text()
            self.assertNotIn(chr(0x2014), source)
            self.assertNotIn(chr(0xb7), source)
            for tag, attrs in page.tags:
                if tag == 'video':
                    self.assertIn('muted', attrs)
                    self.assertNotIn('autoplay', attrs)
                for key in ['src', 'href', 'poster']:
                    if key not in attrs:
                        continue
                    url = urlsplit(attrs[key])
                    if url.scheme or url.netloc:
                        continue
                    target = ROOT / unquote(url.path.lstrip('/')) if url.path.startswith('/') else path.parent / unquote(url.path)
                    if not url.path:
                        target = path
                    if target.is_dir():
                        target /= 'index.html'
                    self.assertTrue(target.exists(), str(target))
                    if url.fragment and target.suffix == '.html':
                        target_ids = [a.get('id') for _, a in Page(target).tags]
                        self.assertIn(url.fragment, target_ids)


if __name__ == '__main__':
    unittest.main()
