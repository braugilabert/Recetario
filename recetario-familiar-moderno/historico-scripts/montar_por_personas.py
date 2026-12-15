import sys,json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,ContentStream
p=Path('recetario-familiar-moderno'); old=PdfReader(p/'recetario-familiar-actualizado-con-postres.pdf'); inserts=PdfReader('portadas-personas-temporal.pdf'); groups=json.loads((p/'datos'/'orden-por-persona.json').read_text(encoding='utf8')); assert len(old.pages)==54 and len(inserts.pages)==5
w=PdfWriter(); w.add_page(old.pages[0]);w.add_page(inserts.pages[0]); hfont=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
# Baskerville from an original recipe page.
fontref=next(ref for ref in old.pages[9]['/Resources']['/Font'].values() if str(ref.get_object().get('/BaseFont','')).endswith('+Baskerville'))
bask=w._add_object(fontref.get_object().clone(w))
for j,(person,recipes) in enumerate(groups.items(),1):
 w.add_page(inserts.pages[j])
 for r in recipes:
  page=w.add_page(old.pages[r['old_page']-1]);assert len(w.pages)==r['new_page']
  fonts=page['/Resources']['/Font'];fonts[NameObject('/EditMeta')]=hfont;fonts[NameObject('/EditFolio')]=hfont
  cmd=['q','1 1 1 rg','245 20 52 24 re f','0.66 0.29 0.18 rg','BT /EditFolio 10 Tf 1 0 0 1 263 32 Tm <'+str(r['new_page']).encode('mac_roman').hex()+'> Tj ET']
  if person=='Belén' or r['title']=='Pelotas Teresa':
   meta=r['section'].upper()+' · '+r['origin']; encoded=meta.encode('cp1252').hex();cmd+=['1 1 1 rg','55 555 430 17 re f','0.41 0.47 0.30 rg',f'BT /EditMeta 9 Tf 1 0 0 1 58 562 Tm <{encoded}> Tj ET']
  cmd+=['Q']; content=ContentStream(page.get_contents(),w); pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q'); overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),w._add_object(content),w._add_object(post),w._add_object(overlay)])
for i in range(40,54):w.add_page(old.pages[i])
assert len(w.pages)==47
out=p/'recetario-familiar-por-personas.pdf';w.write(out);print('Creado:',out,'páginas:',len(w.pages))
print('Verificado: grupos y paginación')
