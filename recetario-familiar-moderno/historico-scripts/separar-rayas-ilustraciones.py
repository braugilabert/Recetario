import sys,json,collections,logging,unicodedata
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,DecodedStreamObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-bizcocho-higos.pdf');data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));recipes=collections.Counter(x['page']-3 for x in data['index'] if x['type']=='recipe');paired={n for n,c in recipes.items() if c>1};assert len(paired)==10
w=PdfWriter();families={'regular':[],'bold':[]};seen=set()
for page in src.pages:
 for ref in page.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont','')).split('+')[-1]
  if name not in ('Baskerville','Baskerville-SemiBold') or str(f.get('/Encoding'))!='/MacRomanEncoding' or ref.idnum in seen:continue
  seen.add(ref.idnum);first=int(f.get('/FirstChar',0));widths={i+first:float(a) for i,a in enumerate(f.get('/Widths',[])) if a and first+i<256};families['bold' if name.endswith('SemiBold') else 'regular'].append((ref,widths))
fallback=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject('/WinAnsiEncoding')}))
def put(fd,cmd,text,x,y,size,style):
 parts=[]
 for ch in text.rstrip('\r\n').replace('\ufb01','fi').replace('\ufb02','fl'):
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=None
  choices=families['bold']+families['regular'] if style=='bold' else families['regular'];f=next((v for v in choices if c in v[1]),None)
  if f is None:
   try:c=ch.encode('cp1252')[0]
   except UnicodeEncodeError:c=ord('?')
   key='MoveFallback';fd[NameObject('/'+key)]=fallback
  else:
   key='MoveFont'+str(f[0].idnum)
   if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(f[0].get_object().clone(w))
  parts.append((key,c))
 color='0.36 0.43 0.25' if style=='bold' else '0.19 0.16 0.13';cmd.extend([color+' rg','BT',f'1 0 0 1 {x:.2f} {y:.2f} Tm']);curr=''
 for key,c in parts:
  if key!=curr:cmd.append(f'/{key} {size:.2f} Tf');curr=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
single_bottom={94:'/Fm59',95:'/Fm61',103:'/Fm79',125:'/Fm107'};single_top={106:'/Fm78',111:'/Fm85',127:'/Fm106'}
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1])
 if n not in paired and n not in single_bottom and n not in single_top:continue
 spans=[]
 def visitor(t,cm,tm,font,size):
  x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4];y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5];sz=abs(tm[0]*cm[0])*size
  if t.strip() and 40<x<490 and ((385<y<480) or (n in paired and 90<y<180)):
   name=str(font.get('/BaseFont','')) if font else '';spans.append((x,y,sz,t,'bold' if 'SemiBold' in name else 'regular'))
 src.pages[n-1].extract_text(visitor_text=visitor)
 fd=page['/Resources']['/Font'];cmd=['q','1 1 1 rg']
 if n in single_bottom or n in single_top:
  is_bottom=n in single_bottom;name=single_bottom[n] if is_bottom else single_top[n];rule=473 if is_bottom else 493;newrule=455 if is_bottom else 475;upper=460 if is_bottom else 480
  cmd += [f'56 {rule-1} 428 2.5 re f',f'54 385 440 {upper-385+1} re f']
  if not is_bottom:cmd+=['56 353 428 2.5 re f','56 300 428 2.5 re f','56 192 428 2.5 re f']
  cmd+=['q']+(['1 0 0 1 0 280 cm'] if is_bottom else [])+[f'{name} Do','Q','0.54 0.59 0.46 RG','0.55 w',f'58 {newrule} m 482 {newrule} l S']
  spans=[v for v in spans if 385<v[1]<upper]
 else:
  forms=[]
  for name,ref in page['/Resources'].get('/XObject',{}).items():
   obj=ref.get_object();bbox=obj.get('/BBox')
   if obj.get('/Subtype')=='/Form' and bbox and float(bbox[0])>=320 and 140<=float(bbox[2])-float(bbox[0])<=160:forms.append((name,float(bbox[1])))
  assert len(forms)==2,(n,forms);forms.sort(key=lambda z:z[1],reverse=True)
  cmd+=['56 353 428 2.5 re f','56 492 428 2.5 re f','56 192 428 2.5 re f','54 385 440 96 re f','54 90 440 91 re f']
  if n==27:cmd+=['56 481 428 2.5 re f','56 181 428 2.5 re f']
  for name,_ in forms:cmd+=['q',f'{name} Do','Q']
  cmd+=['0.54 0.59 0.46 RG','0.55 w','58 475 m 482 475 l S','58 175 m 482 175 l S']
 for x,y,size,t,style in spans:put(fd,cmd,t,x,y-12,size,style)
 cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));old=page.raw_get('/Contents');old=list(old) if isinstance(old,ArrayObject) else [old];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-ilustraciones-sin-rayas.pdf';w.write(out);print('Creado:',out,len(w.pages),'paginas; 10 paginas dobles y 7 individuales revisadas')
