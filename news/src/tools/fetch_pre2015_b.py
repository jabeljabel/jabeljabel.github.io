import re, ssl, urllib.request, json
ctx=ssl.create_default_context()
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30,context=ctx); return r.read()
def save(u,fn):
    try:
        b=get(u); open('news-images/pre2015/'+fn,'wb').write(b); print('saved',fn,len(b))
    except Exception as e: print('fail',fn,e)
for u in ['https://hazuma.hatenablog.com/entry/20110322','https://hazuma.hatenablog.com/entry/20110418']:
    try:
        h=get(u).decode('utf-8','ignore'); t=re.search(r'<title>(.*?)</title>',h,re.S).group(1); print(u,'|',t.strip()[:100], 'Abel' in h)
    except Exception as e: print(u,e)
for u in ['https://www.jpf.go.jp/e/project/intel/study/fellowship/2013/americas.html','https://ieas.berkeley.edu/reframing-311-cinema-literature-and-media-after-fukushima','https://www.acla.org/','https://stateofthediscipline.acla.org/']:
    try:
        h=get(u).decode('utf-8','ignore'); print(u); print('  imgs',[i for i in re.findall(r'<img[^>]+src=["\']([^"\']+)',h)][:12]); print('  og',re.findall(r'og:image["\'][^>]*content=["\']([^"\']+)',h)[:2])
        if 'stateofthe' in u: print('  links',sorted(set(re.findall(r'href="([^"]+)"',h)))[:60])
    except Exception as e: print(u,e)
save('https://minnesota-us.imgix.net/covers/9780816653522.jpg?auto=format&w=400','otaku-2009.jpg')
save('https://webfiles.ucpress.edu/coverimage/isbn13/9780520273344.jpg','redacted-award-2011.jpg')
