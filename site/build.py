"""Build a self-contained Pages tree from opt-in experiments."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def build(out):
    if out.exists() and any(out.iterdir()):
        raise ValueError('Choose an empty output directory')
    out.mkdir(parents=True, exist_ok=True)
    (out / '.nojekyll').touch()
    shutil.copytree(ROOT / 'site/static', out / 'assets')
    entries = []
    for file in sorted((ROOT / 'experiments').glob('*/web/page.json')):
        slug = file.parents[1].name
        if not re.fullmatch('[a-z0-9][a-z0-9-]*', slug) or slug == 'assets':
            raise ValueError(f'Invalid experiment slug: {slug}')
        meta = json.loads(file.read_text())
        entries.append((meta['number'], slug, meta['title']))
        target = out / slug
        shutil.copytree(file.parent / 'static', target)
        if (file.parent / 'export.py').exists():
            subprocess.run([sys.executable, str(file.parent / 'export.py'), str(target)], check=True)
    if not entries or len({n for n, _, _ in entries}) != len(entries):
        raise ValueError('Expected experiments with unique numbers')
    entries.sort(reverse=True)
    menu = ''.join(f'<a href="../{slug}/"><small>{n:02}</small>{escape(title)}</a>'
                   for n, slug, title in entries)
    template = (ROOT / 'site/layout.html').read_text()
    for number, slug, title in entries:
        page = out / slug / 'index.html'
        html = (template.replace('{{title}}', escape(title)).replace('{{menu}}', menu)
                .replace('{{number}}', f'{number:02}').replace('{{slug}}', slug)
                .replace('{{content}}', page.read_text()))
        page.write_text(html)
    # Land directly on the newest result. All older links stay stable.
    latest = entries[0][1]
    (out / 'index.html').write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Heuristic Learning</title><link rel="icon" href="assets/logo.svg">
<script>location.replace('./{latest}/' + location.search + location.hash)</script>
<a href="./{latest}/">Heuristic Learning · {latest}</a></html>""")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
