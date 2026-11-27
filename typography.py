"""Keep final word pairs together without changing visible copy or inline links."""
from html.parser import HTMLParser
import html
import re

class KeepWordPairs(HTMLParser):
    blocks={'p','h1','h2','h3','h4','h5','h6','figcaption','summary','button','a','small','label','legend','blockquote','dt','dd','time','li','address'}
    void={'meta','link','img','br','hr','input','source','wbr'}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tokens=[]
        self.stack=[]
        self.preserve_spaces=set()
    def handle_starttag(self,tag,attrs):
        self.tokens.append(['markup',self.get_starttag_text()])
        if tag=='br':
            for frame in self.stack:
                if frame['scope']:frame['text'].append(None)
        if tag not in self.void:
            excluded=tag in {'head','script','style','svg'} or any(f['excluded'] for f in self.stack)
            attrs=dict(attrs)
            preserve=bool({'money-amount','budget-amount'} & set(attrs.get('class','').split())) or 'data-amount' in attrs or 'data-no-word-pairs' in attrs
            self.stack.append({'tag':tag,'excluded':excluded,'scope':tag in self.blocks and not excluded,'text':[],'preserve':preserve})
    def handle_startendtag(self,tag,attrs):
        self.tokens.append(['markup',self.get_starttag_text()])
    def handle_endtag(self,tag):
        if any(f['tag']==tag for f in self.stack):
            while self.stack:
                frame=self.stack.pop()
                if frame['scope']:self.bind_pairs(frame['text'])
                if frame['tag']==tag:break
        self.tokens.append(['markup','</'+tag+'>'])
    def handle_data(self,data):
        index=len(self.tokens)
        self.tokens.append(['text',data])
        if any(frame['preserve'] for frame in self.stack):self.preserve_spaces.add(index)
        for frame in self.stack:
            if frame['scope']:frame['text'].append(index)
    def handle_decl(self,decl):self.tokens.append(['markup','<!'+decl+'>'])
    def handle_comment(self,data):self.tokens.append(['markup','<!--'+data+'-->'])
    def bind_pairs(self,indices):
        text='';mapping=[]
        for index in indices:
            if index is None:text+='\n';mapping.append(None);continue
            value=self.tokens[index][1]
            text+=value;mapping.extend((index,j) for j in range(len(value)))
        for sentence in re.finditer(r'[^\n.!?…]+(?:[.!?…]+["\u201d\u00bb\u05f4]*)?',text):
            words=list(re.finditer(r'\S+',sentence[0]))
            if len(words)<2:continue
            start=sentence.start()+words[-2].end()
            end=sentence.start()+words[-1].start()
            for position in range(start,end):
                point=mapping[position]
                if point is not None and text[position].isspace() and text[position]!='\n':
                    index,offset=point
                    if index in self.preserve_spaces:continue
                    value=self.tokens[index][1]
                    self.tokens[index][1]=value[:offset]+'\u00a0'+value[offset+1:]
    def output(self):
        return ''.join(value if kind=='markup' else html.escape(value,quote=False).replace('\u00a0','&nbsp;') for kind,value in self.tokens)

def keep_word_pairs(document):
    parser=KeepWordPairs();parser.feed(document);parser.close();return parser.output()

if __name__ == '__main__':
    from pathlib import Path
    for page in (Path(__file__).resolve().parent / 'dist').rglob('*.html'):
        page.write_text(keep_word_pairs(page.read_text(encoding='utf-8')), encoding='utf-8')
