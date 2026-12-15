import sys,json,logging,copy
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,ContentStream,RectangleObject,TextStringObject,ByteStringObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-recetas-revisadas.pdf');cover=PdfReader(p/'recetario-familiar-portada-renovada.pdf');data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));seq=data['pages'];rows=data['index'];assert len(seq)==154
fonts=[];seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name not in ('Baskerville','Baskerville-SemiBold') or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};fonts.append((name,ref,widths))
regular=[f for f in fonts if f[0]=='Baskerville'];bold=[f for f in fonts if f[0]=='Baskerville-SemiBold'];assert regular and bold
w=PdfWriter();fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def ensure_fonts(page):
 resources=page['/Resources'];fd=resources.get('/Font')
 if fd is None:fd=DictionaryObject();resources[NameObject('/Font')]=fd
 fd[NameObject('/Fallback')]=fallback;return fd
def drawing(fd,commands,s,x,y,size,style,color,maxwidth=None,alignright=False):
 choices=bold+regular if style in ('bold','bolditalic') else regular;pieces=[];total=0
 for ch in s:
  try:code=ch.encode('mac_roman')[0]
  except (UnicodeEncodeError,IndexError):code=None
  f=next((v for v in choices if code in v[2]),None)
  if f is None:
   try:code=ch.encode('cp1252')[0]
   except UnicodeEncodeError:code=ord('?')
   key='Fallback';width=550
  else:
   key='Orig'+str(f[1].idnum);width=f[2][code]
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[1].get_object().clone(w))
  pieces.append((key,code));total+=width*size/1000
 scale=min(1,maxwidth/total) if maxwidth and total else 1
 if alignright:x-=total*scale
 shear=.18 if style=='bolditalic' else 0
 commands.extend([color+' rg','BT',f'{scale:.5f} 0 {shear:.3f} 1 {x:.3f} {y:.3f} Tm']);current=None
 for key,code in pieces:
  if key!=current:commands.append(f'/{key} {size:.2f} Tf');current=key
  commands.append(f'<{code:02X}> Tj')
 commands.append('ET')
def add_index(chunk):
 page=w.add_blank_page(width=540,height=666);page[NameObject('/Resources')]=DictionaryObject();fd=ensure_fonts(page);cmd=['q'];drawing(fd,cmd,'Índice',58,612,30,'regular','0.66 0.29 0.18');cmd.extend(['0.54 0.59 0.46 RG','0.7 w','58 601 m 482 601 l S']);gap=420/(len(chunk)-1) if len(chunk)>1 else 0
 for j,r in enumerate(chunk):
  typ=r['type'];style={'group':'bold','category':'bolditalic','recipe':'regular'}[typ];size=14.5 if typ=='group' else 13;color='0.36 0.43 0.25' if typ!='recipe' else '0.19 0.16 0.13';drawing(fd,cmd,r['title'],62 if typ!='recipe' else 72,580-j*gap,size,style,color,maxwidth=385)
  if r.get('page'):drawing(fd,cmd,str(r['page']),480,580-j*gap,13,'regular','0.19 0.16 0.13',alignright=True)
 cmd.append('Q');stream=DecodedStreamObject();stream.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=w._add_object(stream)
def remove_blocks(page,pred):
 stream=ContentStream(page.get_contents(),w);out=[];block=[];inside=False
 for args,op in stream.operations:
  if op==b'BT':inside=True;block=[(args,op)];continue
  if inside:
   block.append((args,op))
   if op==b'ET':
    chunks=[]
    for a,o in block:
     if o==b'Tj':chunks.extend(str(x) for x in a if isinstance(x,(TextStringObject,ByteStringObject)))
     if o==b'TJ':chunks.extend(str(x) for x in a[0] if isinstance(x,(TextStringObject,ByteStringObject)))
    if not pred(''.join(chunks)):out.extend(block)
    inside=False
  else:out.append((args,op))
 stream.operations=out;page.replace_contents(stream)
def append_commands(page,cmd):
 original=ContentStream(page.get_contents(),w);pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),w._add_object(original),w._add_object(post),w._add_object(overlay)])
for i,item in enumerate(seq,1):
 if 3<=i<=11:
  j=i-3;chunk=rows[len(rows)*j//9:len(rows)*(j+1)//9];add_index(chunk);continue
 source=item['source'];clip=item.get('clip');title=item.get('title','')
 if clip:
  pg=copy.copy(src.pages[source-1]);pg.cropbox=RectangleObject([0,350,540,666] if clip=='top' else [0,55,540,350]);page=w.add_blank_page(width=540,height=666);page.merge_transformed_page(pg,Transformation().translate(0,280 if clip=='bottom' else 0))
 else:page=w.add_page(cover.pages[0] if source==1 else src.pages[source-1])
 # Remove original text operators for renamed titles and metadata before drawing replacements.
 if source==73:remove_blocks(page,lambda s:'Pularda rellena de Carmen' in s or ('Platos principales' in s and 'Carmen' in s))
 if source==81:remove_blocks(page,lambda s:'Tres ajos blancos con mel' in s)
 if source==114:remove_blocks(page,lambda s:'Platos principales' in s and 'Maribel' in s)
 if source==115:remove_blocks(page,lambda s:'Platos principales' in s and 'Maribel' in s)
 if source==105 and clip=='bottom':remove_blocks(page,lambda s:'Platos principales' in s and 'Maribel' in s)
 fd=ensure_fonts(page);cmd=['q']
 if source==73:drawing(fd,cmd,'Pularda rellena',55,598,22,'regular','0.66 0.29 0.18');cmd+=['0.41 0.47 0.30 rg',f'BT /Fallback 9 Tf 1 0 0 1 58 559 Tm <{("Platos principales").encode("cp1252").hex()}> Tj ET']
 if source==81:drawing(fd,cmd,'Ajoblanco con melón',55,598,22,'regular','0.66 0.29 0.18')
 if source==109 and clip=='bottom':cmd+=['1 1 1 rg','54 444 145 22 re f'];drawing(fd,cmd,'Preparación',58,448,14,'bold','0.36 0.43 0.25')
 if source in (114,115) or (source==105 and clip=='bottom'):
  y=582 if clip else 559;meta='Entrantes · Maribel';cmd+=['0.41 0.47 0.30 rg',f'BT /Fallback 9 Tf 1 0 0 1 58 {y} Tm <{meta.encode("cp1252").hex()}> Tj ET']
 if title or item.get('renumber'):
  cmd+=['1 1 1 rg','244 20 55 25 re f','0.66 0.29 0.18 rg',f'BT /Fallback 10 Tf 1 0 0 1 263 32 Tm <{str(i).encode().hex()}> Tj ET']
 cmd.append('Q')
 if len(cmd)>2:append_commands(page,cmd)
 assert len(w.pages)==i
out=p/'recetario-familiar-pularda-mas-recetas.pdf';w.write(out);print('Creado:',out,'páginas:',len(w.pages))
