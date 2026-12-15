import sys,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-solomillos-ilustrados.pdf');w=PdfWriter();families={'regular':[],'bold':[]};seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name not in ('Baskerville','Baskerville-SemiBold') or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};families['bold' if name.endswith('SemiBold') else 'regular'].append((ref,widths))
assert families['regular'] and families['bold']
fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def parts(fd,s,size,style):
 out=[];width=0
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=None
  choices=families['bold']+families['regular'] if style=='bold' else families['regular'];f=next((v for v in choices if c in v[1]),None)
  if f is None:
   try:c=ch.encode('cp1252')[0]
   except UnicodeEncodeError:raise ValueError('Caracter sin fuente: '+ch)
   key='PageFallback';advance=550;fd[NameObject('/'+key)]=fallback
  else:
   key='PageFont'+str(f[0].idnum);advance=f[1][c]
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  out.append((key,c));width+=advance*size/1000
 return out,width
def put(fd,cmd,s,x,y,size,style,color):
 spans,width=parts(fd,s,size,style);assert width<=425,(s,width);cmd.extend([color+' rg','BT',f'1 0 0 1 {x} {y} Tm']);curr=''
 for key,c in spans:
  if key!=curr:cmd.append(f'/{key} {size} Tf');curr=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
def wrap(fd,s,size,maxwidth):
 result=[];line=''
 for word in s.split():
  cand=(line+' '+word).strip()
  if parts(fd,cand,size,'regular')[1]>maxwidth and line:result.append(line);line=word
  else:line=cand
 if line:result.append(line)
 return result
recipes={
102:dict(title='Solomillos en escabeche',ingredients=['2 solomillos','1 vaso de agua de aceite de oliva 0,4°','1 vaso de vino de vinagre de manzana o Jerez','4 dientes de ajo','4 hojas pequeñas de laurel','15 granos de pimienta','Romero o tomillo'],prep='Limpia bien los solomillos y corta las puntas. Márcalos en una cazuela; añade el aceite, el vinagre, los ajos, el laurel y la pimienta, y cocina unos 15 minutos. Guarda cubiertos de aceite y sirve en filetes con romero o tomillo.',art='solomillos'),
105:dict(title='Mero con alioli',ingredients=['Mero o pescado similar','Aceite','Ajo','Nueces','Miel'],prep='Marca el mero en la sartén por la piel. Prepara un alioli con aceite y ajo, añadiendo nueces y miel, sin sal. Extiéndelo sobre la piel del pescado y hornea 3 minutos a 170 °C.',art='form',form='/Fm78',shift=-42),
110:dict(title='Rodaballo estofado',ingredients=['Rodaballo en trozos','Cebolla','Zanahoria','1 cucharada de harina','Cerveza','Caldo de pescado o marisco','Sal'],prep='Sofríe la cebolla y la zanahoria en taquitos con sal. Cuando estén rehogadas, añade la harina y un poco de cerveza y caldo de pescado o marisco. Coloca el rodaballo en una fuente con la piel hacia arriba, cúbrelo con la salsa y hornea unos 10 minutos a 160 °C.',art='rodaballo'),
111:dict(title='Solomillos con azúcar',ingredients=['Solomillos','Azúcar','1 sobre de sopa de cebolla','1 lata de refresco de limón'],prep='Pasa el solomillo por azúcar y dóralo en la cazuela para sellarlo. Añade la sopa de cebolla y el refresco de limón. Cocina en olla exprés durante 20 minutos.',art='form',form='/Fm86',shift=258),
124:dict(title='Bizcocho de zanahoria',ingredients=['4 huevos','200 g de azúcar','250 g de zanahorias peladas','7 g de levadura','125 ml de aceite de oliva o girasol','200 g de harina'],prep='Tritura las zanahorias con el aceite. Bate los huevos con el azúcar y añade la pasta de zanahoria. Incorpora la harina y la levadura y mezcla. Hornea a 185 °C durante 30 minutos, o a 150 °C durante 45 minutos, según las dos opciones anotadas.',art='form',form='/Fm107',shift=258),
126:dict(title='Flan de café',ingredients=['1 litro de nata para montar','1 sobre de preparado para flan de 8 raciones','3 cucharadas de café soluble o 1 vaso de 200 ml de café','2 cucharadas de azúcar'],prep='Mezcla todo y ponlo al fuego hasta que hierva. Vierte en el molde y deja enfriar en la nevera.',art='form',form='/Fm106',shift=-40),
}
def artwork(cmd,key,crop,dim,box):
 iw,ih=dim;x0,yt,x1,yb=crop;fx0=x0/iw;fx1=x1/iw;fy0=1-yb/ih;fy1=1-yt/ih;bx,by,bw,bh=box;ratio=(x1-x0)/(yb-yt);aw=min(bw,bh*ratio);ah=aw/ratio;x=bx+(bw-aw)/2;y=by+(bh-ah)/2;sx=aw/(fx1-fx0);sy=ah/(fy1-fy0);tx=x-fx0*sx;ty=y-fy0*sy
 cmd+=['q',f'{x:.3f} {y:.3f} {aw:.3f} {ah:.3f} re W n',f'{sx:.3f} 0 0 {sy:.3f} {tx:.3f} {ty:.3f} cm',f'/{key} Do','Q']
for n in range(1,len(src.pages)+1):
 if n not in recipes:w.add_page(src.pages[n-1]);continue
 r=recipes[n];page=w.add_blank_page(width=540,height=666);fd=DictionaryObject();xo=DictionaryObject();page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):fd,NameObject('/XObject'):xo});cmd=['q']
 put(fd,cmd,r['title'],55,590,31,'regular','0.66 0.29 0.18');cmd+=['0.54 0.59 0.46 RG','0.55 w','58 567 m 482 567 l S'];put(fd,cmd,'Ingredientes',58,542,17,'bold','0.36 0.43 0.25')
 yy=518
 for item in r['ingredients']:
  lines=wrap(fd,item,12,245 if r['art']=='form' else 424)
  for line in lines:put(fd,cmd,line,58,yy,12,'regular','0.19 0.16 0.13');yy-=16
 assert yy>=400,(n,yy)
 if r['art']=='form':
  form=src.pages[n-1]['/Resources']['/XObject'][r['form']].get_object();xo[NameObject('/Dish')]=w._add_object(form.clone(w));cmd+=['q',f"1 0 0 1 0 {r['shift']} cm",'/Dish Do','Q']
 cmd+=['0.54 0.59 0.46 RG','0.55 w','58 400 m 482 400 l S'];put(fd,cmd,'Preparación',58,377,17,'bold','0.36 0.43 0.25')
 lines=wrap(fd,r['prep'],12,424);assert len(lines)<=4,(n,lines)
 for i,line in enumerate(lines):put(fd,cmd,line,58,350-16*i,12,'regular','0.19 0.16 0.13')
 if r['art']=='solomillos':
  im=src.pages[n-1]['/Resources']['/XObject']['/SolomillosOriginal'].get_object();xo[NameObject('/Dish')]=w._add_object(im.clone(w));artwork(cmd,'Dish',(520,0,1024,510),(1024,1536),(155,75,230,215))
 elif r['art']=='rodaballo':
  form=src.pages[n-1]['/Resources']['/XObject']['/Fm85'].get_object();im=form['/Resources']['/XObject']['/Im41'].get_object();xo[NameObject('/Dish')]=w._add_object(im.clone(w));artwork(cmd,'Dish',(0,735,540,1090),(1086,1448),(142,75,256,200))
 put(fd,cmd,str(n),263,32,10,'regular','0.66 0.29 0.18');cmd.append('Q');stream=DecodedStreamObject();stream.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=w._add_object(stream)
out=p/'recetario-familiar-ingredientes-ordenados.pdf';w.write(out);print('Creado:',out,len(w.pages),'paginas; fichas ajustadas:',sorted(recipes))
