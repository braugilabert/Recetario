import sys,re,json,logging,struct
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,EncodedStreamObject,NumberObject,FloatObject
p=Path('recetario-familiar-moderno')
srcpath=p/'recetario-familiar-fichas-revisadas.pdf'
# Reuse the index's original Baskerville font setup and drawing functions.
code=(p/'codigo/montar-reorganizacion-personal.py').read_text(encoding='utf8')
code=code[:code.index('for i,item in enumerate(seq,1):')]
code=code.replace("sys.path.insert(0,'pdf-deps')","sys.path.insert(0,'pdf-deps')")
code=code.replace("p/'recetario-familiar-recetas-revisadas.pdf'","p/'recetario-familiar-fichas-revisadas.pdf'")
code=code.replace("cover=PdfReader(p/'recetario-familiar-portada-renovada.pdf')","cover=src")
exec(compile(code,'index_builder','exec'))
recipe_pages={r['page'] for r in rows if r['type']=='recipe'}
fixes={'cocci?n':'cocción','indicaci?n':'indicación','cu?ndo':'cuándo','a?adir':'añadir','l?quido':'líquido','az?car':'azúcar','preparaci?n':'preparación','c?mo':'cómo'}
fonts_all=regular
# One PDF text block encodes one character at a time; replace damaged glyphs using an embedded font.
def repair_block(m,fd):
 block=m.group(0); glyphs=list(re.finditer(rb'<([0-9a-fA-F]{2})>\s*Tj',block))
 if not glyphs:return block
 raw=bytes(int(g.group(1),16) for g in glyphs).decode('mac_roman');fixed=raw
 for a,b in fixes.items():fixed=fixed.replace(a,b)
 if fixed==raw:return block
 assert len(fixed)==len(raw),(raw,fixed)
 edits=[]
 for i,(old,new) in enumerate(zip(raw,fixed)):
  if old==new:continue
  code=new.encode('mac_roman')[0];font=next((x for x in fonts_all if code in x[2]),None)
  if font is None:raise RuntimeError('No hay glifo '+new)
  key='Repair'+str(font[1].idnum)
  if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(font[1].get_object().clone(w))
  g=glyphs[i];before=block[:g.start()];fs=list(re.finditer(rb'/(\S+)\s+([0-9.]+)\s+Tf',before));assert fs
  prev,size=fs[-1].groups();replacement=b'/'+key.encode()+b' '+size+b' Tf <'+format(code,'02X').encode()+b'> Tj /'+prev+b' '+size+b' Tf'
  edits.append((g.start(),g.end(),replacement))
 for a,b,replacement in reversed(edits):block=block[:a]+replacement+block[b:]
 return block
# Hand transcribed notes: preserve the last cooking step and put the open question directly after it.
redraw={50:(245,58,290,['precalentado. Dejar enfriar en el horno. Respecto a cómo preparar el relleno','y si se apaga el horno antes de dejarlo enfriar:']),61:(295,58,328,['Teresa indica que los pulpos roqueros son más pequeños y bastante blandos.','Respecto a los ingredientes del sofrito y la cantidad de pimienta negra:']),65:(325,58,358,['colocando peso encima. Cuando estén listos, añadir harina de maíz. Respecto a','las cantidades y el tiempo de prensado:']),67:(262,58,307,['posible desde el día anterior, o al menos 3 o 4 horas. Respecto a cómo incorporar','la mezcla de yemas, azúcar, leche condensada y Tulipán y distribuir la leche:'])}
counts={'annotations':0,'accents':0,'notes':0}
# Reuse the full-resolution original illustration sheet as a PDF image, without resampling.
png=(p/'ilustraciones/ilustraciones-recetas-belen-audios.png').read_bytes();chunks=[];pos=8
while pos<len(png):
 size=struct.unpack('>I',png[pos:pos+4])[0];kind=png[pos+4:pos+8]
 if kind==b'IDAT':chunks.append(png[pos+8:pos+8+size])
 pos+=size+12
img=EncodedStreamObject();img._data=b''.join(chunks)
img.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),NameObject('/Width'):NumberObject(1024),NameObject('/Height'):NumberObject(1536),NameObject('/ColorSpace'):NameObject('/DeviceRGB'),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/Filter'):NameObject('/FlateDecode'),NameObject('/DecodeParms'):DictionaryObject({NameObject('/Predictor'):NumberObject(15),NameObject('/Colors'):NumberObject(3),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/Columns'):NumberObject(1024)})})
imgref=w._add_object(img)
form=DecodedStreamObject();form.set_data(b'q 0 0 1 1 re W n 2 0 0 2 0 0 cm /sheet Do Q')
form.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),NameObject('/BBox'):ArrayObject([NumberObject(0),NumberObject(0),NumberObject(1),NumberObject(1)]),NameObject('/Resources'):DictionaryObject({NameObject('/XObject'):DictionaryObject({NameObject('/sheet'):imgref})})})
formref=w._add_object(form)
for oldnum in range(1,len(src.pages)+1):
 if 3<=oldnum<=10:
  j=oldnum-3;chunk=rows[len(rows)*j//8:len(rows)*(j+1)//8]
  chunk=[dict(r,page=(r['page']-1 if r.get('page',0)>=12 else r.get('page'))) for r in chunk]
  add_index(chunk);continue
 if oldnum==11:continue
 page=w.add_page(src.pages[oldnum-1]);newnum=oldnum-1 if oldnum>=12 else oldnum
 if oldnum<12:continue
 fd=ensure_fonts(page)
 if oldnum==28:
  xo=page['/Resources']['/XObject']; matches=[k for k,v in xo.items() if v.get_object().get('/Width')==512 and v.get_object().get('/Height')==768]
  assert len(matches)==1;xo[matches[0]]=formref
 # Remove surviving category labels rendered as annotations, and old page-number annotations.
 ann=ArrayObject()
 for ref in page.get('/Annots',[]):
  a=ref.get_object();s=str(a.get('/Contents','')).strip()
  if re.match(r'^(entrantes|platos principales|postres)\b',s,re.I):counts['annotations']+=1;continue
  if oldnum in recipe_pages and re.fullmatch(r'\d+',s):continue
  ann.append(ref)
 if page.get('/Annots') is not None:page[NameObject('/Annots')]=ann
 contents=page['/Contents'];contents=list(contents) if isinstance(contents,ArrayObject) else [contents]
 newcontents=[]
 for ref in contents:
  obj=ref.get_object();raw=obj.get_data()
  if b'<3F> Tj' in raw:
   old=raw;raw=re.sub(rb'BT\s.*?\sET',lambda m:repair_block(m,fd),raw,flags=re.S)
   if raw!=old:counts['accents']+=1
   obj=DecodedStreamObject();obj.set_data(raw);newcontents.append(w._add_object(obj))
  else:newcontents.append(ref)
 cmd=['q']
 if oldnum in recipe_pages:
  cmd+=['1 1 1 rg','240 18 62 29 re f'];drawing(fd,cmd,str(newnum),263,32,10,'regular','0.66 0.29 0.18')
 # Crop isolated slivers from the neighboring illustration in the original collage.
 if oldnum in {16,26,27,28,50,53,54,55,57,58,59,60,61,62,63,64,65,67}:
  cmd+=['1 1 1 rg','477 420 49 135 re f']
 if oldnum==57:
  # Keep the complete preparation up to the 20-minute instruction.
  cmd+=['1 1 1 rg','54 65 440 237 re f']
 if oldnum in redraw:
  low,x,top,lines=redraw[oldnum];cmd+=['1 1 1 rg',f'54 {low} 440 {top-low+13} re f']
  for i,s in enumerate(lines):drawing(fd,cmd,s,x,top-13.5*i,11.2,'regular','0.19 0.16 0.13',maxwidth=424)
  cmd+=['0.80 0.83 0.77 RG','0.4 w']
  for yy in range(int(top-13.5*len(lines)-12),80,-21):cmd.append(f'70 {yy} m 460 {yy} l S')
  counts['notes']+=1
 if oldnum==34:
  cmd+=['1 1 1 rg','53 581 440 44 re f'];drawing(fd,cmd,'Patatas con ternera, pavo o pollo',55,590,31,'regular','0.66 0.29 0.18',maxwidth=425)
 cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');over=DecodedStreamObject();over.set_data(('\n'.join(cmd)).encode('ascii'))
 page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*newcontents,w._add_object(post),w._add_object(over)])
out=p/'recetario-familiar-edicion-revisada.pdf';w.write(out);print('Creado',out,len(w.pages),counts)

