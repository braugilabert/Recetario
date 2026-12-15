import sys,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-ilustraciones-mejoradas.pdf');w=PdfWriter();families={'regular':[],'bold':[]};seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name not in ('Baskerville','Baskerville-SemiBold') or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};families['bold' if name.endswith('SemiBold') else 'regular'].append((ref,widths))
assert families['regular'] and families['bold']
fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def text(fd,cmd,s,x,y,size,style,color):
 parts=[]
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=None
  choices=families['bold']+families['regular'] if style=='bold' else families['regular'];f=next((v for v in choices if c in v[1]),None)
  if f is None:
   try:c=ch.encode('cp1252')[0]
   except UnicodeEncodeError:c=ord('?')
   key='Fallback';fd[NameObject('/'+key)]=fallback
  else:
   key='RecipeFont'+str(f[0].idnum)
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  parts.append((key,c))
 cmd.extend([color+' rg','BT',f'1 0 0 1 {x} {y} Tm']);curr=''
 for key,c in parts:
  if key!=curr:cmd.append(f'/{key} {size} Tf');curr=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
for n in range(1,len(src.pages)+1):
 if n!=78:w.add_page(src.pages[n-1]);continue
 page=w.add_blank_page(width=540,height=666);fd=DictionaryObject();source_form=src.pages[n-1]['/Resources']['/XObject']['/Fm58'].get_object();form=w._add_object(source_form.clone(w))
 page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):fd,NameObject('/XObject'):DictionaryObject({NameObject('/Dish'):form})})
 cmd=['q'];text(fd,cmd,'Tomate con pimientos',55,610,31,'regular','0.66 0.29 0.18');text(fd,cmd,'y bacalao de Encarna',55,575,31,'regular','0.66 0.29 0.18')
 cmd+=['0.54 0.59 0.46 RG','0.55 w','58 548 m 482 548 l S'];text(fd,cmd,'Ingredientes',58,524,17,'bold','0.36 0.43 0.25')
 for i,s in enumerate(['Tomate de bote tipo pera','50 g de azúcar por cada 1 kg de tomate','Pimientos rojos asados','Bacalao']):text(fd,cmd,s,58,499-18*i,12,'regular','0.19 0.16 0.13')
 cmd+=['q','1.10 0 0 1.10 -33 -105 cm','/Dish Do','Q','0.54 0.59 0.46 RG','0.55 w','58 367 m 482 367 l S'];text(fd,cmd,'Preparación',58,343,17,'bold','0.36 0.43 0.25')
 for i,s in enumerate(['Cocina el tomate con el azúcar a fuego lento hasta que se haya','consumido el agua. Asa y pela los pimientos, mézclalos con el','tomate y añade el bacalao.']):text(fd,cmd,s,58,313-i*16,12,'regular','0.19 0.16 0.13')
 text(fd,cmd,'78',263,32,10,'regular','0.66 0.29 0.18');cmd.append('Q');stream=DecodedStreamObject();stream.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=w._add_object(stream)
out=p/'recetario-familiar-ficha-encarna.pdf';w.write(out);print('Creado',out,len(w.pages),'paginas')
