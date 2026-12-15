import sys,struct,logging,copy
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,EncodedStreamObject,NumberObject,BooleanObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-indice-corregido.pdf');w=PdfWriter()
fonts=[];seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name!='Baskerville' or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};fonts.append((ref,widths))
fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def draw(fd,cmd,s,x,y,size,color,maxwidth=424):
 parts=[];total=0
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=None
  f=next((v for v in fonts if c in v[1]),None)
  if f is None:
   try:c=ch.encode('cp1252')[0]
   except UnicodeEncodeError:c=ord('?')
   key='IllFallback';width=550;fd[NameObject('/'+key)]=fallback
  else:
   key='IllFont'+str(f[0].idnum);width=f[1][c]
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  parts.append((key,c));total+=width*size/1000
 scale=min(1,maxwidth/total) if total else 1
 cmd.extend([color+' rg','BT',f'{scale:.5f} 0 0 1 {x} {y} Tm']);curr=''
 for key,c in parts:
  if curr!=key:cmd.append(f'/{key} {size} Tf');curr=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
def pngref(name):
 data=(p/'ilustraciones'/name).read_bytes();width,height,depth,color,_,_,_=struct.unpack('>IIBBBBB',data[16:29]);assert (depth,color)==(8,2),(name,depth,color)
 pos=8;chunks=[]
 while pos<len(data):
  size=struct.unpack('>I',data[pos:pos+4])[0];kind=data[pos+4:pos+8]
  if kind==b'IDAT':chunks.append(data[pos+8:pos+8+size])
  pos+=size+12
 img=EncodedStreamObject();img._data=b''.join(chunks);img.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),NameObject('/Width'):NumberObject(width),NameObject('/Height'):NumberObject(height),NameObject('/ColorSpace'):NameObject('/DeviceRGB'),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/Interpolate'):BooleanObject(True),NameObject('/Filter'):NameObject('/FlateDecode'),NameObject('/DecodeParms'):DictionaryObject({NameObject('/Predictor'):NumberObject(15),NameObject('/Colors'):NumberObject(3),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/Columns'):NumberObject(width)})});return w._add_object(img),width,height
sheets={k:pngref(v) for k,v in {'belen':'ilustraciones-recetas-belen-audios.png','teresa':'ilustraciones-recetas-teresa.png','arroz':'ilustraciones-arroces-y-michirones.png','tres':'ilustraciones-teresa-pulpo-empanada-tarta.png','dulces':'ilustraciones-postres-nuevos.png'}.items()}
empty=DecodedStreamObject();empty.set_data(b'');empty.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),NameObject('/BBox'):ArrayObject([NumberObject(0),NumberObject(0),NumberObject(1),NumberObject(1)]),NameObject('/Resources'):DictionaryObject()});emptyref=w._add_object(empty)
# Source crops are coordinates in the original sheet, in pixels (left, top, right, bottom).
crops={13:('belen',(0,65,490,700)),23:('belen',(510,70,1024,700)),25:('belen',(0,800,490,1450)),47:('tres',(512,130,1024,720)),49:('teresa',(0,0,500,500)),53:('teresa',(0,1020,535,1536)),54:('arroz',(0,25,590,650)),55:('arroz',(600,35,1199,650)),56:('arroz',(0,690,575,1312)),57:('arroz',(590,690,1199,1312)),58:('tres',(0,130,500,730)),59:('dulces',(0,145,505,720)),60:('dulces',(515,145,1024,720)),61:('dulces',(0,825,490,1450)),62:('dulces',(500,810,1024,1460)),64:('tres',(0,890,515,1400))}
bottom={47,49,53,54,55,56,64}
# Text that must remain after the requested note is removed.
lastlines={47:(290,'precalentado. Dejar enfriar en el horno.'),49:(293,'cocido y cocinar las pelotas en él, en otra olla.'),53:(305,'de ingredientes y mezclar unos 5 minutos. Se pueden acompañar con uvas.'),55:(319,'hechas. El agua debe cubrir las verduras; la cantidad depende del arroz.'),64:(307,'posible desde el día anterior, o al menos 3 o 4 horas.')}
# clip a full-resolution sheet in PDF graphics space without modifying the source image.
def art(cmd,resource,crop,dim,box):
 iw,ih=dim;x0,yt,x1,yb=crop;fx0=x0/iw;fx1=x1/iw;fy0=1-yb/ih;fy1=1-yt/ih
 bx,by,bw,bh=box;ratio=(x1-x0)/(yb-yt);aw=min(bw,bh*ratio);ah=aw/ratio;x=bx+(bw-aw)/2;y=by+(bh-ah)/2
 sx=aw/(fx1-fx0);sy=ah/(fy1-fy0);tx=x-fx0*sx;ty=y-fy0*sy
 cmd+=['q',f'{x:.3f} {y:.3f} {aw:.3f} {ah:.3f} re W n',f'{sx:.3f} 0 0 {sy:.3f} {tx:.3f} {ty:.3f} cm',f'/{resource} Do','Q']
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1]);cmd=['q'];changed=False
 if n in crops or n in (29,39):
  # Clone resource dictionaries before replacing an image, so no other recipe is affected.
  res=copy.copy(page['/Resources']);xo=copy.copy(res.get('/XObject',DictionaryObject()));res[NameObject('/XObject')]=xo;page[NameObject('/Resources')]=res
  candidates=[(k,v) for k,v in xo.items() if v.get_object().get('/Subtype') in ('/Image','/Form')]
  assert len(candidates)==1,(n,[(k,v.get_object().get('/Subtype')) for k,v in candidates])
  oldkey,oldref=candidates[0]
  if n in (29,39):
   form=oldref.get_object();inner=[v for v in form['/Resources']['/XObject'].values() if v.get_object().get('/Subtype')=='/Image'];assert len(inner)==1
   im=inner[0].get_object();imgref=w._add_object(im.clone(w));iw=int(im['/Width']);ih=int(im['/Height']);crop=(0,840,600,ih) if n==29 else (590,845,iw,ih)
  else:
   sheet,crop=crops[n];imgref,iw,ih=sheets[sheet]
  xo[NameObject('/'+str(oldkey).lstrip('/'))]=emptyref;key='OriginalIllustration';xo[NameObject('/'+key)]=imgref
  if n in bottom:
   if n in lastlines:
    y,line=lastlines[n];cmd+=['1 1 1 rg',f'54 75 440 {y-75+9:.2f} re f'];draw(page['/Resources']['/Font'],cmd,line,58,y,11.2,'0.19 0.16 0.13')
   # Keep the new drawing comfortably below the last preparation line.
   art(cmd,key,crop,(iw,ih),(145,72,250,195))
  elif n in (29,39):art(cmd,key,crop,(iw,ih),(305,387,170,125))
  else:art(cmd,key,crop,(iw,ih),(331,419,151,137))
  changed=True
 if n==27:
  # Remove the rule between the two recipes and lower the first preparation rule.
  cmd+=['1 1 1 rg','57 353 427 2.5 re f','57 492 427 2.5 re f','57 192 427 2.5 re f','q /Fm14 Do Q','q /Fm15 Do Q','0.54 0.59 0.46 RG','0.55 w','58 482 m 482 482 l S','58 182 m 482 182 l S'];changed=True
 if n==58:
  cmd+=['1 1 1 rg','50 580 445 58 re f'];draw(page['/Resources']['/Font'],cmd,'Estofado de pulpo',55,590,31,'0.66 0.29 0.18');changed=True
 if changed:
  cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));old=page.raw_get('/Contents');old=list(old) if isinstance(old,ArrayObject) else [old];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-ilustraciones-mejoradas.pdf';w.write(out);print('Creado',out,len(w.pages),'paginas; ilustraciones restauradas',len(crops)+2)
