import json,html,base64
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno'); groups=json.loads((p/'datos'/'orden-por-persona.json').read_text(encoding='utf8')); extra=json.loads((p/'datos'/'recetas-belen-audios.json').read_text(encoding='utf8')); e=html.escape
for entries in groups.values():
 for x in entries:x['source_page']=x['new_page']
for i,r in enumerate(extra):r['audio_page']=i+1
groups['Belén']+=extra;groups['Belén'].sort(key=lambda x:['Entrantes','Platos principales','Postres'].index(x['section']))
number=3
for name,rows in groups.items():
 number+=1
 for r in rows:r['new_page']=number;number+=1
assert number==39
(p/'datos'/'orden-audios-belen.json').write_text(json.dumps(groups,ensure_ascii=False,indent=2),encoding='utf8')
encode=lambda f:base64.b64encode(((p/'maquetacion'/f) if f.endswith('.ttf') else (p/'ilustraciones'/f)).read_bytes()).decode();img=encode('ilustraciones-recetas-belen-audios.png');yayo=encode('ilustracion-patatas-yayo.png')
css='''@page{size:7.5in 9.25in;margin:0}*{box-sizing:border-box}body{margin:0;color:#302922;font-family:"Baskerville Old Face",Georgia,serif}section{width:7.5in;height:9.25in;padding:.55in .8in;position:relative;overflow:hidden;break-after:page}h1{font-size:30pt;line-height:1.04;font-weight:normal;color:#a94a2e;margin:0}h2{font-size:17pt;color:#5d6e41;font-weight:normal;margin:0 0 8px}.meta{font:9pt Arial;color:#68784d;border-bottom:1px solid #899776;margin-top:12px;padding-bottom:12px}.top{display:grid;grid-template-columns:65% 35%;padding-top:12px;min-height:1.95in}.top p{font-size:11pt;line-height:1.18;margin:0}.art{height:1.8in;background-size:200% 200%;background-repeat:no-repeat;print-color-adjust:exact;-webkit-print-color-adjust:exact}.art.yayo{background-size:contain;background-position:center}.prep{border-top:1px solid #bbc1aa;margin-top:12px;padding-top:10px}.prep p{font-size:11.5pt;line-height:1.2;margin:0}.note{font-size:10pt;color:#984f37;font-style:italic}.folio{position:absolute;bottom:.4in;left:0;right:0;text-align:center;color:#a94a2e;font-size:10pt}.index{padding:45pt 58pt}.index h1{font-size:35pt;border-bottom:1pt solid #899776;padding-bottom:7pt}.index h2{font-size:12pt;margin:5pt 0 0}.index li{display:flex;justify-content:space-between;font-size:9.3pt;line-height:1.02}.index ul{padding:0 0 0 10pt;margin:0;list-style:none}'''
index='<section class="index"><h1>Índice</h1>'
for name,rows in groups.items():
 index+=f'<h2>{e(name)}</h2><ul>'
 for r in rows:index+=f'<li><span>{e(r["title"])}</span><span>{r["new_page"]}</span></li>'
 index+='</ul>'
index+='<h2>Mis recetas <span style="float:right">39–51</span></h2></section>'
pages=[index];pos=[0,1,None,2,3]
for i,r in enumerate(extra):
 ing='<br>'.join(e(a) for a in r['ingredients'].splitlines());prep='<br><br>'.join(e(a) for a in r['preparation'].splitlines());num=r['new_page'];j=pos[i];image=yayo if j is None else img;placement='center' if j is None else f'{(j%2)*100}% {(j//2)*100}%'
 pages.append(f'<section><h1>{e(r["title"])}</h1><div class="meta">{e(r["section"].upper())} · {e(r["origin"])}</div><div class="top"><div><h2>Ingredientes</h2><p>{ing}</p></div><div class="art {"yayo" if j is None else ""}" style="background-image:url(data:image/png;base64,{image});background-position:{placement}"></div></div><div class="prep"><h2>Preparación</h2><p>{prep}</p></div><p class="note">Para revisar: {e(r["note"])}</p><div class="folio">{num}</div></section>')
(p/'maquetacion'/'maquetacion-audios-belen.html').write_text('<!doctype html><meta charset="utf-8"><style>'+css+'</style>'+''.join(pages),encoding='utf8')
