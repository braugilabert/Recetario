import sys
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
p=Path('recetario-familiar-moderno'); old=PdfReader(p/'recetario-familiar-moderno.pdf'); added=PdfReader(p/'paginas-nuevas.pdf'); assert len(added.pages)==13
w=PdfWriter()
for i in range(18): w.add_page(added.pages[0] if i==2 else old.pages[i])
for i in range(1,10): w.add_page(added.pages[i])
w.add_blank_page(width=540,height=666)
for i in range(18,40):
 page=w.add_page(old.pages[i])
 if i in (21,22,23): page.merge_page(added.pages[10+i-21])
out=p/'recetario-familiar-actualizado.pdf'; w.write(out)
print('Total:',len(w.pages))
for i in range(18,27):
 t=w.pages[i].extract_text() or ''; print(i+1,repr(t[:45]),repr(t[-80:]))
