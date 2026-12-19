import re,ssl,urllib.request,concurrent.futures,html
h=open('../../news/index.html',encoding='utf-8').read()
urls=sorted(set(html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"',h)))
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
ctx=ssl.create_default_context()
def chk(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25,context=ctx); return r.status,u
    except urllib.error.HTTPError as e: return e.code,u
    except Exception as e: return str(e)[:40],u
with concurrent.futures.ThreadPoolExecutor(12) as ex:
    for s,u in sorted(ex.map(chk,urls),key=lambda x:str(x[0])):
        if s!=200: print(s,u)
print(len(urls),'checked')
