# Baixa a galeria de listagens da Fab (API publica /i/listings/<id>) e monta uma folha de contato por listagem.
# Uso: python -I fab_gallery.py <listings.json> <outdir>   (listings.json = {"slug": "listingId", ...})
import json, sys, os, io, urllib.request
from PIL import Image, ImageDraw
UA={'User-Agent':'Mozilla/5.0'}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30).read()
lst=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
meta={}
for slug,lid in lst.items():
    try:
        d=json.loads(get(f'https://www.fab.com/i/listings/{lid}'))
    except Exception as e:
        print('ERR',slug,e); continue
    imgs=[]
    for m in d.get('medias') or []:
        im=[i for i in m.get('images',[]) if i.get('width',0)<=1280]
        if not im: continue
        im.sort(key=lambda i:i['width']); pick=[i for i in im if i['width']>=640] or im
        imgs.append(pick[0]['url'])
    meta[slug]={'title':d.get('title'),'n':len(imgs),'tags':[t.get('name') for t in d.get('tags',[])][:12]}
    tiles=[]
    for u in imgs[:12]:
        try: tiles.append(Image.open(io.BytesIO(get(u))).convert('RGB'))
        except Exception as e: print('img err',slug,e)
    if not tiles: continue
    W=640; H=360; cols=3 if len(tiles)>4 else 2; rows=(len(tiles)+cols-1)//cols
    sheet=Image.new('RGB',(cols*W,rows*H+40),(20,20,20)); dr=ImageDraw.Draw(sheet)
    dr.text((8,10),f"{slug}: {d.get('title','')[:110]}",fill=(255,255,255))
    for k,t in enumerate(tiles):
        t.thumbnail((W,H)); x=(k%cols)*W; y=40+(k//cols)*H
        sheet.paste(t,(x+(W-t.width)//2,y+(H-t.height)//2))
    sheet.save(os.path.join(out,slug+'.jpg'),quality=82)
    print('ok',slug,len(tiles))
json.dump(meta,open(os.path.join(out,'meta.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
