import sys,json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,ContentStream
p=Path('recetario-familiar-moderno'); old=PdfReader(p/'recetario-familiar-por-personas.pdf'); new=PdfReader('paginas-audios-baskerville-temporal.pdf');groups=json.loads((p/'datos'/'orden-audios-belen.json').read_text(encoding='utf8')); assert len(old.pages)==47 and len(new.pages)==6
w=PdfWriter();w.add_page(old.pages[0]);w.add_page(new.pages[0]); hfont=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')})); covers={'Belén':3,'Teresa':15,'Tía Maruja':30,'Tía Gracia':32}
for name,rows in groups.items():
 w.add_page(old.pages[covers[name]-1])
 for r in rows:
  if 'audio_page' in r: page=w.add_page(new.pages[r['audio_page']])
  else:
   page=w.add_page(old.pages[r['source_page']-1]);page['/Resources']['/Font'][NameObject('/UpdatedFolio')]=hfont
   cmd=f'q\n1 1 1 rg\n245 20 52 24 re f\n0.66 0.29 0.18 rg\nBT /UpdatedFolio 10 Tf 1 0 0 1 263 32 Tm <{str(r["new_page"]).encode("ascii").hex()}> Tj ET\nQ'
   content=ContentStream(page.get_contents(),w);pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');over=DecodedStreamObject();over.set_data(cmd.encode('ascii'));page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),w._add_object(content),w._add_object(post),w._add_object(over)])
  assert len(w.pages)==r['new_page']
for i in range(33,47):w.add_page(old.pages[i])
assert len(w.pages)==52
out=p/'recetario-familiar-por-personas-con-audios.pdf';w.write(out);print('Creado:',out,'con',len(w.pages),'páginas')
for r in groups['Belén']:
 if 'audio_page' in r:print(r['new_page'],r['title'])
