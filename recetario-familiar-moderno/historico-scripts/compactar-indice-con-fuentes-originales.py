import sys,json,copy,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,RectangleObject
p=Path('recetario-familiar-moderno')
source=PdfReader(p/'recetario-familiar-edicion-revisada.pdf');original=PdfReader(p/'recetario-familiar-fichas-revisadas.pdf')
data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));rows=data['index'];assert len(rows)==145 and len(original.pages)==154 and len(source.pages)==153
w=PdfWriter()
# Replicate each row from the original index, including its original font and indentation.
def fragment(src,rect,dy,dst):
 clip=copy.copy(src);clip.cropbox=RectangleObject(rect)
 dst.merge_transformed_page(clip,Transformation().translate(0,dy),over=False)
# The index page number column uses the embedded regular Baskerville, exactly as before.
fontref=None
for pg in original.pages[2:11]:
 for ref in pg.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object()
  if str(f.get('/BaseFont','')).endswith('+Baskerville') and str(f.get('/Encoding'))=='/MacRomanEncoding':
   first=int(f.get('/FirstChar',0));widths={first+i:float(x) for i,x in enumerate(f.get('/Widths',[])) if x}
   if all(ord(c) in widths for c in '0123456789'):
    fontref=ref;break
 if fontref:break
# The original uses multiple subset fonts for digits; draw each with a matching font.
fonts=[]
for pg in original.pages[2:11]:
 for ref in pg.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object()
  if str(f.get('/BaseFont','')).endswith('+Baskerville') and str(f.get('/Encoding'))=='/MacRomanEncoding':
   first=int(f.get('/FirstChar',0));widths={first+i:float(x) for i,x in enumerate(f.get('/Widths',[])) if x};fonts.append((ref,widths))
assert fonts

def put_num(page,cmd,num,y):
 fd=page['/Resources']['/Font'];pieces=[];total=0
 for c in str(num):
  code=ord(c);ref,width=next((r,ww) for r,ww in fonts if code in ww)
  key='IndexNum'+str(ref.idnum)
  if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(ref.get_object().clone(w))
  pieces.append((key,code));total+=width[code]*13/1000
 cmd+=['0.19 0.16 0.13 rg','BT',f'1 0 0 1 {480-total:.2f} {y:.2f} Tm']
 for key,code in pieces:cmd.extend([f'/{key} 13 Tf',f'<{code:02X}> Tj'])
 cmd+=['ET']
# Determine where each original index row lives in the original nine-page layout.
orig_positions=[]
for j in range(9):
 start=len(rows)*j//9;end=len(rows)*(j+1)//9;length=end-start;gap=420/(length-1)
 for i in range(length):orig_positions.append((j+2,580-i*gap))
assert len(orig_positions)==len(rows)
# Keep the same top and footer; 25 rows at 21 points make use of the rest of the sheet.
for page_no in (1,2):w.add_page(source.pages[page_no-1])
for j in range(6):
 start=len(rows)*j//6;end=len(rows)*(j+1)//6;pg=w.add_blank_page(width=540,height=666)
 fragment(original.pages[2],[0,595,540,650],0,pg)
 commands=['q']
 for k in range(start,end):
  old_index,oldy=orig_positions[k];newy=580-(k-start)*21
  fragment(original.pages[old_index],[0,oldy-5,450,oldy+15],newy-oldy,pg)
  if rows[k].get('page'):put_num(pg,commands,rows[k]['page']-3,newy)
 commands.append('Q');s=DecodedStreamObject();s.set_data(pg.get_contents().get_data()+b'\n'+('\n'.join(commands)).encode('ascii'));pg[NameObject('/Contents')]=w._add_object(s)
# Current PDF has eight index pages. Removing two shifts every subsequent page number by two.
footer=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')})
footerref=w._add_object(footer); recipe_pages={r['page']-1 for r in rows if r['type']=='recipe'}
for old in range(11,len(source.pages)+1):
 sourcepage=copy.copy(source.pages[old-1]);flat=DecodedStreamObject();flat.set_data(sourcepage.get_contents().get_data());sourcepage[NameObject('/Contents')]=w._add_object(flat);page=w.add_page(sourcepage);new=old-2;found=[False]
 def visit(t,cm,tm,font,size):
  y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5];x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4]
  if 15<y<45 and 230<x<310 and t.strip().isdigit():found[0]=True
 source.pages[old-1].extract_text(visitor_text=visit)
 ann=ArrayObject()
 for ref in page.get('/Annots',[]):
  ob=ref.get_object();s=str(ob.get('/Contents','')).strip()
  rect=ob.get('/Rect',[0,0,0,0]);numeric=s.isdigit() and 15<float(rect[1])<45
  if numeric:found[0]=True
  else:ann.append(ref)
 if page.get('/Annots') is not None:page[NameObject('/Annots')]=ann
 if old in recipe_pages or found[0]:
  res=page['/Resources'];fd=res['/Font'];fd[NameObject('/FooterNew')]=footerref
  cmd=f'q 1 1 1 rg 240 18 62 29 re f 0.66 0.29 0.18 rg BT /FooterNew 10 Tf 1 0 0 1 263 32 Tm ({new}) Tj ET Q'
  pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(cmd.encode('ascii'))
  oldc=page.raw_get('/Contents');oldc=list(oldc) if isinstance(oldc,ArrayObject) else [oldc]
  page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*oldc,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-indice-ajustado.pdf';w.write(out);print('Creado:',out,len(w.pages),'paginas, 6 de indice')

