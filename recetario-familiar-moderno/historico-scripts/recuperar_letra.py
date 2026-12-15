import sys,math
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ContentStream,DecodedStreamObject
p=Path('recetario-familiar-moderno'); old=PdfReader(p/'recetario-familiar-moderno.pdf'); src=PdfReader(p/'recetario-familiar-actualizado-con-postres.pdf'); w=PdfWriter()
fonts=[]; seen=set()
for page in old.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object(); name=str(f.get('/BaseFont','')).split('+')[-1]
  if name not in ('Baskerville','Baskerville-SemiBold') or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen: continue
  seen.add(ref.idnum); first=int(f.get('/FirstChar',0)); chars={i+first:float(width) for i,width in enumerate(f.get('/Widths',[])) if width and first+i<256}
  fonts.append((name,ref,chars))
regular=[x for x in fonts if x[0]=='Baskerville']; bold=[x for x in fonts if x[0]=='Baskerville-SemiBold']
targets={2,*range(18,27),*range(34,38)}
for i in range(len(src.pages)):
 page=w.add_page(src.pages[i])
 if i not in targets:continue
 runs=[]
 def visitor(t,cm,tm,font,size):
  if not t.strip() or not font:return
  name=str(font.get('/BaseFont',''))
  if 'BaskOldFace' not in name and 'TimesNewRoman' not in name:return
  x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4]; y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5]; fs=size*abs(cm[0]); runs.append((t.strip(),x,y,fs,name))
 src.pages[i].extract_text(visitor_text=visitor)
 cs=ContentStream(page.get_contents(),w); result=[]; block=[]; inside=False
 for operands,op in cs.operations:
  if op==b'BT': inside=True;block=[(operands,op)];continue
  if inside:
   block.append((operands,op))
   if op==b'ET':
    fontnames=[str(a[0]) for a,b in block if b==b'Tf']; remove=any(any(k in str(page['/Resources']['/Font'][n].get_object().get('/BaseFont')) for k in ('BaskOldFace','TimesNewRoman')) for n in fontnames)
    if not remove:result.extend(block)
    inside=False
   continue
  result.append((operands,op))
 cs.operations=result;page.replace_contents(cs)
 res=page['/Resources']['/Font']; used={}; commands=['q']
 for t,x,y,fs,name in runs:
  if i==2: color='0.36 0.43 0.25' if t in ('Entrantes','Platos principales','Postres','Mis recetas') else ('0.66 0.29 0.18' if t=='Índice' else '0.19 0.16 0.13')
  else: color='0.66 0.29 0.18' if fs>24 or t.startswith('Para revisar:') or (t.isdigit() and y<45) else ('0.36 0.43 0.25' if t in ('Ingredientes','Preparación') else '0.19 0.16 0.13')
  choices=bold+regular if ('TimesNewRoman' in name and fs>15) else regular
  commands.extend([color+' rg','BT',f'1 0 0 1 {x:.3f} {y:.3f} Tm'])
  current=None
  for ch in t:
   try: code=ch.encode('mac_roman')[0]
   except (UnicodeEncodeError,IndexError): code=None
   chosen=next((v for v in choices if code in v[2]),None)
   if chosen is None:
    if ch in '½¼°':
     # Standard Helvetica covers the few symbols absent from the source subsets.
     key='Fallback'; res[NameObject('/'+key)]=NameObject('/Helvetica') if False else res.get('/F8')
     # Existing Arial PDF font has subset-specific codes, so use a standard simple font.
     from pypdf.generic import DictionaryObject
     if key not in used: used[key]=True;res[NameObject('/'+key)]=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
     code=ch.encode('cp1252')[0]
    else: raise ValueError(f'No source glyph: {ch!r}')
   else:
    key='Orig'+str(chosen[1].idnum)
    if key not in used:res[NameObject('/'+key)]=w._add_object(chosen[1].get_object().clone(w));used[key]=True
   if key!=current:commands.append(f'/{key} {fs:.3f} Tf');current=key
   commands.append(f'<{code:02X}> Tj')
  commands.append('ET')
 commands.append('Q'); stream=DecodedStreamObject();stream.set_data(('\n'.join(commands)).encode('ascii'));page.merge_page if False else None
 from pypdf.generic import ArrayObject
 current=page.get('/Contents'); pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),current,w._add_object(post),w._add_object(stream)])
out=p/'recetario-familiar-baskerville.pdf';w.write(out);print('Creado:',out,'páginas:',len(w.pages))
