"""Gutenberg plain-text -> Scroll entries, with [Footnote n: ...] blocks turned into tap notes."""
import re, json

SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')


def gut_body(path):
    s = open(path, encoding='utf-8-sig').read().replace('\r\n', '\n')
    i = s.find('*** START'); i = s.find('\n', i) + 1
    j = s.find('*** END')
    return s[i:j]


def cut(s, start, end=None, nth=0):
    ms = list(re.finditer(start, s, re.M))
    a = ms[nth].start()
    b = len(s)
    if end:
        m = re.compile(end, re.M).search(s, a + 1)
        if m: b = m.start()
    return s[a:b]


def blocks(s):
    return [b for b in re.split(r'\n\s*\n', s) if b.strip()]


class Notes:
    def __init__(self): self.notes = []; self.map = {}

    def harvest(self, s):
        """Pull [Footnote X: ...] blocks out of the text; remember them by label."""
        def grab(m):
            lab, body = m.group(1).strip(), re.sub(r'\s+', ' ', m.group(2)).strip()
            self.map.setdefault(lab, []).append(body)
            return ''
        return re.sub(r'\[Footnote\s+([^:\]]+):\s*(.*?)\]\s*(?=\n|$)', grab, s, flags=re.S)

    def mark(self, t):
        """Replace [X] markers that have a harvested note with superscript numbers."""
        def rep(m):
            lab = m.group(1)
            if lab in self.map and self.map[lab]:
                body = self.map[lab].pop(0)
                self.notes.append({'n': len(self.notes) + 1, 't': body})
                return str(len(self.notes)).translate(SUP)
            return m.group(0)
        return re.sub(r'\[(\d{1,3}|[A-Za-z]{1,2})\]', rep, t)


def unwrap(b, verse=False):
    lines = [l.rstrip() for l in b.split('\n')]
    if verse:
        return '<br>'.join(l.strip() for l in lines if l.strip())
    t = ' '.join(l.strip() for l in lines if l.strip())
    return t


def tidy(t):
    t = re.sub(r'_([^_]+)_', r'<i>\1</i>', t)
    t = t.replace('--', '—')
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def curly(t):
    t = re.sub(r'(^|[\s(\[—])"', r'\1“', t); t = t.replace('"', '”')
    t = re.sub(r"(^|[\s(\[—“])'", r'\1‘', t); t = t.replace("'", '’')
    return t


def write(path, key, entries, notes):
    js = ('(function(){if(!window.__hermes_register_book)return;window.__hermes_register_book('
          + json.dumps(key) + ',' + json.dumps(entries, ensure_ascii=False) + ',' + json.dumps(notes, ensure_ascii=False) + ');})();')
    open(path, 'w', encoding='utf-8').write(js)
    return len(entries), len(notes)
