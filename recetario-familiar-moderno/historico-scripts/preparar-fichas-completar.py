import sys,json,re,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DecodedStreamObject,ContentStream,TextStringObject,ByteStringObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-almansa-autoras.pdf');data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));recipes={r['page'] for r in data['index'] if r['type']=='recipe'};assert len(recipes)==109
line_pages={14:[237,216,195,174,153,132,111],45:[235,214,193,172,151,130,109,88],47:[205,184,163,142,121,100],111:[235,214,193,172,151,130,109],135:[235,214,193,172,151,130,109,88]}
category=re.compile(r'^\s*(entrantes|platos principales|postres)\b',re.I)
w=PdfWriter();masked=0;ann_removed=0
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1])
 if n not in recipes:continue
 positions=[]
 def visitor(t,cm,tm,font,size):
  x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4];y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5]
  if category.match(t) and x<180 and 280<y<620:positions.append(round(y,2))
 src.pages[n-1].extract_text(visitor_text=visitor)
 # Strip metadata text blocks where the original encoding is directly readable.
 stream=ContentStream(page.get_contents(),w);ops=[];block=[];inside=False
 for args,op in stream.operations:
  if op==b'BT':inside=True;block=[(args,op)];continue
  if inside:
   block.append((args,op))
   if op==b'ET':
    chunks=[]
    for a,o in block:
     if o==b'Tj':chunks.extend(str(x) for x in a if isinstance(x,(TextStringObject,ByteStringObject)))
     elif o==b'TJ':chunks.extend(str(x) for x in a[0] if isinstance(x,(TextStringObject,ByteStringObject)))
    raw=''.join(chunks).strip()
    if not category.match(raw):ops.extend(block)
    inside=False
  else:ops.append((args,op))
 stream.operations=ops;page.replace_contents(stream)
 if page.get('/Annots'):
  keep=ArrayObject()
  for ref in page['/Annots']:
   obj=ref.get_object();content=str(obj.get('/Contents',''))
   if str(obj.get('/Subtype'))=='/FreeText' and category.match(content):ann_removed+=1
   else:keep.append(ref)
  page[NameObject('/Annots')]=keep
 # Cover any remaining metadata encoded as fragmented text or pre-existing visual overlays.
 cmd=['q','1 1 1 rg']
 for y in sorted(set(positions)):
  cmd.append(f'54 {y-3.5:.2f} 435 16 re f');masked+=1
 if n in line_pages:
  cmd.extend(['0.80 0.83 0.77 RG','0.4 w'])
  for y in line_pages[n]:cmd.append(f'70 {y} m 460 {y} l S')
 cmd.append('Q');orig=ContentStream(page.get_contents(),w);pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),w._add_object(orig),w._add_object(post),w._add_object(overlay)])
assert len(w.pages)==154
out=p/'recetario-familiar-fichas-para-completar.pdf';w.write(out);print('Creado:',out,'páginas:',len(w.pages),'etiquetas ocultadas:',masked,'anotaciones retiradas:',ann_removed,'páginas con líneas:',sorted(line_pages))
