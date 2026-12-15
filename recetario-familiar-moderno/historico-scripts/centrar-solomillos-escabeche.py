import sys,copy
from pathlib import Path
sys.path.insert(0,'pdf-deps')
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject,NumberObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-ensaladas-juntas.pdf');w=PdfWriter()
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1])
 if n!=102:continue
 res=copy.copy(page['/Resources']);xo=copy.copy(res['/XObject']);res[NameObject('/XObject')]=xo;page[NameObject('/Resources')]=res
 old=xo['/Fm79'].get_object();img=old['/Resources']['/XObject']['/Im47'].get_object();assert int(img['/Width'])==1024 and int(img['/Height'])==1536
 imgref=w._add_object(img.clone(w));xo[NameObject('/SolomillosOriginal')]=imgref
 empty=DecodedStreamObject();empty.set_data(b'');empty.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),NameObject('/BBox'):ArrayObject([NumberObject(0),NumberObject(0),NumberObject(1),NumberObject(1)]),NameObject('/Resources'):DictionaryObject()});xo[NameObject('/Fm79')]=w._add_object(empty)
 # Show the original top-right illustration with its aspect ratio intact.
 iw,ih=1024,1536;x0,yt,x1,yb=520,0,1024,510;fx0=x0/iw;fx1=x1/iw;fy0=1-yb/ih;fy1=1-yt/ih
 bx,by,bw,bh=155,102,230,230;ratio=(x1-x0)/(yb-yt);aw=min(bw,bh*ratio);ah=aw/ratio;x=bx+(bw-aw)/2;y=by+(bh-ah)/2;sx=aw/(fx1-fx0);sy=ah/(fy1-fy0);tx=x-fx0*sx;ty=y-fy0*sy
 cmd=f'q {x:.3f} {y:.3f} {aw:.3f} {ah:.3f} re W n {sx:.3f} 0 0 {sy:.3f} {tx:.3f} {ty:.3f} cm /SolomillosOriginal Do Q'
 pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(cmd.encode('ascii'));oldcontents=page.raw_get('/Contents');oldcontents=list(oldcontents) if isinstance(oldcontents,ArrayObject) else [oldcontents];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*oldcontents,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-solomillos-ilustrados.pdf';w.write(out);print('Creado:',out,len(w.pages),'paginas, imagen en pagina 102')
