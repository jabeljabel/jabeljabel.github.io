#!/usr/bin/env python3
"""Third pass: replace unusable images (bot-check pages, 403s, public-figure photo) with
covers / institutional images from alternate pages. Old files go to rejected/."""
import os, shutil, subprocess, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_news_images as F

REJ = os.path.join(F.OUT, 'rejected'); os.makedirs(REJ, exist_ok=True)
GB = 'https://books.google.com/books/content?vid=ISBN{}&printsec=frontcover&img=1&zoom=3'
FIX = {
 2: ('harvard-2016', ['og:https://rijs.fas.harvard.edu/', 'og:https://rijs.fas.harvard.edu/japan-forum']),
 5: ('nation-aesthetics-2017', ['img:' + GB.format('9780190622978'), 'og:https://www.kojinkaratani.com/en/bks/books.html']),
 8: ('verge-digital-asias-2021', ['og:https://sites.psu.edu/vergeglobalasias/2021/12/10/issue-7-2-digital-asias-fall-2021/', 'og:https://www.upress.umn.edu/journal/verge/']),
 14: ('lippit-symposium-2023', ['og:https://asian.la.psu.edu/events/new-book-symposium-for-jonathan-abel/']),
 16: ('hnet-review-2023', ['og:https://networks.h-net.org/group/reviews/20005419/manfredi-abel-new-real-media-and-mimesis-japan-stereographs-emoji', 'og:https://networks.h-net.org/']),
 17: ('terayama-2023', ['shot:http://miryamsas.com/events/']),
 21: ('jjs-review-2024', ['og:https://online.ucpress.edu/jjs', 'og:https://depts.washington.edu/sjjs/']),
 23: ('pitt-asia-now-2024', ['copy:18']),
 24: ('jas-review-2025', ['og:https://www.asianstudies.org/publications/jas/', 'og:https://read.dukeupress.edu/journal-of-asian-studies']),
 30: ('mjls-2026', ['img:' + GB.format('9780472057955'), 'img:https://covers.openlibrary.org/b/isbn/9780472057955-L.jpg?default=false', 'og:https://press.umich.edu/Series/M/Michigan-Monograph-Series-in-Japanese-Studies']),
}

def save(stem, data, u, ct):
    f = stem + F.ext_for(ct, u); open(f, 'wb').write(data); return f

for n, (slug, tries) in FIX.items():
    stem = os.path.join(F.OUT, f'{n:02d}-{slug}')
    for old in glob.glob(stem + '*'):
        if not old.endswith('.pdf'): shutil.move(old, os.path.join(REJ, os.path.basename(old)))
    got = None
    for t in tries:
        kind, url = t.split(':', 1)
        try:
            if kind == 'img':
                data, u, ct = F.get(url)
                if len(data) > 3000: got = save(stem, data, u, ct)
            elif kind == 'og':
                doc, final, ct = F.get(url)
                for iu in F.page_images(doc, final):
                    data, u, ict = F.get(iu)
                    if len(data) > 3000: got = save(stem, data, u, ict); break
            elif kind == 'shot':
                subprocess.run([F.CHROME, '--headless=new', '--hide-scrollbars', '--window-size=1400,900',
                                '--virtual-time-budget=8000', f'--screenshot={stem}-page.png', url],
                               capture_output=True, timeout=90)
                if os.path.exists(stem + '-page.png'): got = stem + '-page.png'
            elif kind == 'copy':
                src = sorted(glob.glob(os.path.join(F.OUT, f'{int(url):02d}-*')))[0]
                got = stem + os.path.splitext(src)[1]; shutil.copy(src, got)
        except Exception as e:
            print('  ', n, t[:60], e)
        if got: break
    print(n, slug, '->', os.path.basename(got) if got else 'NONE')
