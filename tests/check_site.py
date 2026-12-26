"""Controlli sul sito generato. Uso, dalla root: python tests/check_site.py"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re, subprocess, sys, zipfile

ROOT = Path(__file__).resolve().parents[1]
GENERATED = [ROOT / 'index.html', ROOT / 'en/index.html', *sorted((ROOT / 'progetti').glob('*.html')), *sorted((ROOT / 'en/projects').glob('*.html'))]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.refs, self.h1, self.levels, self.text, self.meta = [], [], 0, [], '', {}
        self.source = path.read_text(encoding='utf-8')
        self.feed(self.source)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids += [a['id']] if 'id' in a else []
        self.refs += [a[k] for k in ('href', 'src') if k in a]
        if re.fullmatch('h[1-6]', tag):
            self.levels.append(int(tag[1]))
        if tag == 'img':
            assert a.get('alt'), 'Immagine senza testo alternativo'
        if tag == 'meta':
            self.meta[a.get('property') or a.get('name')] = a.get('content')

    def handle_data(self, data):
        self.text += data


before = {p: p.read_bytes() for p in GENERATED}
subprocess.run([sys.executable, str(ROOT / 'scripts/build_site.py')], check=True, stdout=subprocess.DEVNULL)
assert before == {p: p.read_bytes() for p in GENERATED}, 'Pagine non aggiornate: erano diverse dal generatore'
pages = {p: Page(p) for p in [*GENERATED, ROOT / 'document.html', ROOT / '404.html']}
for path, page in pages.items():
    assert len(page.ids) == len(set(page.ids)), f'Id duplicati: {path}'
    assert page.levels.count(1) == 1, f'Serve un solo h1: {path}'
    assert all(b - a <= 1 for a, b in zip(page.levels, page.levels[1:])), f'Livelli dei titoli saltati: {path}'
    assert '{' not in page.text or path.name == '404.html', f'Segnaposto rimasto: {path}'
    for ref in page.refs:
        url = urlsplit(ref)
        if url.scheme or ref.startswith('/'):
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        assert target.is_file(), f'File mancante in {path}: {ref}'
        if url.fragment:
            assert url.fragment in pages[target].ids, f'Ancora mancante in {path}: {ref}'
for path in GENERATED:
    meta = pages[path].meta
    assert 50 <= len(meta['description']) <= 170, f"Descrizione di {len(meta['description'])} caratteri: {path}"
    assert (ROOT / 'images' / meta['og:image'].rsplit('/', 1)[1]).is_file()
    assert pages[path].source.count('<script') == 1 and 'assets/js/menu.js"></script>' in pages[path].source and '<canvas' not in pages[path].source
assert len(GENERATED) == 16 and (ROOT / 'sitemap.xml').read_text(encoding='utf-8').count('<loc>') == 16

# Espressione regolare locale con i dati da non pubblicare: il file resta fuori da Git.
terms = ROOT / 'tests/termini-privati.txt'
private = re.compile(terms.read_text(encoding='utf-8').strip() if terms.is_file() else r'(?!)')
for path in ROOT.rglob('*'):
    if '.git' in path.parts or not path.is_file() or path == Path(__file__).resolve():
        continue
    if path.suffix in {'.html', '.md', '.json', '.py', '.sql', '.css', '.xml'}:
        assert not private.search(path.read_text(encoding='utf-8')), f'Dato personale: {path}'
    if path.suffix == '.xlsx':
        with zipfile.ZipFile(path) as z:
            assert not any(private.search(z.read(n).decode('utf-8', 'ignore')) for n in z.namelist()), f'Dato personale: {path}'
print('OK: 16 pagine, link, ancore, titoli, anteprime e dati personali')
