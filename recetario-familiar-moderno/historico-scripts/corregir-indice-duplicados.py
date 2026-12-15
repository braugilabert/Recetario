import sys,json,re,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));rows=data['index']
assert rows[45]['title']=='Cocido con pelotas' and rows[49]['title']=='Migas de pan'
rows[45]['page']=52;rows[49]['page']=56
src=PdfReader(p/'recetario-familiar-titulos-unificados.pdf');w=PdfWriter()
fonts=[];seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name!='Baskerville' or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};fonts.append((ref,widths))
assert fonts
fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def draw(fd,cmd,s,x,y,size,color,weight=False,italic=False,maxwidth=None,alignright=False):
 parts=[];total=0
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=None
  f=next((v for v in fonts if c in v[1]),None)
  if f is None:
   try:c=ch.encode('cp1252')[0]
   except UnicodeEncodeError:c=ord('?')
   key='FixHelvetica';width=550;fd[NameObject('/'+key)]=fallback
  else:
   key='FixFont'+str(f[0].idnum);width=f[1][c]
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  parts.append((key,c));total+=width*size/1000
 scale=min(1,maxwidth/total) if maxwidth and total else 1
 if alignright:x-=total*scale
 cmd.extend([color+' rg',color+' RG','0.55 w','BT',('2 Tr' if weight else '0 Tr'),f'{scale:.5f} 0 {0.18 if italic else 0:.2f} 1 {x:.2f} {y:.2f} Tm']);curr=''
 for key,c in parts:
  if curr!=key:cmd.append(f'/{key} {size} Tf');curr=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1]);cmd=['q'];changed=False
 if 3<=n<=8:
  j=n-3;start=len(rows)*j//6;end=len(rows)*(j+1)//6;fd=page['/Resources']['/Font']
  for i in range(start,end):
   r=rows[i];y=580-(i-start)*21
   if r['type'] in ('group','category'):
    cmd+=['1 1 1 rg',f'58 {y-5:.2f} 390 20 re f'];draw(fd,cmd,r['title'],62,y,14.5 if r['type']=='group' else 13,'0.36 0.43 0.25',True,r['type']=='category',385);changed=True
   if i in (45,49):
    cmd+=['1 1 1 rg',f'448 {y-4:.2f} 43 17 re f'];draw(fd,cmd,str(r['page']-3),480,y,13,'0.19 0.16 0.13',alignright=True);changed=True
 if n in (49,53):
  fd=page['/Resources']['/Font']
  # These two recipes were missed previously because their names also occur in another section.
  cmd+=['1 1 1 rg','50 573 445 65 re f'];draw(fd,cmd,'Cocido con pelotas' if n==49 else 'Migas de pan',55,590,31,'0.66 0.29 0.18',maxwidth=425)
  if n==49:
   cmd+=['1 1 1 rg','54 252 440 50 re f']
   lines=['cocido y cocinar las pelotas en él, en otra olla. Respecto al tiempo de cocción','de las pelotas y cuándo añadir las patatas y el boniato:'];y=293
  else:
   cmd+=['1 1 1 rg','54 260 440 54 re f']
   lines=['de ingredientes y mezclar unos 5 minutos. Se pueden acompañar con uvas.','Respecto a la cantidad de aceite y cuándo volver a poner la sartén al fuego:'];y=305
  for i,s in enumerate(lines):draw(fd,cmd,s,58,y-i*13.5,11.2,'0.19 0.16 0.13',maxwidth=424)
  cmd+=['0.80 0.83 0.77 RG','0.4 w']
  for yy in range(int(y-40),80,-21):cmd.append(f'70 {yy} m 460 {yy} l S')
  changed=True
 if changed:
  cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));old=page.raw_get('/Contents');old=list(old) if isinstance(old,ArrayObject) else [old];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-indice-corregido.pdf';w.write(out);print('Creado:',out,len(w.pages),'paginas; indices Teresa: cocido 49, migas 53; Carmen 69, otras migas 121')
(p/'datos/maqueta-reorganizacion-personal.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
