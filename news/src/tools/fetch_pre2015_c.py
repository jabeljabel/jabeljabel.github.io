import re, ssl, urllib.request
ctx=ssl.create_default_context()
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30,context=ctx); return r.read()
def save(u,fn):
    try: b=get(u); open('news-images/pre2015/'+fn,'wb').write(b); print('saved',fn,len(b))
    except Exception as e: print('fail',fn,e)
for p in ['https://stateofthediscipline.acla.org/ideas-of-the-decade']:
    try:
        h=get(p).decode('utf-8','ignore')
        i=h.find('Big Data'); print(h[max(0,i-800):i+400])
    except Exception as e: print(p,e)
save('https://www.jpf.go.jp/common/images/logo_organization.svg','jf-fellowship-2013.svg')
save('https://ieas.berkeley.edu/sites/default/files/styles/panopoly_image_original/public/311banner.jpg?itok=LUyI71QQ','reframing-311-2014.jpg')
save('https://www.acla.org/themes/custom/acla_d11_0200/images/acla-logotext.svg','acla-2014.svg')
for u in ['https://www.nytimes.com/2011/03/17/opinion/17azuma.html','https://www.tandfonline.com/toc/rjfo20/26/3']:
    try: get(u); print('ok',u)
    except Exception as e: print('err',u,e)
