#!/usr/bin/env python3
"""Build news/index.html and the homepage "Latest news" section from news-posts.json.

Run from anywhere:  python3 news/src/build_news.py
Edit news/src/news-posts.json to add or change posts, then re-run.

Post fields: id, date (YYYY-MM-DD, sorts the page), when (shown), type, title, blurb (HTML),
img, alt, imgLink, links [[text, url], ...], optional logo (true = small logo thumb),
optional gallery [[img, alt, caption], ...], optional iweb (slug of a recovered 2008-2015 post).
img may be "img/<file>" (already in news/img, used as is), "images/<file>" (a source image in
news/src/images, resized into news/img) or "iweb:<path>" (from the recovered iWeb media folder).
"""
import json, os, re, shutil, html
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))          # repo root (news/src/../..)
OUT = os.path.join(ROOT, 'news')
IMG_OUT = os.path.join(OUT, 'img')
IWEB_MEDIA = os.path.join(ROOT, 'iweb-recovered', 'jonathan-e-abel', 'media')
IWEB_URL = '../iweb-recovered/jonathan-e-abel/'

TYPE_LABEL = {'Talk': 'Talks', 'Conference': 'Conferences', 'Publication': 'Publications',
              'Review': 'Reviews', 'Project': 'Projects', 'Event': 'Events',
              'Fellowship': 'Awards & fellowships', 'Award': 'Awards & fellowships', 'Media': 'Media'}
FILTERS = ['Talks', 'Conferences', 'Publications', 'Reviews', 'Projects', 'Events',
           'Awards & fellowships', 'Media']
TYPE_NAME = {'Fellowship': 'Fellowship', 'Award': 'Award'}


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def place_image(p):
    """Copy/resize the post image into news/img and return its relative path."""
    src = p.get('img') or ''
    if not src:
        return None
    if src.startswith('img/'):
        if not os.path.exists(os.path.join(OUT, src)):
            raise SystemExit('missing image: news/' + src)
        return src                                   # already placed in news/img
    if src.startswith('iweb:'):
        path = os.path.join(IWEB_MEDIA, src[5:])
    else:
        path = os.path.join(HERE, 'images', src.replace('news-images/', '').replace('images/', ''))
    ext = os.path.splitext(path)[1].lower()
    os.makedirs(IMG_OUT, exist_ok=True)
    if ext == '.svg':
        dest = p['id'] + '.svg'
        shutil.copyfile(path, os.path.join(IMG_OUT, dest))
        return 'img/' + dest
    from PIL import Image
    im = Image.open(path)
    has_alpha = im.mode in ('RGBA', 'LA', 'P')
    im.thumbnail((640, 640))
    if has_alpha:
        dest = p['id'] + '.png'
        im.convert('RGBA').save(os.path.join(IMG_OUT, dest), optimize=True)
    else:
        dest = p['id'] + '.jpg'
        im.convert('RGB').save(os.path.join(IMG_OUT, dest), quality=84, optimize=True, progressive=True)
    return 'img/' + dest


def analytics(index_html):
    head = re.search(r'(<!-- Analytics: Umami.*?gc\.zgo\.at/count\.js"></script>)', index_html, re.S)
    foot = re.search(r'(<!-- Default Statcounter code.*?</script>\s*)(?=</body>)', index_html, re.S)
    return (head.group(1) if head else ''), (foot.group(1) if foot else '')


CSS = r"""
:root{--color-bg:#ffffff;--color-text:#1a1a1a;--color-text-light:#4a4a4a;--color-accent:#2c5282;--color-accent-hover:#1a365d;--color-border:#e2e8f0;--color-hover:#f7fafc;--chip-border:#c3d0e3;--font-serif:Georgia,"Times New Roman",serif;--font-sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
@media (prefers-color-scheme:dark){:root{--color-bg:#0f1419;--color-text:#e8e8e8;--color-text-light:#a0a0a0;--color-accent:#60a5fa;--color-accent-hover:#93c5fd;--color-border:#2d3748;--color-hover:#1a202c;--chip-border:#2d4a6e}}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--font-sans);line-height:1.7;color:var(--color-text);background:var(--color-bg);font-size:16px}
/* SITE-NAV:START (same block on every top-level page) */
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
a,a:visited{color:var(--color-accent);text-decoration:none}
a{border-bottom:1px solid transparent;transition:color .2s,border-color .2s}
a:hover{color:var(--color-accent-hover);border-bottom-color:currentColor}
a:focus-visible{outline:2px solid var(--color-accent);outline-offset:2px}
nav{position:sticky;top:0;background-color:rgba(255,255,255,.95);border-bottom:1px solid var(--color-border);padding:1rem 0;z-index:100;backdrop-filter:blur(10px)}
@media (prefers-color-scheme:dark){nav{background-color:rgba(15,20,25,.95)}}
.nav-container{max-width:1100px;margin:0 auto;padding:0 2rem;display:flex;justify-content:space-between;align-items:center;gap:1.5rem}
.nav-brand,.nav-brand:visited{font-size:1.1rem;font-weight:600;color:var(--color-text);white-space:nowrap;border:0}
.nav-links{display:flex;gap:2rem;list-style:none;margin:0;padding:0;min-width:0}
.nav-links a,.nav-links a:visited{color:var(--color-text-light);font-size:.95rem;white-space:nowrap;border:0}
.nav-links a:hover,.nav-links a.active,.nav-links a[aria-current="page"]{color:var(--color-accent)}
.nav-links a[aria-current="page"]{font-weight:600}
@media (max-width:900px){nav{padding:.75rem 0}.nav-container{padding:0 1rem;gap:1rem}.nav-brand{font-size:1rem}
.nav-links{gap:1.25rem;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;padding:.25rem 1.5rem .25rem 0;-webkit-mask-image:linear-gradient(to right,#000 85%,transparent);mask-image:linear-gradient(to right,#000 85%,transparent)}
.nav-links::-webkit-scrollbar{display:none}}
/* SITE-NAV:END */
.container{max-width:1100px;margin:0 auto;padding:0 2rem}
@media (max-width:900px){.container{padding:0 1rem}}
header.page{padding:3.5rem 0 1.5rem;max-width:760px}
header.page h1{font-family:var(--font-serif);font-weight:400;font-size:2.5rem;margin-bottom:.4rem}
header.page p{color:var(--color-text-light);font-size:1.05rem}
.toolbar{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;padding:1rem 0;border-top:1px solid var(--color-border);border-bottom:1px solid var(--color-border);margin-bottom:.5rem}
.toolbar .label{font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:var(--color-text-light);margin-right:.4rem}
.chip{font:inherit;font-size:.875rem;min-height:44px;padding:0 .9rem;border-radius:999px;border:1px solid var(--color-border);background:var(--color-bg);color:var(--color-text);cursor:pointer}
.chip:hover{border-color:var(--color-accent)}
.chip[aria-pressed="true"]{background:var(--color-accent);border-color:var(--color-accent);color:#fff}
@media (prefers-color-scheme:dark){.chip[aria-pressed="true"]{color:#0f1419}}
.chip .n{opacity:.7;margin-left:.2rem}
.jump{flex:1 1 100%;font-size:.9rem;color:var(--color-text-light);padding-top:.25rem}
.jump a{margin:0 .15rem}
section.year{padding-top:2rem;scroll-margin-top:5rem}
section.year h2{font-family:var(--font-serif);font-weight:400;font-size:1.75rem;padding-bottom:.4rem;border-bottom:2px solid var(--color-text)}
article.post{display:flex;flex-wrap:wrap;gap:1.75rem;padding:1.75rem 0;border-bottom:1px solid var(--color-border);scroll-margin-top:5rem}
.thumb,.thumb:hover{flex:0 0 200px;height:150px;display:flex;align-items:center;justify-content:center;background:var(--color-hover);border:1px solid var(--color-border);border-radius:4px;overflow:hidden;text-decoration:none}
.thumb img{max-width:100%;max-height:100%;object-fit:contain;display:block}
.thumb.logo img{max-width:80%;max-height:70%}
.gallery{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;margin:.9rem 0;max-width:680px}
.gallery figure{margin:0}
.gallery img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;border:1px solid var(--color-border);border-radius:4px}
.gallery figcaption{font-size:.8rem;color:var(--color-text-muted,var(--color-text));opacity:.8;margin-top:.3rem;line-height:1.3}
@media (max-width:700px){.gallery{grid-template-columns:1fr}.post.has-gallery>.thumb{display:none}}
.thumb .tile{font-family:var(--font-serif);color:var(--color-text);text-align:center;padding:1rem;line-height:1.3;font-size:1.05rem}
.body{flex:999 1 420px;min-width:0}
.meta{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;font-size:.82rem;color:var(--color-text-light);margin-bottom:.35rem}
.tag{border:1px solid var(--chip-border);color:var(--color-accent);border-radius:999px;padding:0 .6rem;font-size:.75rem;letter-spacing:.02em}
.post h3{font-family:var(--font-serif);font-weight:400;font-size:1.4rem;line-height:1.3;margin-bottom:.5rem}
.post p{max-width:680px;margin-bottom:.6rem}
.links{list-style:none;font-size:.93rem;display:flex;flex-direction:column;gap:.15rem}

.empty{padding:2rem 0;color:var(--color-text-light)}
[hidden]{display:none!important}
footer{border-top:1px solid var(--color-border);margin-top:3rem;padding:2rem;text-align:center;color:var(--color-text-light);font-size:.9rem}
@media (max-width:600px){header.page h1{font-size:2rem}.thumb{flex-basis:100%;height:200px}}
"""

JS = r"""
(function(){
  var chips=[].slice.call(document.querySelectorAll('.chip'));
  var posts=[].slice.call(document.querySelectorAll('article.post'));
  var years=[].slice.call(document.querySelectorAll('section.year'));
  var empty=document.getElementById('empty');
  function apply(f){
    chips.forEach(function(c){c.setAttribute('aria-pressed',String(c.dataset.filter===f));});
    posts.forEach(function(p){p.hidden=!(f==='all'||p.dataset.cat===f);});
    var any=false;
    years.forEach(function(y){var vis=y.querySelectorAll('article.post:not([hidden])').length;y.hidden=!vis;any=any||vis>0;});
    empty.hidden=any;
    document.querySelectorAll('.jump a').forEach(function(a){var s=document.getElementById(a.getAttribute('href').slice(1));a.hidden=!s||s.hidden;});
  }
  chips.forEach(function(c){c.addEventListener('click',function(){apply(c.dataset.filter);
    try{history.replaceState(null,'',c.dataset.filter==='all'?location.pathname:'#'+c.dataset.filter);}catch(e){}});});
  var h=decodeURIComponent(location.hash.slice(1));
  if(chips.some(function(c){return c.dataset.filter===h;}))apply(h);
})();
"""


def esc_attr(s):
    return html.escape(html.unescape(re.sub('<[^>]+>', '', s)), quote=True)


def build():
    posts = json.load(open(os.path.join(HERE, 'news-posts.json'), encoding='utf-8'))
    posts.sort(key=lambda p: p['date'], reverse=True)
    index_html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    head_an, foot_an = analytics(index_html)

    counts = {}
    for p in posts:
        p['cat'] = TYPE_LABEL[p['type']]
        p['catslug'] = slugify(p['cat'])
        counts[p['cat']] = counts.get(p['cat'], 0) + 1
        p['src'] = place_image(p)
        if p.get('iweb'):
            arch = IWEB_URL + p['iweb'] + '.html'
            p.setdefault('imgLink', arch)
            p.setdefault('links', [])
            p['links'] = p['links'] + [['Read the original post (2008–2015 site archive)', arch]]

    chips = ['<button type="button" class="chip" data-filter="all" aria-pressed="true">All<span class="n">%d</span></button>' % len(posts)]
    for f in FILTERS:
        if f in counts:
            chips.append('<button type="button" class="chip" data-filter="%s" aria-pressed="false">%s<span class="n">%d</span></button>' % (slugify(f), html.escape(f), counts[f]))

    years = []
    for p in posts:
        y = p['date'][:4]
        if not years or years[-1][0] != y:
            years.append((y, []))
        years[-1][1].append(p)
    jump = ' · '.join('<a href="#y%s">%s</a>' % (y, y) for y, _ in years)

    def article(p):
        title_plain = esc_attr(p['title'])
        link = p.get('imgLink') or (p['links'][0][1] if p.get('links') else '#')
        ext = link.startswith('http')
        tgt = ' target="_blank" rel="noopener"' if ext else ''
        if p['src']:
            cls = 'thumb logo' if (p['src'].endswith('.svg') or p.get('logo')) else 'thumb'
            thumb = '<a class="%s" href="%s"%s aria-label="%s"><img src="%s" alt="%s" loading="lazy"></a>' % (
                cls, html.escape(link, quote=True), tgt, 'Open source: ' + title_plain, p['src'], html.escape(p.get('alt', ''), quote=True))
        else:
            thumb = '<a class="thumb" href="%s"%s aria-label="%s"><span class="tile">%s</span></a>' % (
                html.escape(link, quote=True), tgt, 'Open source: ' + title_plain, html.escape(p.get('tile', '')))
        gallery = ''
        if p.get('gallery'):
            gallery = '<div class="gallery">%s</div>' % ''.join(
                '<figure><a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy"></a><figcaption>%s</figcaption></figure>' % (
                    html.escape(g[0], quote=True), html.escape(g[0], quote=True), html.escape(g[1], quote=True), g[2]) for g in p['gallery'])
        links = ''.join('<li><a href="%s"%s>%s →</a></li>' % (
            html.escape(u, quote=True), ' target="_blank" rel="noopener"' if u.startswith('http') else '', t) for t, u in p.get('links', []))
        return ('<article class="post%s" id="%s" data-cat="%s">%s<div class="body"><div class="meta"><span>%s</span><span class="tag">%s</span></div>'
                '<h3>%s</h3><p>%s</p>%s<ul class="links">%s</ul></div></article>') % (
            ' has-gallery' if gallery else '', p['id'], p['catslug'], thumb, html.escape(p['when']), html.escape(TYPE_NAME.get(p['type'], p['type'])), p['title'], p['blurb'], gallery, links)

    body = '\n'.join('<section class="year" id="y%s"><h2>%s</h2>\n%s\n</section>' % (y, y, '\n'.join(article(p) for p in ps)) for y, ps in years)
    first, last = years[-1][0], years[0][0]

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>News | Jonathan E. Abel</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#2c5282">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0f1419">
<meta name="description" content="Talks, books, reviews, projects and events from Jonathan E. Abel, {first}–{last}.">
<style>{CSS}</style>
{head_an}
<!-- Microsoft Clarity (heatmaps and session recordings) -->
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zhpuooq3ib");
</script>
</head>
<body>
<nav><div class="nav-container">
<a href="../index.html" class="nav-brand">Jonathan E. Abel</a>
<ul class="nav-links">
<li><a href="../index.html#about">About</a></li>
<li><a href="index.html" aria-current="page">News</a></li>
<li><a href="../index.html#research">Research</a></li>
<li><a href="../index.html#books">Books</a></li>
<li><a href="../index.html#teaching">Teaching</a></li>
<li><a href="../index.html#contact">Contact</a></li>
<li><a href="../cv.html">CV</a></li>
<li><a href="../ja/index.html" lang="ja" hreflang="ja">日本語</a></li>
</ul></div></nav>
<main class="container">
<header class="page"><h1>News</h1>
<p>Talks, books, reviews, projects and events, {first}–{last}. Each image links to the page it came from.</p></header>
<div class="toolbar" role="group" aria-label="Filter news by type"><span class="label">Show</span>
{''.join(chips)}
<div class="jump">Jump to: {jump}</div></div>
{body}
<p class="empty" id="empty" hidden>No posts of this type.</p>
</main>
<footer><p>&copy; {date.today().year} Jonathan E. Abel. <a href="../index.html">Home</a></p></footer>
<script>{JS}</script>
<script src="../assets/js/click-tracking.js" defer></script>
{foot_an}
</body>
</html>
"""
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)

    # ---- homepage: nav link + Latest news section ----
    latest = posts[:3]
    cards = ''.join(
        '<article class="news-card"><a class="news-thumb" href="news/index.html#%s">%s</a>'
        '<div class="news-card-body"><div class="news-meta">%s · %s</div><h3><a href="news/index.html#%s">%s</a></h3></div></article>' % (
            p['id'],
            ('<img src="news/%s" alt="%s" loading="lazy">' % (p['src'], html.escape(p.get('alt', ''), quote=True))) if p['src'] else '',
            html.escape(p['when']), html.escape(TYPE_NAME.get(p['type'], p['type'])), p['id'], p['title']) for p in latest)
    section = ('<!-- NEWS:START (generated by news/src/build_news.py) -->\n'
               '    <section id="news">\n'
               '        <div class="news-head"><h2>Latest news</h2><a href="news/index.html">All news →</a></div>\n'
               '        <div class="news-grid">%s</div>\n'
               '    </section>\n    <!-- NEWS:END -->') % cards
    news_css = ('/* NEWS-CSS:START */\n'
                '        .news-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:.75rem}\n'
                '        .news-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.5rem;margin-top:1rem}\n'
                '        .news-card{border:1px solid var(--color-border);border-radius:4px;overflow:hidden;background:var(--color-bg)}\n'
                '        .news-thumb,.news-thumb:hover{display:flex;height:170px;align-items:center;justify-content:center;background:var(--color-hover);border-bottom:0}\n'
                '        .news-thumb img{max-width:100%;max-height:100%;object-fit:contain}\n'
                '        .news-card-body{padding:1rem 1.25rem 1.25rem}\n'
                '        .news-meta{font-size:.82rem;color:var(--color-text-light)}\n'
                '        .news-card h3{font-family:var(--font-serif);font-weight:400;font-size:1.15rem;line-height:1.35;margin-top:.25rem}\n'
                '        .news-card h3 a{color:var(--color-text);text-decoration:none}.news-card h3 a:hover{color:var(--color-accent)}\n'
                '        @media (max-width:760px){.news-grid{grid-template-columns:minmax(0,1fr)}}\n'
                '        /* NEWS-CSS:END */')
    h = index_html
    if 'NEWS-CSS:START' in h:
        h = re.sub(r'/\* NEWS-CSS:START \*/.*?/\* NEWS-CSS:END \*/', lambda m: news_css, h, flags=re.S)
    else:
        h = h.replace('    </style>', '        ' + news_css + '\n    </style>', 1)
    if 'NEWS:START' in h:
        h = re.sub(r'<!-- NEWS:START.*?<!-- NEWS:END -->', lambda m: section, h, flags=re.S)
    else:
        h = h.replace('    <section id="research">', '    ' + section + '\n\n    <section id="research">', 1)
    if '>News</a></li>' not in h:
        h = h.replace('<li><a href="#research">Research</a></li>', '<li><a href="#news">News</a></li>\n            <li><a href="#research">Research</a></li>', 1)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(h)
    print('built', len(posts), 'posts;', len(os.listdir(IMG_OUT)), 'images;', counts)


if __name__ == '__main__':
    build()
