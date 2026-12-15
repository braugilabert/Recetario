import sys,json,re,logging,textwrap
from pathlib import Path
sys.path.insert(0,'pdf-deps');logging.getLogger('pypdf').setLevel(logging.ERROR)
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DecodedStreamObject,DictionaryObject
p=Path('recetario-familiar-moderno');src=PdfReader(p/'recetario-familiar-fichas-para-completar.pdf');w=PdfWriter()
# Texto solicitado para completar las dudas que figuraban en las notas editoriales.
prompts={17:'Con respecto a las cantidades y la preparación del caldo y del jamón:',19:'Con respecto a las cantidades, la cocción del arroz y los garbanzos:',21:'Con respecto a las cantidades, el orden de la carne, los ajos, el laurel y el pescado:',22:'Con respecto a las cantidades y los pasos que faltan:',29:'Con respecto a la clara del huevo y cuándo se cuece:',31:'Con respecto a las cantidades y cuándo añadir la coliflor:',32:'Con respecto a cuándo añadir la zanahoria:',33:'Con respecto a las cantidades y cuándo añadir las especias:',34:'Con respecto a cuándo añadir las patatas y el tiempo de cocción:',35:'Con respecto al final de la fritura y cuándo añadir la sal:',36:'Con respecto a la cantidad de aceite y el formado de las galletas:',39:'Con respecto a las cantidades y el tiempo y la temperatura del horno:',42:'Con respecto a los ajustes de la Thermomix:',43:'Con respecto a la cantidad de cava:',44:'Con respecto a la temperatura y el tiempo de horneado:',46:'Con respecto a las cantidades de aceite y harina:',47:'Con respecto a la harina, el amasado y el tiempo y la temperatura:',51:'Con respecto al blanco, las cantidades y los pasos que faltan:',66:'Con respecto al uso del azúcar del preparado:',80:'Con respecto a las preparaciones de Maribel y Manolo:',83:'Con respecto a la proporción de caldo y cuándo añadir el blanco y la morcilla:',84:'Con respecto al final y cuándo añadir el vino, el tomate y los guisantes:',85:'Con respecto a los tiempos y la temperatura de cocción:',86:'Con respecto a la cantidad de azúcar:',87:'Con respecto a la cantidad de nata y la equivalencia de harina:',95:'Con respecto a cuándo añadir la mayonesa:',96:'Con respecto a la temperatura y el resto de la preparación:',100:'Con respecto a la cantidad de levadura prensada:',101:'Con respecto a cómo incorporar el salmón, la cebolla y el huevo cocido:',102:'Con respecto al tiempo de reposo y la temperatura y duración del horneado:',104:'Con respecto a la cantidad y cuándo añadir el zumo de naranja:',107:'Con respecto a cuándo añadir de nuevo la cebolla y las cantidades de líquido:',108:'Con respecto a la cantidad de pimentón y el último paso:',112:'Con respecto al resto de la preparación:',113:'Con respecto al montaje, el horneado y los blanquitos:',116:'Con respecto al tiempo, la temperatura y el uso de la cebolla y el vino:',118:'Con respecto al ingrediente opcional y cuándo añadir las cocochas y los opcionales:',120:'Con respecto a cuándo añadir el tomate y los tiempos:',121:'Con respecto a las cantidades de arroz y caldo y el tiempo de cocción:',122:'Con respecto a las cantidades del relleno y si el pavo va tapado:',123:'Con respecto a los pasos que faltan y el tiempo y la temperatura:',125:'Con respecto a cuándo añadir el azafrán y el tiempo:',126:'Con respecto al tiempo de maceración y cómo cocinarlo:',129:'Con respecto a cuándo añadir las fresas:',132:'Con respecto a las unidades de las cantidades:',133:'Con respecto a la última indicación de triturado:',136:'Con respecto a la cantidad de azúcar y cómo usar la nata opcional:'}
# Párrafos que mencionaban la nota: se conserva su contenido culinario.
replacements={21:['Sofr?e la carne: primero el pollo; el conejo despu?s. A?ade el tomate concentrado,','el frito, la cebolla, el tomillo y el agua, y hierve. Sofr?e los gazpachos, a?ade','el caldo y hierve 5 minutos. Pescado: como el arroz y los gazpachos, 5 minutos.'],17:['Pon aceite en la cazuela y pasa los menudillos, excepto el hígado. Cuando suelten','la grasa, incorpora el hígado y el agua, junto con cúrcuma o azafrán y sal.','Sirve con huevo cocido muy picado y pan tostado.'],42:['Pon los ingredientes en la Thermomix y amasa, añadiendo los huevos batidos uno a uno','hasta obtener una masa homogénea. Fríe en abundante aceite; usa manga pastelera.'],47:['Precalienta el horno y baja después la temperatura.'],80:['Loreto: prepara el alioli y bátelo con el tomate, el melón y la miga de pan.'],83:['Fríe el pollo y las longanizas y reserva el embutido. Sofríe el tomate y reserva una parte.','Añade los garbanzos y el caldo con colorante; deja hervir un poco la carne. Sofríe el','arroz con el tomate reservado e incorpóralo al caldo hirviendo. Cocina 10 minutos. Bate','los huevos con canela y ralladura de limón, viértelos cuando empiece a verse el arroz','y hornea unos 7 minutos a 180–200 °C. Añade clavo al arroz.'],101:['Bate las claras, añade las yemas y vuelve a batir. Pica las hojas de espinaca y mézclalas','con los huevos. Reparte en una bandeja sobre papel de horno untado con mantequilla y','hornea unos 10 minutos a 180 °C, hasta cuajar. Separa del papel, enrolla y deja enfriar.','Unta con queso.'],108:['Maja sal, pimienta, ajos, comino, orégano, clavos y pimentón. Añade el vinagre, el vino','y el laurel. Impregna la carne, tapa y deja macerar 6 horas. Escúrrela y fríela en aceite','no muy caliente hasta cocinarla por dentro. Pon al fuego el aceite sobrante con el majado.'],123:['Pasa por la sartén el rape y la merluza. Cuece al baño María.']}
# Collect embedded original Baskerville fonts with MacRoman glyph widths.
fonts=[]
for pg in src.pages:
 for ref in pg.get('/Resources',{}).get('/Font',{}).values():
  f=ref.get_object();name=str(f.get('/BaseFont',''))
  if name.endswith('+Baskerville') and str(f.get('/Encoding'))=='/MacRomanEncoding':
   first=int(f.get('/FirstChar',0)); widths={first+i:float(x) for i,x in enumerate(f.get('/Widths',[])) if x};fonts.append((ref,widths))
assert fonts
print('fuentes',len(fonts))
def put(fd,cmd,s,x,y,size=12):
 parts=[]
 for ch in s:
  try:c=ch.encode('mac_roman')[0]
  except UnicodeEncodeError:c=ord('?')
  f=next(((r,ww) for r,ww in fonts if c in ww),None)
  if not f: c=ord('?');f=fonts[0]
  ref,ww=f;key='Fnew'+str(ref.idnum)
  if NameObject('/'+key) not in fd:fd[NameObject('/'+key)]=w._add_object(ref.get_object().clone(w))
  parts.append((key,c))
 cmd.extend(['0.19 0.16 0.13 rg','BT',f'1 0 0 1 {x} {y} Tm']);last=''
 for key,c in parts:
  if key!=last:cmd.append(f'/{key} {size} Tf');last=key
  cmd.append(f'<{c:02X}> Tj')
 cmd.append('ET')
for n in range(1,len(src.pages)+1):
 page=w.add_page(src.pages[n-1]);cmd=['q']; changed=False
 if n==14:
  cmd+=['1 1 1 rg','54 88 440 212 re f','0.80 0.83 0.77 RG','0.4 w']
  for y in range(284,100,-21):cmd.append(f'70 {y} m 460 {y} l S')
  changed=True
 if n in prompts:
  spans=[]
  def visit(t,cm,tm,font,size):
   y=cm[1]*tm[4]+cm[3]*tm[5]+cm[5]
   if t.strip() and 85<y<320:spans.append((y,t.strip()))
  src.pages[n-1].extract_text(visitor_text=visit)
  # Remove legacy note and, where needed, old ruled lines and paragraph.
  cmd+=['1 1 1 rg','54 56 440 32 re f']
  note_y=[y for y,t in spans if t.startswith('Para revisar:')]
  if note_y:cmd.append(f'54 {min(note_y)-5:.0f} 440 18 re f')
  if n==47:cmd.append('54 88 440 151 re f')
  if n in replacements:
   cmd.append('54 164 440 110 re f' if n==21 else '54 164 440 78 re f');bottom=(262 if n==21 else 230)-(len(replacements[n])-1)*14
  else:
   prep=[y for y,t in spans if t!='Preparación' and not t.startswith('Para revisar:')]
   bottom=min(prep) if prep else 230
  fd=page['/Resources']['/Font']
  for i,s in enumerate(replacements.get(n,[])):put(fd,cmd,s,58,(262 if n==21 else 230)-14*i)
  prompt_y=bottom-25
  prompt=prompts[n]
  lines=textwrap.wrap(prompt,width=72,break_long_words=False,break_on_hyphens=False)
  for i,s in enumerate(lines):put(fd,cmd,s,58,prompt_y-14*i,11.5)
  first=prompt_y-14*(len(lines)-1)-20
  cmd+=['0.80 0.83 0.77 RG','0.4 w']
  for y in range(int(first),75,-21):cmd.append(f'70 {y} m 460 {y} l S')
  changed=True
 if n==111:
  cmd+=['1 1 1 rg','54 56 440 32 re f'];fd=page['/Resources']['/Font'];put(fd,cmd,'Con respecto a la unidad del atún y al ingrediente de las rebanadas:',58,299,11.5);changed=True
 if changed:
  cmd.append('Q');pre=DecodedStreamObject();pre.set_data(b'q');post=DecodedStreamObject();post.set_data(b'Q');overlay=DecodedStreamObject();overlay.set_data(('\n'.join(cmd)).encode('ascii'));old=page['/Contents']; old=list(old) if isinstance(old,ArrayObject) else [old];page[NameObject('/Contents')]=ArrayObject([w._add_object(pre),*old,w._add_object(post),w._add_object(overlay)])
out=p/'recetario-familiar-preparaciones-para-completar.pdf';w.write(out);print('Creado',out,len(w.pages),'páginas; notas adaptadas',len(prompts))
