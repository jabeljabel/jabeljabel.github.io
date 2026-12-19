import re, ssl, urllib.request, json, sys, os
ctx=ssl.create_default_context()
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25,context=ctx)
    return r.status, r.geturl(), r.read()
pages={
 'otaku':'https://www.upress.umn.edu/9780816653522/otaku/',
 'otaku-kine':'https://mailman.yale.edu/pipermail/kinejapan/2009-April/061900.html',
 'redacted':'https://www.ucpress.edu/books/redacted/hardcover',
 'redacted-flyer':'https://www.ucpress.edu/flyer/books/redacted/hardcover',
 'nyt':'https://www.nytimes.com/2011/03/17/opinion/17azuma.html',
 'hazuma':'https://hazuma.hatenablog.com/archive/2011/04',
 'jf':'https://www.jpf.go.jp/e/project/intel/study/fellowship/2013/americas.html',
 'berkeley':'https://ieas.berkeley.edu/reframing-311-cinema-literature-and-media-after-fukushima',
 'japanforum':'https://www.tandfonline.com/doi/abs/10.1080/09555803.2014.916337',
 'acla':'https://stateofthediscipline.acla.org/list-view/category?c=data',
}
out={}
for k,u in pages.items():
    try:
        s,final,b=get(u); h=b.decode('utf-8','ignore')
        og=re.findall(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',h) or re.findall(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',h)
        t=re.search(r'<title[^>]*>(.*?)</title>',h,re.S)
        extra=[]
        if k=='hazuma': extra=sorted(set(re.findall(r'https://hazuma\.hatenablog\.com/entry/[^"\'<> ]+',h)))[:40]
        if k=='acla': extra=sorted(set(re.findall(r'href="([^"]*(?:big|data|abel)[^"]*)"',h,re.I)))[:20]
        if k=='japanforum': extra=re.findall(r'(Measures of waves|Beyond Fukushima)',h,re.I)[:3]
        out[k]=dict(status=s,final=final,title=(t.group(1).strip()[:120] if t else ''),og=og[:2],extra=extra)
    except Exception as e:
        out[k]=dict(err=str(e)[:150])
print(json.dumps(out,indent=1,ensure_ascii=False))
