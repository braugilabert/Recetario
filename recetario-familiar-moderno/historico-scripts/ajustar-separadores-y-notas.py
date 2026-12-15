import sys,json,re,collections,logging
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DecodedStreamObject
# Reuse the text and embedded-font routines from the preceding edition.
source=Path('recetario-familiar-moderno/codigo/preparar-notas-para-escribir.py').read_text(encoding='utf8')
source=source[:source.index('for n in range(1,len(src.pages)+1):')]
source=source.replace("sys.path.insert(0,'pdf-deps')","sys.path.insert(0,'pdf-deps')")
exec(compile(source,'previous_recipe_builder','exec'))
# Correct a damaged transcription introduced in the previous edition.
replacements[21]=['Sofríe la carne: primero el pollo; el conejo después. Añade el tomate concentrado,','el frito, la cebolla, el tomillo y el agua, y hierve. Sofríe los gazpachos, añade','el caldo y hierve 5 minutos. Pescado: como el arroz y los gazpachos, 5 minutos.']
prompts.update({15:'Respecto a las especias y la cocci?n:',16:'Respecto a las cantidades:',20:'Respecto a la harina, la unidad del agua y la indicaci?n sobre el aceite:',23:'Respecto a las cantidades, los tiempos y cu?ndo a?adir el pescado y la gamba:',25:'Respecto a las cantidades y el l?quido de cocci?n:',26:'Respecto al tipo de pimiento y las cantidades:',27:'Respecto a las cantidades y la temperatura del aceite:',28:'Respecto a las cantidades de verduras y el procedimiento si se usa tomate frito:',40:'Respecto al tiempo de cocci?n y el punto de cuajado:',41:'Respecto a las capas y la cantidad de az?car:',53:'Respecto a la unidad de los garbanzos y los tiempos de cocci?n de las legumbres secas:',57:'Respecto a la preparaci?n previa y la cantidad de caracoles:',58:'Respecto a la cantidad de arroz y los tiempos de cocci?n de las legumbres secas:',63:'Respecto a la cantidad de leche y c?mo repartir el az?car entre las yemas y las claras:',64:'Respecto a cu?ndo a?adir el brandy y las claras, la cantidad de magdalenas y el caramelo:'})
data=json.loads((p/'datos/maqueta-reorganizacion-personal.json').read_text(encoding='utf8'));recipes={r['page'] for r in data['index'] if r['type']=='recipe'}
def text_width(s,size):
 total=0
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=ord('?')
  f=next((ww for ref,ww in fonts if c in ww),fonts[0][1]);total+=f.get(c,500)*size/1000
 return total
def font_width(text,font,tm,cm,size):
 # PDF text is normally encoded in MacRoman in these pages.
 first=int(font.get('/FirstChar',0)) if font else 0; ws=font.get('/Widths',[]) if font else []
 factor=abs(float(tm[0])*float(cm[0]))*size
 width=0
 for ch in text:
  try:c=ch.encode('mac_roman')[0]; ix=c-first; width+=float(ws[ix]) if 0<=ix<len(ws) and ws[ix] else 500
  except Exception:width+=500
 return width*factor/1000
stats={'labels':0,'dividers':0,'prompts':0}; warnings=[]
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1]);cmd=['q'];changed=False
 if n not in recipes:continue
 spans=[];groups=collections.defaultdict(list);separators=[];last=[None]
 def visit(t,cm,tm,font,size):
  x=cm[0]*tm[4]+cm[2]*tm[5]+cm[4];y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5]
  if t.strip() and x<490:
   spans.append((y,x,t,font,tm,cm,size));groups[round(y,1)].append((x,t))
 def operand(op,args,cm,tm):
  if op==b'm' and len(args)==2:last[0]=(float(args[0])*cm[0]+float(args[1])*cm[2]+cm[4],float(args[0])*cm[1]+float(args[1])*cm[3]+cm[5])
  elif op==b'l' and last[0]:
   x=float(args[0])*cm[0]+float(args[1])*cm[2]+cm[4];y=float(args[0])*cm[1]+float(args[1])*cm[3]+cm[5]
   if abs(y-last[0][1])<1 and x-last[0][0]>300:separators.append(y)
 src.pages[n-1].extract_text(visitor_text=visit,visitor_operand_before=operand)
 for y,sp in groups.items():
  joined=''.join(t for x,t in sorted(sp));joined=re.sub(r'\s+',' ',joined)
  if re.search(r'(entrantes|platos\s*principales|postres)\s*·',joined,re.I):
   cmd+=['1 1 1 rg',f'54 {y-5:.2f} 435 17 re f'];stats['labels']+=1;changed=True
  if re.match(r'^\s*(Ingredientes|Preparación)\s*$',joined,re.I):
   if not any(y+11<=line<=y+34 for line in separators):
    yy=y+25;cmd+=['0.54 0.59 0.46 RG','0.55 w',f'58 {yy:.2f} m 482 {yy:.2f} l S'];stats['dividers']+=1;changed=True
 if n==14:
  cmd+=['1 1 1 rg','54 88 440 212 re f','0.80 0.83 0.77 RG','0.4 w']
  for y in range(284,100,-21):cmd.append(f'70 {y} m 460 {y} l S')
  changed=True
 if n in prompts:
  cmd+=['1 1 1 rg','54 56 440 32 re f']
  note_y=[y for y,sp in groups.items() if re.sub(r'\s+','', ''.join(t for x,t in sorted(sp))).lower().startswith('pararevisar:')]
  if note_y:cmd.append(f'54 {min(note_y)-20:.0f} 440 33 re f')
  if n==47:cmd.append('54 88 440 151 re f')
  fd=page['/Resources']['/Font'];size=12
  if n in replacements:
   cmd.append('54 164 440 110 re f' if n==21 else '54 164 440 78 re f')
   top=262 if n==21 else 230
   for i,s in enumerate(replacements[n]):put(fd,cmd,s,58,top-14*i,size)
   bottom=top-(len(replacements[n])-1)*14;end=58+text_width(replacements[n][-1],size)
  else:
   prep=[z for z in spans if 85<z[0]<320 and z[2].strip()!='Preparación' and not z[2].strip().startswith('Para revisar:') and not any(y-20<=z[0]<=y+3 for y in note_y)]
   bottom=min(z[0] for z in prep) if prep else 230
   line=[z for z in prep if abs(z[0]-bottom)<0.6]
   if line:
    end=max(x+font_width(t,font,tm,cm,sz) for y,x,t,font,tm,cm,sz in line)
    z=line[-1];size=abs(float(z[4][0])*float(z[5][0]))*z[6];size= size if 9<=size<=15 else 12
   else:end=58
  prompt=prompts[n].replace('Con respecto','Respecto',1)
  words=prompt.split();x=end+text_width(' ',size) if end>58 else 58;y=bottom
  # Place the text after the existing sentence, wrapping only when necessary.
  current=''
  for word in words:
   candidate=(current+' '+word).strip()
   if x+text_width(candidate,size)>482 and current:
    put(fd,cmd,current,x,y,size);x=58;y-=14;current=word
   elif x+text_width(candidate,size)>482:
    x=58;y-=14;current=word
   else:current=candidate
  if current:put(fd,cmd,current,x,y,size)
  cmd+=['0.80 0.83 0.77 RG','0.4 w']
  for yy in range(int(y-22),75,-21):cmd.append(f'70 {yy} m 460 {yy} l S')
  if y<100:warnings.append((n,'no caben líneas suficientes',y))
  stats['prompts']+=1;changed=True
 if n==111:
  cmd+=['1 1 1 rg','54 56 440 32 re f'];fd=page['/Resources']['/Font'];put(fd,cmd,'Respecto a la unidad del atún y al ingrediente de las rebanadas:',58,299,12);changed=True
 if changed:
  cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));old=page['/Contents'];old=list(old) if isinstance(old,ArrayObject) else [old];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-fichas-revisadas.pdf';w.write(out);print('Creado',out,len(w.pages),stats,'revisar',warnings)
