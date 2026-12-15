import json,html,re,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'datos'
PDF='recetario-familiar-ingredientes-ordenados.pdf'
OUT=ROOT/'borrador-de-textos-editable.html'

def norm(s):
 return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())

def sources():
 names=['recetas-familiares.json','recetas-belen-audios.json','recetas-maribel-cotejadas.json','recetas-teresa-diciembre.json','recetas-carmen-nuevas.json','recetas-cotejadas-parciales.json']
 allrows=[]
 for name in names:
  obj=json.loads((DATA/name).read_text(encoding='utf8'))
  if isinstance(obj,list):
   for item in obj:
    if isinstance(item,dict) and {'title','ingredients','preparation'}<=item.keys():allrows.append((name,item))
 return allrows

def choose(title,group,allrows):
 if norm(title)==norm('Pularda rellena'):
  matches=[(f,x) for f,x in allrows if norm(x['title'])==norm('Pularda rellena de Carmen')]
 elif norm(title)==norm('Cocido con pelotas') and 'carmen' in norm(group):
  matches=[(f,x) for f,x in allrows if norm(x['title'])==norm('Cocido con pelotas de la Vega Baja')]
 else:matches=[(f,x) for f,x in allrows if norm(x['title'])==norm(title)]
 if norm(title)==norm('Migas de pan'):
  desired='teresa' if 'teresa' in norm(group) else 'maribel';matches=[v for v in matches if desired in norm(v[1].get('origin',''))]
 if norm(title)==norm('Crema de coliflor'):
  matches=[v for v in matches if norm(v[1].get('origin',''))=='maribel']
 if not matches:raise ValueError('Sin fuente: '+group+' / '+title)
 return matches[0]

rows=json.loads((DATA/'indice-vigente.json').read_text(encoding='utf8'))['index'];allrows=sources();group='';category='';entries=[]
for row in rows:
 if row['type']=='group':group=row['title']
 elif row['type']=='category':category=row['title']
 elif row['type']=='recipe':
  filename,source=choose(row['title'],group,allrows)
  preparation=source['preparation']
  if preparation.strip().startswith('La receta conservada recoge los ingredientes'):preparation=''
  entries.append({'title':row['title'],'group':group,'category':category,'page':row['page'],'ingredients':source['ingredients'],'preparation':preparation,'note':source.get('note',''),'file':filename})
if not entries:raise ValueError('El ?ndice no contiene recetas')
E=lambda x:html.escape(str(x),quote=True)
parts=[];last_group='';last_category=''
for i,r in enumerate(entries,1):
 if r['group']!=last_group:
  parts.append(f'<h1 class="grupo">{E(r["group"])}</h1>');last_group=r['group'];last_category=''
 if r['category']!=last_category:
  parts.append(f'<h2 class="categoria">{E(r["category"])}</h2>');last_category=r['category']
 note=f'<details class="fuente"><summary>Ver nota antigua de la fuente (puede no aparecer en el PDF)</summary><div contenteditable="true" class="texto">{E(r["note"])}</div></details>' if r['note'] else ''
 parts.append(f'''<article class="receta" data-busqueda="{E(norm(r['title']+' '+r['group']))}"><div class="referencia">Página {r['page']} del PDF · <a target="_blank" href="{E(PDF)}#page={r['page']}">Abrir página original</a> · Fuente: {E(r['file'])}</div><h3 contenteditable="true">{E(r['title'])}</h3><h4>Ingredientes</h4><div class="texto ingredientes" contenteditable="true" spellcheck="true">{E(r['ingredients'])}</div><h4>Preparación</h4><div class="texto preparacion" contenteditable="true" spellcheck="true">{E(r['preparation'])}</div>{note}</article>''')
css='''*{box-sizing:border-box}body{margin:0;background:#f2efe9;color:#302922;font-family:Georgia,"Times New Roman",serif}.barra{position:sticky;top:0;z-index:5;background:#34443a;color:white;padding:13px 22px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;font:14px Arial,sans-serif}.barra button,.barra input{font:14px Arial;padding:9px 12px;border:0;border-radius:4px}.barra button{cursor:pointer;background:#fff;color:#34443a;font-weight:bold}.aviso{max-width:920px;margin:22px auto;background:#fff7dd;border-left:5px solid #ad7525;padding:16px 20px;line-height:1.45}.aviso strong{display:block}main{max-width:920px;margin:20px auto;padding:0 12px}.grupo{color:#596b42;margin:42px 0 14px;font-size:28px}.categoria{color:#596b42;font-size:20px;font-style:italic}.receta{background:white;margin:20px 0;padding:24px 32px;border:1px solid #e6e2d9}.receta h3{font-weight:normal;font-size:27px;color:#a94a2e;margin:13px 0}.receta h4{font-size:17px;color:#5d6e41;border-top:1px solid #b6c0a9;padding-top:12px;margin:18px 0 8px}.texto{white-space:pre-wrap;line-height:1.5;min-height:1.8em}.texto:focus,h3:focus{outline:2px solid #80966a;outline-offset:3px}.referencia,.fuente{font:13px Arial;color:#665f56}.referencia a{color:#436755}.fuente{margin-top:14px}.fuente summary{cursor:pointer}@media print{body{background:white}.barra,.aviso,.referencia,.fuente{display:none!important}.receta{border:0;break-inside:avoid;padding:12px 0}.grupo{break-before:page}.grupo:first-child{break-before:auto}}'''
js='''let cambios=false;document.addEventListener('input',e=>{if(e.target.isContentEditable)cambios=true});window.addEventListener('beforeunload',e=>{if(cambios){e.preventDefault();e.returnValue=''}});function guardar(){document.activeElement.blur();cambios=false;document.querySelectorAll('.receta,.grupo,.categoria').forEach(e=>e.hidden=false);document.querySelector('input[type=search]').value='';const d='<!doctype html>\\n'+document.documentElement.outerHTML;const u=URL.createObjectURL(new Blob([d],{type:'text/html;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='borrador-de-textos-editado.html';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000)}function buscar(v){const q=v.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');document.querySelectorAll('.receta').forEach(e=>e.hidden=q&&!e.dataset.busqueda.includes(q));document.querySelectorAll('.grupo,.categoria').forEach(e=>e.hidden=!!q)}'''
page='<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Borrador editable de textos familiares</title><style>'+css+'</style></head><body><div class="barra"><strong>Borrador editable de textos</strong><input type="search" placeholder="Buscar receta" oninput="buscar(this.value)"><button type="button" onclick="guardar()">Guardar copia editable</button><button type="button" onclick="window.print()">Imprimir borrador</button></div><div class="aviso"><strong>Este documento es un borrador de revisión, no el archivo fuente del PDF final.</strong>Los textos proceden de las fuentes anteriores y pueden no reflejar todas las correcciones posteriores. Compara cada receta con su página del PDF antes de darla por buena. Al imprimir se obtiene un documento de texto: no conserva la portada, las ilustraciones ni la maquetación del recetario.</div><main>'+''.join(parts)+'</main><script>'+js+'</script></body></html>'
OUT.write_text(page,encoding='utf8');print('Creado:',OUT,'recetas:',len(entries))
