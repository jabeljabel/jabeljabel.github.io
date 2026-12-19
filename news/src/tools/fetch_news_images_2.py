#!/usr/bin/env python3
"""Second pass: for posts still without an image, try alternate pages (publisher pages for covers),
then fall back to a headless-Chrome screenshot of the source page (top of page, 1400x900)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_news_images as F

ALT = {
 5: ['https://global.oup.com/academic/product/nation-and-aesthetics-9780190622978'],
 7: ['https://cup.columbia.edu/book/information/9780231198769'],
 2: ['https://web.archive.org/web/2016/https://programs.wcfia.harvard.edu/us-japan/calendar/past_events?month=2016-09&type=month&page=20'],
}
man = json.load(open(os.path.join(F.OUT, 'manifest.json')))
for rec in man:
    if rec.get('file'):
        continue
    n, slug = rec['n'], rec['slug']
    stem = os.path.join(F.OUT, f'{n:02d}-{slug}')
    pages = ALT.get(n, []) + ([rec['source']] if rec['kind'] == 'page' else [])
    for p in pages:
        try:
            doc, final, ct = F.get(p)
            for iu in F.page_images(doc, final):
                try:
                    data, u, ict = F.get(iu)
                    if len(data) < 2000: continue
                    f = stem + F.ext_for(ict, u); open(f, 'wb').write(data)
                    rec.update(file=f, image_url=u, via=p); break
                except Exception:
                    pass
        except Exception as e:
            rec.setdefault('errors2', []).append(f'{p}: {e}')
        if rec.get('file'): break
    if not rec.get('file'):
        target = pages[0] if pages else rec['source']
        subprocess.run([F.CHROME, '--headless=new', '--hide-scrollbars', '--window-size=1400,900',
                        '--virtual-time-budget=10000', f'--screenshot={stem}-page.png', target],
                       capture_output=True, timeout=120)
        if os.path.exists(stem + '-page.png'):
            rec.update(file=stem + '-page.png', via='screenshot of ' + target)
    print(n, slug, '->', os.path.basename(rec.get('file') or '') or 'NONE')
json.dump(man, open(os.path.join(F.OUT, 'manifest.json'), 'w'), indent=1)
