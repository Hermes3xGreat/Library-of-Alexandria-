"""Eastern Scroll 2.0: all of Confucius's classics, several translations, and Mencius."""
import json, os, re, shutil, sys
sys.path.insert(0, '/home/claude/jptools')
from integrate import read_el, write_el, book

R = '/home/claude/library-of-alexandria-/scrolls/eastern'
O = '/home/claude/conf/out'

# key renames so file names match their switcher slots
REN = {'analects-f': 'analects-e', 'analects-d': 'analects-h', 'hsiao-king-c': 'hsiao-king', 'mencius-c': 'mencius'}
for a, b in REN.items():
    if os.path.exists(f'{O}/{a}.js'):
        s = open(f'{O}/{a}.js', encoding='utf-8').read().replace(f'__hermes_register_book("{a}"', f'__hermes_register_book("{b}"', 1)
        open(f'{O}/{b}.js', 'w', encoding='utf-8').write(s); os.remove(f'{O}/{a}.js')


def extra(main, slots, en, gr, author, color, kind, form, ref_label, placeholder):
    """Add English companion slots {letter: (key, translator, short)} to a main book list (from book())."""
    m = main[0]
    tp = dict(m['meta']['transPair'])
    for letter, (key, *_rest) in slots.items(): tp[letter] = key
    for b in main:
        b['meta']['transPair'] = tp; b['text']['transPair'] = tp
    out = list(main)
    for letter, (key, translator, short) in slots.items():
        meta = {'key': key, 'en': en, 'gr': gr, 'color': color, 'author': author, 'kind': kind, 'form': form,
                'hidden': True, 'transPair': tp, 'transSelf': letter}
        text = {'title': en, 'greek': gr, 'translator': translator, 'noSpeakerLabels': True,
                'reference': {'label': ref_label, 'abbr': '', 'placeholder': placeholder},
                'transPair': tp, 'transSelf': letter, 'lang': 'eng', 'short': short}
        out.append({'meta': meta, 'text': text})
    return out


ZH = ('Chinese', 'zh')
C = 'Confucius'
BOOKS = []
an = book('analects', 'The Analects', '論語', C, '#8a3b1e', 'prose', 'SCRIPTURE',
          'The sayings of Confucius and his disciples in twenty books: on learning, filial piety, ritual, the superior man and the art of government. '
          'James Legge’s translation from The Chinese Classics (1861), with the Chinese beside it, and four more English versions to switch between: '
          'William Jennings (1895), Ku Hung-ming (1898), Lionel Giles’s selection arranged by subject (1907) and Leonard Lyall (1909).',
          'James Legge (1861)', 'Legge', 'Book.chapter', 'e.g. 1.1', 'analects-b', ZH)
BOOKS += extra(an, {'c': ('analects-c', 'Leonard A. Lyall (1909)', 'Lyall'), 'g': ('analects-g', 'Ku Hung-ming (1898)', 'Ku'),
                    'e': ('analects-e', 'William Jennings (1895)', 'Jennings'), 'h': ('analects-h', 'Lionel Giles (1907), selections by subject', 'Giles')},
               'The Analects', '論語', C, '#8a3b1e', 'prose', 'SCRIPTURE', 'Book.chapter', 'e.g. 1.1')
BOOKS += book('great-learning', 'The Great Learning', '大學', C, '#9a5b23', 'prose', 'SCRIPTURE',
              'The short classic that opens the Four Books: from the investigation of things and sincere thought to the cultivated person, the ordered family, '
              'the governed state and a world at peace — the text of Confucius with the commentary of his disciple Zengzi. James Legge’s translation (1861), with the Chinese beside it.',
              'James Legge (1861)', 'Legge', 'Chapter', 'e.g. 1', 'great-learning-b', ZH)
mean = book('doctrine-of-the-mean', 'The Doctrine of the Mean', '中庸', C, '#6e4a23', 'prose', 'SCRIPTURE',
            'The teaching of Confucius on the mean, handed down by his grandson Zisi: the equilibrium of the heart, the sincerity that makes a person one with Heaven, '
            'and the way of the superior man. James Legge’s translation (1861), with the Chinese beside it, and Ku Hung-ming’s version, The Conduct of Life (1906).',
            'James Legge (1861)', 'Legge', 'Chapter', 'e.g. 1', 'doctrine-of-the-mean-b', ZH)
BOOKS += extra(mean, {'c': ('doctrine-of-the-mean-c', 'Ku Hung-ming (1906), The Conduct of Life', 'Ku')},
               'The Doctrine of the Mean', '中庸', C, '#6e4a23', 'prose', 'SCRIPTURE', 'Chapter', 'e.g. 1')
BOOKS += book('hsiao-king', 'The Classic of Filial Piety', '孝經', C, '#7d3530', 'prose', 'SCRIPTURE',
              'Confucius in conversation with his disciple Zengzi on filial piety as the root of all virtue, in eighteen short chapters, from the Son of Heaven down to the common people. '
              'Ivan Chên’s translation (1908), with the Chinese beside it.',
              'Ivan Chên (1908)', 'Chên', 'Chapter', 'e.g. 1', 'hsiao-king-b', ZH)
BOOKS += book('shi-king', 'The Book of Odes', '詩經', C, '#4f6b3a', 'verse', 'POETRY',
              'The Shi King, the oldest Chinese poetry: songs of love, war, labour and the ancestral sacrifices, three hundred and five in all, said to have been chosen by Confucius. '
              'A selection in James Legge’s metrical translation (1876), with the complete Chinese text beside it.',
              'James Legge (1876), selections', 'Legge', 'Book.ode', 'e.g. 1.1', 'shi-king-b', ZH)
BOOKS += book('yi-king', 'The Book of Changes', '易經', C, '#3a4a5e', 'prose', 'SCRIPTURE',
              'The I Ching: sixty-four hexagrams, each with the judgment of king Wan and the duke of Zhou’s reading of its six lines, the book of divination that Confucius '
              'is said to have studied until the leather thongs of his copy wore through three times. James Legge’s translation of the Text (1882), without his notes, with the Chinese beside it.',
              'James Legge (1882)', 'Legge', 'Hexagram.line', 'e.g. 1.1', 'yi-king-b', ZH)
BOOKS += book('mencius', 'The Sayings of Mencius', '孟子', 'Mencius', '#7a4b2a', 'prose', 'SCRIPTURE',
              'The second sage of Confucianism in debate with kings and rivals: human nature is good, the people matter most, and a ruler who loses them loses the mandate of Heaven. '
              'James Legge’s translation of the first part of Book I and of Book V (1861), with the complete Chinese text beside it.',
              'James Legge (1861), selections', 'Legge', 'Book.chapter', 'e.g. 1A.1', 'mencius-b', ZH)

if __name__ == '__main__':
    mp = f'{R}/slots/hermes-manifest.html'; h, man, t = read_el(mp)
    keys = [b['meta']['key'] for b in BOOKS]
    old = [b for b in man['books'] if b['meta']['key'] not in keys]
    i = next(k for k, b in enumerate(old) if b['meta']['author'] == 'Laozi')  # Confucius's works before Laozi's
    man['books'] = old[:i] + BOOKS + old[i:]
    write_el(mp, h, man, t)
    for k in keys:
        src = f'{O}/{k}.js'
        if os.path.exists(src): shutil.copy(src, f'{R}/books/')
        elif not os.path.exists(f'{R}/books/{k}.js'): print('MISSING book', k)
    ap = f'{R}/slots/hv-authors.html'; h, au, t = read_el(ap)
    china = next(s for s in au['sections'] if s['name'] == 'China')
    if 'Mencius' not in china['authors']: china['authors'].insert(china['authors'].index('Confucius') + 1, 'Mencius')
    write_el(ap, h, au, t)
    print('books', len(BOOKS), 'visible', sum(1 for b in BOOKS if not b['meta'].get('hidden')), 'china', china['authors'])
