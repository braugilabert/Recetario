import sys,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,ContentStream
p=Path('recetario-familiar-moderno'); old=PdfReader(p/'recetario-familiar-recetas-actualizadas.pdf');extra=PdfReader('paginas-teresa-baskerville-temporal.pdf');assert len(old.pages)==166 and len(extra.pages)==12
w=PdfWriter();font=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
for i in range(1,167):
 if i in (52,62,67): w.add_page(extra.pages[{52:9,62:10,67:11}[i]])
 if 3<=i<=11: w.add_page(extra.pages[i-3]);continue
 page=w.add_page(old.pages[i-1]);newnum=i+int(i>=52)+int(i>=62)+int(i>=67)
 if i>=52:
  found=[]
  def vis(t,cm,tm,font,size):
   x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4];y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5]
   if t.strip().isdigit() and 245<x<300 and 20<y<43:found.append(t)
  old.pages[i-1].extract_text(visitor_text=vis)
  if found:
   page['/Resources']['/Font'][NameObject('/Renumber')]=font
   cmd=f'q\n1 1 1 rg\n244 20 55 25 re f\n0.66 0.29 0.18 rg\nBT /Renumber 10 Tf 1 0 0 1 263 32 Tm <{str(newnum).encode().hex()}> Tj ET\nQ'
   content=ContentStream(page.get_contents(),w);pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');over=DecodedStreamObject();over.set_data(cmd.encode('ascii'));page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),w._add_object(content),w._add_object(post),w._add_object(over)])
assert len(w.pages)==169
out=p/'recetario-familiar-teresa-diciembre.pdf';w.write(out);print('Creado',out,len(w.pages),'páginas')
for i in [51,62,68]:print(i+1,ascii((w.pages[i].extract_text() or '')[:100]))
