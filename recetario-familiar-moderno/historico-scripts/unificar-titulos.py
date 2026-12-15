import sys,json,collections,logging,unicodedata
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-indice-ajustado.pdf');data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));recipes=collections.defaultdict(list)
for r in data['index']:
 if r['type']=='recipe':recipes[r['page']-3].append(unicodedata.normalize('NFKC',r['title']))
fonts=[];seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name!='Baskerville' or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};fonts.append((ref,widths))
assert fonts
w=PdfWriter();fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def draw(fd,commands,s,x,y):
 size=31;pieces=[];total=0
 for ch in s:
  try:code=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:code=None
  f=next((v for v in fonts if code in v[1]),None)
  if f is None:
   try:code=ch.encode('cp1252')[0]
   except UnicodeEncodeError:code=ord('?')
   key='TitleFallback';width=550;fd[NameObject('/'+key)]=fallback
  else:
   key='TitleFont'+str(f[0].idnum);width=f[1][code]
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  pieces.append((key,code));total+=width*size/1000
 scale=min(1,425/total) if total else 1
 commands.extend(['0.66 0.29 0.18 rg','BT',f'{scale:.5f} 0 0 1 {x} {y} Tm']);current=None
 for key,code in pieces:
  if key!=current:commands.append(f'/{key} 31 Tf');current=key
  commands.append(f'<{code:02X}> Tj')
 commands.append('ET');return scale
changed=[];unresolved=[]
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1]);titles=recipes.get(n,[])
 if len(titles)!=1:continue
 candidates=[]
 def visitor(t,cm,tm,font,size):
  x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4];y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5];sz=abs(tm[0]*cm[0])*size
  if t.strip() and 580<=y<=650 and x<490 and 18<=sz<=50:candidates.append((y,sz,t))
 src.pages[n-1].extract_text(visitor_text=visitor)
 if not candidates:unresolved.append((n,titles[0]));continue
 maxsz=max(x[1] for x in candidates)
 if maxsz>=30.9:continue
 # Group transformed text by baseline and use the largest-font visible title group.
 title_candidates=[c for c in candidates if c[1]>=maxsz-0.1]
 baseline=round(title_candidates[-1][0],1)
 y=623 if baseline>=615 else 590
 cmd=['q','1 1 1 rg',f'50 {baseline-7:.1f} 445 43 re f']
 fd=page['/Resources']['/Font'];scale=draw(fd,cmd,titles[0],55,y);cmd.append('Q')
 old=page.raw_get('/Contents');old=list(old) if isinstance(old,ArrayObject) else [old]
 pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'))
 page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
 changed.append((n,titles[0],round(maxsz,1),round(scale,2)))
out=p/'recetario-familiar-titulos-unificados.pdf';w.write(out)
print('Creado',out,len(w.pages),'paginas; titulos cambiados:',len(changed),'sin localizar:',unresolved)
for item in changed:print(*item)
