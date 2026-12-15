import sys,re
from pathlib import Path
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-fichas-de-encarna.pdf');w=PdfWriter()
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1])
 if n!=83:continue
 pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(b'q 1 1 1 rg 175 169 313 16 re f 54 68 440 99 re f Q');old=page.raw_get('/Contents');old=list(old) if isinstance(old,ArrayObject) else [old];new=[];removed=[0]
 def clean(m):
  codes=re.findall(rb'<([0-9a-fA-F]{2})>\s*Tj',m.group(0));text=bytes(int(c,16) for c in codes).decode('mac_roman')
  if text.startswith('Respecto a la cantidad de az'):removed[0]+=1;return b''
  return m.group(0)
 for ref in old:
  raw=ref.get_object().get_data();updated=re.sub(rb'BT\s.*?\sET',clean,raw,flags=re.S)
  if updated!=raw:obj=DecodedStreamObject();obj.set_data(updated);new.append(w._add_object(obj))
  else:new.append(ref)
 assert removed[0]==1,removed
 page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*new,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-bizcocho-higos.pdf';w.write(out);print('Creado:',out,len(w.pages),'paginas')
