import sys
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
p=Path('recetario-familiar-moderno'); old=PdfReader(p/'recetario-familiar-actualizado.pdf'); new=PdfReader(p/'paginas-postres.pdf'); assert len(old.pages)==50 and len(new.pages)==5
w=PdfWriter()
for i in range(34): w.add_page(new.pages[0] if i==2 else old.pages[i])
for i in range(1,5): w.add_page(new.pages[i])
for i in range(34,50): w.add_page(old.pages[i])
out=p/'recetario-familiar-actualizado-con-postres.pdf'; w.write(out)
print('Total páginas:',len(w.pages)); print('Índice:',(w.pages[2].extract_text() or '')[-450:]);
for i in range(34,38):
 t=w.pages[i].extract_text() or ''; print('Página',i+1,repr(t[:75]),'fin:',repr(t[-110:])); assert len(t)>150
print('Mis recetas en página 41:',(w.pages[40].extract_text() or '')[:60])
