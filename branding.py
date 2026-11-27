"""Give the school's name a consistent typeface without changing its text."""
from html import escape
from html.parser import HTMLParser
import re


class SchoolNameBranding(HTMLParser):
    pattern = re.compile(r'«?Бейт[\s\u00a0]+Хая[\s\u00a0]+Мушк[аa]»?')
    void = {'meta', 'link', 'img', 'br', 'hr', 'input', 'source', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())
        if tag not in self.void:
            classes = set(dict(attrs).get('class', '').split())
            skip = tag in {'head', 'script', 'style', 'svg', 'textarea'} or bool(classes & {'brand', 'school-name'})
            self.stack.append((tag, skip or any(item[1] for item in self.stack)))

    def handle_startendtag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if any(item[0] == tag for item in self.stack):
            while self.stack:
                if self.stack.pop()[0] == tag:
                    break
        self.parts.append(f'</{tag}>')

    def handle_data(self, data):
        if any(tag in {'script', 'style'} for tag, skip in self.stack):
            self.parts.append(data)
            return
        text = escape(data, quote=False)
        if not any(skip for tag, skip in self.stack):
            text = self.pattern.sub(lambda match: f'<span class="school-name">{match[0]}</span>', text)
        self.parts.append(text)

    def handle_decl(self, decl):
        self.parts.append(f'<!{decl}>')

    def handle_comment(self, data):
        self.parts.append(f'<!--{data}-->')


def brand_school_names(document):
    parser = SchoolNameBranding()
    parser.feed(document)
    parser.close()
    return ''.join(parser.parts)
