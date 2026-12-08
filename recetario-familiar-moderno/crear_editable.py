import json,html,base64
from pathlib import Path
p=Path('/Users/marmota/Documents/Recetario-previsualizaciones/recetario-familiar-moderno');r=json.loads((p/'recetas-familiares.json').read_text());e=html.escape
specs=json.loads((p/'paginacion.json').read_text(encoding='utf8'))
images=[base64.b64encode((p/f).read_bytes()).decode() for f in ('ilustraciones-entrantes-y-principales.png','ilustraciones-principales-y-postres.png')]
def art(i):
 return f'<div class="art sheet{i//8}" style="background-position:{100*(i%2)}% {round(100*((i%8)//2)/3,4)}%" aria-label="Ilustración de ingredientes"></div>'
pages=['<section class="page cover"><p class="kicker">RECETAS Y RECUERDOS</p><h1 contenteditable="true">Recetas de<br>nuestra familia</h1><p class="tagline" contenteditable="true">Platos que nos acompañan</p>'+art(5)+'<p class="kicker">EDICIÓN DE TRABAJO</p></section>']
index='<section class="page index"><h1>Índice</h1>'
for sec in ['Entrantes','Platos principales','Postres']:
 index+=f'<h2>{sec}</h2><ul>'
 for i,x in enumerate(r):
  if x['section']==sec:
   number=next(j+1 for j,v in enumerate(specs) if v.get('kind')=='recipe' and v.get('index')==i)
   index+=f'<li><span>{e(x["title"])}</span><span>{number}</span></li>'
 index+='</ul>'
notes_start=next(j+1 for j,v in enumerate(specs) if v.get('kind')=='section' and v.get('title')=='Mis recetas')
notes_end=max(j+1 for j,v in enumerate(specs) if v.get('kind')=='notes')
index+=f'<p>Mis recetas <span class="right">{notes_start}–{notes_end}</span></p></section>'
cover=pages[0]; pages=[]
for position,spec in enumerate(specs,1):
 if spec['kind']=='cover': pages.append(cover); continue
 if spec['kind']=='blank': pages.append('<section class="page blank" aria-label="Página en blanco"></section>'); continue
 if spec['kind']=='index': pages.append(index); continue
 if spec['kind']=='section':
  name=spec['title']; image_index={'Entrantes':0,'Platos principales':5,'Postres':12,'Mis recetas':14}[name]
  phrase='Para seguir escribiendo nuestra historia' if name=='Mis recetas' else 'Sabores para compartir'
  pages.append(f'<section class="page chapter"><p class="kicker">RECETAS DE NUESTRA FAMILIA</p><h1>{e(name)}</h1><p class="tagline">{e(phrase)}</p>'+art(image_index)+'</section>'); continue
 if spec['kind']=='notes':
  pages.append('<section class="page notes"><h1>Mis recetas</h1><p>Nombre: ____________________________________</p><div class="lines"></div></section>'); continue
 i=spec['index']; x=r[i]
 ingredients='<br>'.join(e(a) for a in x['ingredients'].splitlines())
 prep='<br><br>'.join(e(a) for a in x['preparation'].splitlines())
 note=f'<p class="note" contenteditable="true">Para revisar: {e(x["note"])}</p>' if x['note'] else ''
 pages.append(f'<section class="page recipe layout-{i%3}"><h1 contenteditable="true">{e(x["title"])}</h1><p class="meta" contenteditable="true">{e(x["section"])} · {e(x["origin"])}</p><div class="top"><div class="ingredients"><h2>Ingredientes</h2><p contenteditable="true">{ingredients}</p></div>{art(i)}</div><div class="preparation"><h2>Preparación</h2><p contenteditable="true">{prep}</p></div>{note}<span class="folio">{position}</span></section>')
css='''@page{size:7.5in 9.25in;margin:0}*{box-sizing:border-box}body{margin:0;background:#e6e2d9;color:#302922;font-family:Baskerville,Georgia,serif}.page{width:7.5in;height:9.25in;position:relative;overflow:hidden;padding:.6in .8in;background:#fff;margin:18px auto;break-after:page;page-break-after:always}.page:last-child{break-after:auto}.toolbar{position:sticky;top:0;z-index:10;display:flex;align-items:center;gap:12px;flex-wrap:wrap;background:#34443a;color:white;padding:12px;font:14px Arial,sans-serif}.toolbar button{border:0;border-radius:4px;padding:8px 12px;cursor:pointer}[contenteditable=true]:hover{outline:1px dashed #bb8b6a}[contenteditable=true]:focus{outline:2px solid #718050}h1{font-size:30pt;line-height:1.04;font-weight:normal;color:#a94a2e;margin:0}h2{font-size:17pt;color:#5d6e41;margin:0 0 9px;font-weight:normal}.blank{background:white}.chapter{padding:1.6in 1.2in}.chapter h1{font-size:39pt;margin:.55in 0 .45in}.chapter .art{width:3.8in;height:2.3in;margin:.45in auto}.cover{padding:1.5in 1.3in}.cover h1{font-size:42pt;margin:.4in 0}.cover .art{width:4in;height:2.1in;margin:.4in 0}.kicker,.meta{font:9pt Arial,sans-serif;letter-spacing:.04em;color:#68784d}.tagline{border-top:1px solid #899776;padding-top:20px;font-style:italic;font-size:16pt;color:#67784d}.index h1{padding-bottom:14px;border-bottom:1px solid #899776}.index h2{margin:14px 0 4px;font-size:14pt}.index ul{list-style:none;padding:0 0 0 12px;margin:0}.index li{display:flex;justify-content:space-between;font-size:12pt;line-height:1.23}.index p{font-style:italic;color:#68784d}.right{float:right}.meta{margin:10px 0 0;padding-bottom:14px;border-bottom:1px solid #899776}.top{display:grid;grid-template-columns:52% 48%;min-height:2.65in;padding-top:14px}.ingredients p{font-size:11.5pt;line-height:1.18;margin:0}.art{background-repeat:no-repeat;background-size:200% 400%;width:100%;height:1.8in;margin-top:12px}.sheet0{background-image:url('data:image/png;base64,IMG0')}.sheet1{background-image:url('data:image/png;base64,IMG1')}.layout-1 .ingredients{order:2}.layout-1 .art{order:1}.layout-2 .art{margin-top:32px}.preparation{border-top:1px solid #bbc1aa;padding-top:12px}.preparation p{font-size:11.8pt;line-height:1.25;margin:0}.note{font-size:10pt;line-height:1.2;color:#984f37;font-style:italic;border-top:1px solid #e0c3b4;padding-top:7px}.folio{position:absolute;bottom:.4in;left:0;right:0;text-align:center;color:#a94a2e;font-size:10pt}.notes h1{font-size:27pt;color:#617249}.notes p{font-style:italic;color:#617249;margin:.4in 0 .25in}.notes .lines{height:5.2in;background:repeating-linear-gradient(to bottom,transparent 0,transparent 24px,#b6c0a9 25px,transparent 26px)}@media print{body{background:white}.page{margin:0}.toolbar{display:none!important}.art,.notes .lines{print-color-adjust:exact;-webkit-print-color-adjust:exact}}'''.replace('IMG0',images[0]).replace('IMG1',images[1])
script='''<script>function guardar(){document.activeElement.blur();const d='<!doctype html>\\n'+document.documentElement.outerHTML;const u=URL.createObjectURL(new Blob([d],{type:'text/html;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='recetario-familiar-moderno-editado.html';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000)}</script>'''
content='<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Recetario familiar moderno</title><style>'+css+'</style>'+script+'</head><body><div class="toolbar"><strong>Recetario editable</strong><span>Haz clic en los textos para modificarlos.</span><button onclick="guardar()">Guardar copia editable</button><button onclick="window.print()">Imprimir / Guardar PDF</button></div>'+''.join(pages)+'</body></html>'
(p/'recetario-familiar-moderno-editable.html').write_text(content,encoding='utf8')
print('HTML:',len(pages),'páginas')
