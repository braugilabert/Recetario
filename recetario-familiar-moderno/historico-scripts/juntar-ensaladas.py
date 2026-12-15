import sys,json,collections,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-ilustraciones-sin-rayas.pdf');data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));rows=data['index'];assert len(src.pages)==151 and len(rows)==145
w=PdfWriter();families={'regular':[],'bold':[]};seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name not in ('Baskerville','Baskerville-SemiBold') or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};families['bold' if name.endswith('SemiBold') else 'regular'].append((ref,widths))
assert families['regular'] and families['bold']
fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def put(fd,cmd,s,x,y,size,style,color,alignright=False):
 parts=[];total=0
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=None
  choices=families['bold']+families['regular'] if style=='bold' else families['regular'];f=next((v for v in choices if c in v[1]),None)
  if f is None:
   try:c=ch.encode('cp1252')[0]
   except UnicodeEncodeError:c=ord('?')
   key='PairFallback';width=550;fd[NameObject('/'+key)]=fallback
  else:
   key='PairFont'+str(f[0].idnum);width=f[1][c]
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  parts.append((key,c));total+=width*size/1000
 if alignright:x-=total
 cmd.extend([color+' rg','BT',f'1 0 0 1 {x:.2f} {y:.2f} Tm']);curr=''
 for key,c in parts:
  if key!=curr:cmd.append(f'/{key} {size} Tf');curr=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
def add_pair():
 page=w.add_blank_page(width=540,height=666);fd=DictionaryObject();art1=src.pages[93]['/Resources']['/XObject']['/Fm59'].get_object();art2=src.pages[94]['/Resources']['/XObject']['/Fm61'].get_object();page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):fd,NameObject('/XObject'):DictionaryObject({NameObject('/Mercat'):w._add_object(art1.clone(w)),NameObject('/Brevas'):w._add_object(art2.clone(w))})});cmd=['q']
 designs=[('Ensalada «El Mercat»',['Lechugas variadas · Foie en dados o láminas · Queso','de Burgos en dados · Mango en dados · Aceite de','oliva · Vinagre de Módena o zumo de naranja · Miel'],['Dispón las lechugas con el foie, el queso de Burgos y el mango. Aliña con aceite, vinagre de','Módena o zumo de naranja y miel.'],'Mercat',0),('Ensalada de brevas',['Lechuga · Brevas · Langostinos · Setas o','champiñones · Aceite de oliva · Sal · Vinagre de','Módena'],['Combina la lechuga, las brevas, los langostinos y las setas o champiñones. Aliña con aceite,','sal y vinagre de Módena.'],'Brevas',-300)]
 for title,ingredients,prep,key,dy in designs:
  put(fd,cmd,title,55,623+dy,20,'regular','0.66 0.29 0.18');cmd+=['0.54 0.59 0.46 RG','0.55 w',f'58 {601+dy} m 482 {601+dy} l S'];put(fd,cmd,'Ingredientes',58,576+dy,13.5,'bold','0.36 0.43 0.25')
  for i,s in enumerate(ingredients):put(fd,cmd,s,58,556+dy-13*i,11.5,'regular','0.19 0.16 0.13')
  cmd+=['q',f'1 0 0 1 0 {300+dy} cm',f'/{key} Do','Q']
  if key=='Brevas':cmd+=['q','1 1 1 rg','472 184 10 105 re f','Q']
  cmd+=['0.54 0.59 0.46 RG','0.55 w',f'58 {475+dy} m 482 {475+dy} l S'];put(fd,cmd,'Preparación',58,456+dy,13.5,'bold','0.36 0.43 0.25')
  for i,s in enumerate(prep):put(fd,cmd,s,58,436+dy-13*i,11.5,'regular','0.19 0.16 0.13')
 put(fd,cmd,'94',263,32,10,'regular','0.66 0.29 0.18');cmd.append('Q');stream=DecodedStreamObject();stream.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=w._add_object(stream)
def newnum(old):return old-1 if old>=96 else (94 if old==95 else old)
recipe_pages={r['page']-3 for r in rows if r['type']=='recipe'}
updated=0
for n in range(1,len(src.pages)+1):
 if n==94:add_pair();continue
 if n==95:continue
 page=w.add_page(src.pages[n-1]);cmd=['q'];changed=False
 if 3<=n<=8:
  j=n-3;start=len(rows)*j//6;end=len(rows)*(j+1)//6;fd=page['/Resources']['/Font']
  for i in range(start,end):
   r=rows[i]
   if not r.get('page'):continue
   old=r['page']-3;new=newnum(old)
   if old==new:continue
   y=580-(i-start)*21;cmd+=['1 1 1 rg',f'448 {y-4:.2f} 43 17 re f'];put(fd,cmd,str(new),480,y,13,'regular','0.19 0.16 0.13',True);changed=True;updated+=1
 if n>=96:
  is_number=[n in recipe_pages]
  def vis(t,cm,tm,font,size):
   x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4];y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5]
   if 15<y<45 and 230<x<310 and t.strip().isdigit():is_number[0]=True
  src.pages[n-1].extract_text(visitor_text=vis)
  ann=ArrayObject()
  for ref in page.get('/Annots',[]):
   ob=ref.get_object();s=str(ob.get('/Contents','')).strip();rect=ob.get('/Rect',[0,0,0,0]);numeric=s.isdigit() and 15<float(rect[1])<45
   if numeric:is_number[0]=True
   else:ann.append(ref)
  if page.get('/Annots') is not None:page[NameObject('/Annots')]=ann
  if is_number[0]:
   fd=page['/Resources']['/Font'];cmd+=['1 1 1 rg','240 18 62 29 re f'];put(fd,cmd,str(n-1),263,32,10,'regular','0.66 0.29 0.18');changed=True
 if changed:
  cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));old=page.raw_get('/Contents');old=list(old) if isinstance(old,ArrayObject) else [old];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-ensaladas-juntas.pdf';w.write(out);print('Creado',out,len(w.pages),'paginas, indices actualizados',updated)
newrows=[dict(r,**({'page':newnum(r['page']-3)} if r.get('page') else {})) for r in rows];(p/'datos/indice-vigente.json').write_text(json.dumps({'pdf':out.name,'index':newrows},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
