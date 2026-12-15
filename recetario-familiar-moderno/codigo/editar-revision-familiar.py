import fitz,json,re,math
from pathlib import Path
R=Path('recetario-familiar-moderno');src=fitz.open(R/'recetario-familiar-textos-revisados.pdf');d=fitz.open(R/'recetario-familiar-textos-revisados.pdf');font='/System/Library/Fonts/Supplemental/Baskerville.ttc';bold='/System/Library/Fonts/Supplemental/Georgia Bold.ttf';rust=(.66,.29,.18);olive=(.36,.43,.25)
def box(p,r):p.draw_rect(fitz.Rect(r),color=None,fill=(1,1,1),overlay=True)
def write(p,rect,s,size=12,color=(0,0,0),b=False):
 p.insert_font(fontname='bf' if b else 'rf',fontfile=bold if b else font);q=p.insert_textbox(fitz.Rect(rect),s,fontname='bf' if b else 'rf',fontsize=size,color=color,lineheight=1.15)
 if q<0:raise ValueError(('texto no cabe',s[:60],q))
def line(p,y):p.draw_line((58,y),(482,y),color=(.54,.59,.46),width=.55)
def crop(p,rect):return p.get_pixmap(matrix=fitz.Matrix(4,4),clip=fitz.Rect(rect),alpha=False).tobytes('png')
def insert(p,rect,img):p.insert_image(fitz.Rect(rect),stream=img,keep_proportion=True)
def blank(n):
 d.delete_page(n-1);d.new_page(pno=n-1,width=540,height=666)
def footer(p,n):write(p,(260,622,290,644),str(n),10,rust)
def clean_prompt(n):
 p=d[n-1];hits=p.search_for('Respecto a')
 if not hits:return False
 h=hits[-1]
 if len(hits)>1 and h.x0<80 and h.width<15 and 0<h.y0-hits[-2].y0<20:h=hits[-2]
 if not 290<h.y0<575:return False
 box(p,(h.x0,h.y0-1,486,h.y1+1));box(p,(55,h.y1,486,615));return True
nums=[13,14,16,17,18,23,24,25,26,28,30,31,32,33,36,37,38,39,40,41,43,48,50,58,60,61,62,63,80,81,82,84,92,93,96,97,98,100,103,104,108,109,112,116,117,118,119,121,125]
miss=[]
for n in nums:
 if not clean_prompt(n):miss.append(n)
# Remove deleted recipes, preserving the existing page references and parity.
for n in [19,20,29,122]:blank(n)
# The egg croquettes open the book.
p=d[10];box(p,p.rect);p.show_pdf_page(p.rect,src,12);clean_prompt(11);box(p,(250,620,290,646));footer(p,11)
# Two compact recipe pairs with individual illustrations.
def two(p,recipes,n):
 box(p,p.rect)
 for idx,(title,ingredients,prep,img) in enumerate(recipes):
  y=25+idx*300;write(p,(55,y,485,y+32),title,21,rust);line(p,y+40);write(p,(58,y+49,300,y+70),'Ingredientes',13,olive,True)
  write(p,(58,y+72,315,y+161),ingredients,10.5);insert(p,(320,y+48,482,y+160),img)
  if prep:write(p,(58,y+167,300,y+187),'Preparación',13,olive,True);write(p,(58,y+189,485,y+269),prep,10.8)
 footer(p,n)
bac=crop(src[10],(286,170,482,306));car=crop(src[11],(55,170,255,306))
two(d[11],[('Croquetas de bacalao','Pan duro a remojo en agua\nBacalao desalado\n1 huevo crudo\nUn poco de perejil picado\n1 cucharada sopera de harina\nPimienta y nuez moscada\nPan rallado para freírlas','',bac),('Croquetas de carne','Resto de carne de cocido\nPan duro mojado en agua\nPan rallado\nHarina, en su caso\nAjo y perejil\nHuevo','Cortar todo muy pequeño y mezclar con el pan. Poner el huevo, las especias y el pan rallado.',car)],12)
blank(13)
a=crop(src[14],(285,170,482,310));b=crop(src[21],(285,170,482,310))
two(d[14],[('Libro de ternera','1 libro de ternera abierto y sin nervios\nPimienta y sal\nZumo de limón\n2 lonchas gruesas de jamón serrano\nHilo para atarlo\nAceite','Poner al principio del libro el jamón entreverado, sal, pimienta y zumo de limón. Enrollarlo, atarlo y ponerlo en la cazuela con aceite, dando vueltas a la carne. El tiempo varía en función del peso: para 2 kg, unas 2 horas.',a),('Redondo de ternera','1 redondo con 3 incisiones\nBeicon muy fino\nCebollas\n1 tomate\nZanahorias','Introducir el beicon en los agujeros, atar el redondo y sofreír con la cebolla ya sofrita. Añadir el tomate y las zanahorias. Cocer ¾ de hora. Dejar enfriar y filetear. Pasar la salsa por el chino.',b)],15)
blank(22)
# Gachamiga: rewrite the changed ingredients and the whole preparation.
p=d[16];box(p,(270,165,483,290));write(p,(274,170,482,290),'3 ajos sin pelar\n110 ml de aceite\n200 g de harina\n0,6 de agua\nSalchichas o beicon',12)
box(p,(56,369,484,615));write(p,(58,371,482,465),'Freír las salchichas o el beicon en el aceite y apartar. Añadir los ajos y la harina y cocinar unos 2 minutos a fuego suave. Cuando esté bien dorada, añadir poco a poco el agua. Cuando el aceite sobresalga y las orillas estén hechas, dar vueltas como una tortilla. Aproximadamente 1 hora.',12)
# Clear only the bracketed notes in the specified ingredient lists.
for n,terms in {18:['[cantidad ilegible]','[confirmar]'],40:['[cantidad por confirmar]'],48:['[confirmar]'],58:['[cantidad por confirmar]']}.items():
 p=d[n-1]
 for term in terms:
  hits=p.search_for(term)
  if not hits:hits=p.search_for(term.replace('fi','ﬁ'))
  for h in hits:
   if h.y0<350:box(p,h)
# Remove uncertain fragments from the buñuelos preparation.
p=d[31];box(p,(55,369,485,615));write(p,(58,371,482,485),'La masa también sirve para profiteroles. Verter el agua en un cazo, añadir 2 cortezas de limón y la mantequilla. Dejar que se funda e infusione la cáscara; retirarla. Añadir la harina mezclada con la levadura e integrar, con el calor residual, los huevos uno a uno y poco a poco. Freír en abundante aceite caliente; se dan la vuelta solos cuando estén dorados.',12)
# Rollos de vino has no written preparation.
box(d[43],(55,420,485,615))
# Cocido de pelotas: remove red source text in the footer.
box(d[68],(55,580,485,615))
# Place ajoblanco in Mis recetas and leave its preparation empty.
blank(77);p=d[100];p.show_pdf_page(p.rect,src,76);box(p,(55,420,485,615));box(p,(250,620,290,646));footer(p,101)
# Increase and move existing images without degrading the drawn originals.
for n,region,dest in [(57,(330,105,483,245),(145,375,395,560)),(59,(310,105,483,245),(145,375,395,560))]:
 p=d[n-1];img=crop(src[n-1],region);box(p,region);insert(p,dest,img)
# Shortened family section names.
for n,title in [(10,'Recetas de Mamá'),(35,'Recetas de Almansa'),(46,'Recetas de Teresa'),(67,'Recetas de Carmen'),(72,'Familia Verdú')]:
 p=d[n-1];box(p,(80,170,490,230));write(p,(85,175,485,235),title,30,rust)
# Rebuild the index from the current authoritative list.
meta=json.loads((R/'datos/indice-vigente.json').read_text());rows=meta['index'];omit={'Arroz con pollo','Arroz con pescado','Potaje de garbanzos y acelgas','Tocino fresco con limón','Ajoblanco con melón'}
rows=[x for x in rows if x.get('title') not in omit]
for x in rows:
 if x['type']=='group':x['title']=re.sub(r'\s*\([^)]*\)','',x['title'])
 if x.get('title')=='Croquetas de huevo duro':x['page']=11
 if x.get('title') in ['Croquetas de bacalao','Croquetas de carne']:x['page']=12
 if x.get('title')=='Redondo de ternera':x['page']=15
# reorder egg croquettes before the other two
start=next(i for i,x in enumerate(rows) if x.get('title')=='Croquetas de bacalao');egg=next(x for x in rows if x.get('title')=='Croquetas de huevo duro');rows.remove(egg);rows.insert(start,egg)
start=next(i for i,x in enumerate(rows) if x.get('title')=='Libro de ternera');red=next(x for x in rows if x.get('title')=='Redondo de ternera');rows.remove(red);rows.insert(start+1,red)
start=next(i for i,x in enumerate(rows) if x.get('title')=='Mis recetas');start=next(i for i in range(start+1,len(rows)) if rows[i]['type']=='category');rows.insert(start+1,{'type':'recipe','title':'Ajoblanco con melón','page':101})
for n in range(3,10):
 blank(n);p=d[n-1];write(p,(58,28,480,77),'Índice' if n==3 else 'Índice · continuación',30,rust);line(p,77)
 for j,row in enumerate(rows[(n-3)*22:(n-2)*22]):
  y=90+j*23;kind=row['type'];x=60 if kind=='group' else 70 if kind=='category' else 80;title=row['title'];write(p,(x,y,435,y+22),title,11 if kind=='recipe' else 12,olive if kind!='recipe' else (0,0,0),kind!='recipe')
  if row.get('page'):write(p,(455,y,487,y+22),str(row['page']),11,rust)
if len(rows)>154:raise ValueError('Índice demasiado largo')
meta['index']=rows;meta['pdf']='recetario-familiar-revision-familiar.pdf'
out=R/meta['pdf'];d.save(out,garbage=4,deflate=True);(R/'datos/indice-revision-familiar.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print('PDF',len(d),'páginas; entradas índice',len(rows),'notas sin localizar',miss)
