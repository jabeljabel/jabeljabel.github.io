#!/usr/bin/env python3
"""Download one candidate image per news post: the page's own og:image/twitter:image,
or a book cover, or a PDF first page, or a screenshot of a live project.
Writes to news-images/ next to this script, plus manifest.json."""
import json, os, re, ssl, subprocess, urllib.request, urllib.parse, html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'news-images')
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'}
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

ITEMS = [
 (1, 'michigan-2015', 'page', 'https://events.umich.edu/event/24524'),
 (2, 'harvard-2016', 'page', 'https://programs.wcfia.harvard.edu/us-japan/calendar/past_events?month=2016-09&type=month&page=20'),
 (3, 'ajls-2016', 'pdf', 'https://journals.library.brandeis.edu/public/journals/5/AJLSNewsletters/AJLSnewsletter44.pdf'),
 (4, 'chicago-2016', 'page', 'https://ceas.uchicago.edu/digital-humanities-workshop'),
 (5, 'nation-aesthetics-2017', 'cover', '9780190622978'),
 (6, 'gisday-2019', 'page', 'https://sites.psu.edu/gisday/past-events/gis-day-2019/'),
 (7, 'information-keywords-2021', 'cover', '9780231198769'),
 (8, 'verge-digital-asias-2021', 'page', 'https://muse.jhu.edu/issue/45094'),
 (9, 'glis-spotlight-2021', 'pdf', 'https://glis.la.psu.edu/wp-content/uploads/sites/20/2021/11/November-Newsletter.pdf'),
 (10, 'wilson-fellowship-2022', 'page', 'https://www.wilsoncenter.org/article/wilson-center-announces-2022-2023-fellowship-class'),
 (11, 'ajls-2022', 'pdf', 'https://journals.library.brandeis.edu/public/journals/5/AJLSNewsletters/AJLSnewsletter55.pdf'),
 (12, 'new-real-2023', 'page', 'https://www.upress.umn.edu/9781517913915/the-new-real/'),
 (13, 'vanderbilt-2023', 'page', 'https://as.vanderbilt.edu/asian-studies/events/'),
 (14, 'lippit-symposium-2023', 'page', 'https://events.la.psu.edu/event/new-book-symposium-jonathan-abel'),
 (15, 'nbn-2023', 'page', 'https://newbooksnetwork.com/the-new-real'),
 (16, 'hnet-review-2023', 'page', 'https://www.h-net.org/reviews/showrev.php?id=59325'),
 (17, 'terayama-2023', 'page', 'http://miryamsas.com/events/'),
 (18, 'unicode-2024', 'page', 'https://sites.google.com/view/japan-studies-at-pitt/Unicode-and-the-Humanities'),
 (19, 'ut-austin-2024', 'page', 'https://notevenpast.org/introducing-cinemap-visualizing-places-of-japanese-film-a-talk-by-jonathan-e-abel/'),
 (20, 'cinemap-symposium-2024', 'page', 'https://eastasia.wisc.edu/cinemap-japan-beta-a-symposium-location-location-location/'),
 (21, 'jjs-review-2024', 'page', 'https://muse.jhu.edu/pub/44/article/933808'),
 (22, 'dij-tokyo-2024', 'page', 'https://www.dijtokyo.org/event/imagined-futures-in-japan-and-beyond/'),
 (23, 'pitt-asia-now-2024', 'page', 'https://www.ucis.pitt.edu/events/uciscalendar/day/2024'),
 (24, 'jas-review-2025', 'page', 'https://read.dukeupress.edu/journal-of-asian-studies/article-abstract/84/1/283/394605/The-New-Real-Media-and-Mimesis-in-Japan-from'),
 (25, 'usc-2025', 'page', 'https://calendar.usc.edu/event/jonathan-e-abel-ai-and-the-new-real'),
 (26, 'kentucky-2025', 'page', 'https://globalasias.as.uky.edu/event-type/lecture'),
 (27, 'routledge-handbook-2025', 'page', 'https://doi.org/10.4324/9781003508229-33'),
 (28, 'cinemap-viz-2026', 'shot', 'https://jabeljabel.github.io/cinemapjbeta/'),
 (29, 'pitt-launch-2026', 'page', 'https://www.pennsylvasia.com/2026/01/the-crisis-of-humanities-and-future-of.html'),
 (30, 'mjls-2026', 'page', 'https://www.jstor.org/content/oa_book_edited/10.3998/mpub.12899731'),
 (31, 'state-of-field-2026', 'shot', 'https://jabeljabel.github.io/japanese-lit-studies/'),
 (32, 'complit-history-2026', 'shot', 'https://jabeljabel.github.io/comparative-lit-computational-history/'),
 (33, 'verso-karatani-2026', 'page', 'https://www.versobooks.com/products/3476-the-end-of-modern-literature'),
 (34, 'ancillary-review-2026', 'page', 'https://ancillaryreviewofbooks.org/2026/09/24/throwing-in-the-textual-towel/'),
]

ctx = ssl.create_default_context()

def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return r.read(), r.geturl(), r.headers.get('Content-Type', '')

def ext_for(ct, url):
    ct = (ct or '').lower()
    for k, e in (('png', '.png'), ('jpeg', '.jpg'), ('jpg', '.jpg'), ('webp', '.webp'), ('gif', '.gif'), ('svg', '.svg')):
        if k in ct: return e
    m = re.search(r'\.(png|jpe?g|webp|gif|svg)(\?|$)', url, re.I)
    return '.' + m.group(1).lower().replace('jpeg', 'jpg') if m else '.img'

def page_images(doc, base):
    s = doc.decode('utf-8', 'ignore')
    cands = []
    for prop in ('og:image', 'og:image:url', 'twitter:image', 'twitter:image:src'):
        for m in re.finditer(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*>' % re.escape(prop), s, re.I):
            c = re.search(r'content=["\']([^"\']+)', m.group(0))
            if c: cands.append(c.group(1))
    m = re.search(r'<link[^>]+rel=["\']image_src["\'][^>]+href=["\']([^"\']+)', s, re.I)
    if m: cands.append(m.group(1))
    return [urllib.parse.urljoin(base, html.unescape(c)) for c in dict.fromkeys(cands)]

man = []
for n, slug, kind, src in ITEMS:
    rec = {'n': n, 'slug': slug, 'kind': kind, 'source': src}
    stem = os.path.join(OUT, f'{n:02d}-{slug}')
    try:
        if kind == 'cover':
            data, u, ct = get(f'https://covers.openlibrary.org/b/isbn/{src}-L.jpg?default=false')
            open(stem + '.jpg', 'wb').write(data); rec.update(file=stem + '.jpg', image_url=u)
        elif kind == 'pdf':
            data, u, ct = get(src, 60)
            open(stem + '.pdf', 'wb').write(data); rec.update(file=stem + '.pdf', note='PDF saved; first page to be rendered')
        elif kind == 'shot':
            subprocess.run([CHROME, '--headless=new', '--hide-scrollbars', '--window-size=1400,900',
                            '--virtual-time-budget=8000', f'--screenshot={stem}.png', src],
                           capture_output=True, timeout=90)
            rec.update(file=stem + '.png' if os.path.exists(stem + '.png') else None)
        else:
            doc, final, ct = get(src)
            imgs = page_images(doc, final)
            rec['candidates'] = imgs
            for iu in imgs:
                try:
                    data, u, ict = get(iu)
                    if len(data) < 2000: continue
                    f = stem + ext_for(ict, u)
                    open(f, 'wb').write(data); rec.update(file=f, image_url=u); break
                except Exception as e:
                    rec.setdefault('errors', []).append(f'{iu}: {e}')
            if not rec.get('file'):
                rec['note'] = 'no preview image on page'
    except Exception as e:
        rec['error'] = str(e)
    man.append(rec)
    print(n, slug, '->', os.path.basename(rec.get('file') or '') or rec.get('error') or rec.get('note'))
json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
