"""Shared clean-up for archive.org OCR text: paragraphs across page breaks, de-hyphenation, quotes."""
import re
from spellchecker import SpellChecker
SP = SpellChecker()


def known(w):
    w = w.lower()
    alts = {w, w.replace('our', 'or'), w.replace('llous', 'lous'), re.sub(r'is(e|ed|ing|ation)$', r'iz\1', w), w.replace('tre', 'ter')}
    return any(a in SP for a in alts)


def join(a, b):
    if a.endswith('-'):
        w1 = re.search(r'([A-Za-z]+)-$', a); w2 = re.match(r'([A-Za-z]+)', b)
        if w1 and w2 and known(w1.group(1) + w2.group(1)):
            return a[:-1] + b
        return a + b
    if a.endswith('¬'):
        return a[:-1] + b
    return a + ' ' + b


def paragraphs(lines, is_noise):
    """lines -> paragraphs; blank lines next to noise (page headers, numbers) are page breaks, not paragraph breaks."""
    out, buf, prev = [], '', None
    L = [re.sub(r'[ \t]+', ' ', l).strip() for l in lines]
    for i, x in enumerate(L):
        if not x:
            if prev != 'noise':
                nxt = next((y for y in L[i + 1:] if y), '')
                if nxt and not is_noise(nxt) and buf:
                    out.append(buf); buf = ''
                prev = 'blank'
            continue
        if is_noise(x):
            prev = 'noise'; continue
        buf = join(buf, x) if buf else x
        prev = 'text'
    if buf: out.append(buf)
    return out


def tidy(t):
    t = re.sub(r'\s+([;:,.!?])', r'\1', t)
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.replace(' —', '—').replace('— ', '—').replace('--', '—')
    return t


def curly(t):
    t = re.sub(r'(^|[\s(\[—])"\s*', r'\1“', t); t = re.sub(r'\s*"', '”', t)
    t = re.sub(r"(^|[\s(\[—“])'", r'\1‘', t); t = t.replace("'", '’')
    return t
