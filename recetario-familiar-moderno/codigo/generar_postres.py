import json,html,base64
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno'); r=json.loads((p/'datos'/'recetas-familiares.json').read_text(encoding='utf8')); e=html.escape; new=r[-4:]; assert [x['title'] for x in new]==['Sopada','Plato ligero','Suflé','Pan de higo']
enc=lambda f:base64.b64encode(((p/'maquetacion'/f) if f.endswith('.ttf') else (p/'ilustraciones'/f)).read_bytes()).decode(); fonts=enc('baskerville-original.ttf'); bold=enc('baskerville-semibold-original.ttf'); img=enc('ilustraciones-postres-nuevos.png')
css='''@font-face{font-family:book;src:url(data:font/ttf;base64,FONT)}@font-face{font-family:bookbold;src:url(data:font/ttf;base64,BOLD)}@page{size:7.5in 9.25in;margin:0}*{box-sizing:border-box}body{margin:0;color:#302922;font-family:book,"Baskerville Old Face",serif}section{width:7.5in;height:9.25in;overflow:hidden;padding:.55in .8in;position:relative;break-after:page}h1{font-size:30pt;line-height:1.04;font-weight:normal;color:#a94a2e;margin:0}h2{font:17pt bookbold,serif;color:#5d6e41;margin:0 0 8px}.meta{font:9pt Arial;color:#68784d;border-bottom:1px solid #899776;margin-top:12px;padding-bottom:12px}.top{display:grid;grid-template-columns:65% 35%;padding-top:12px;min-height:1.95in}.top p{font-size:11pt;line-height:1.18;margin:0}.art{height:1.8in;background-size:200% 200%;background-repeat:no-repeat;print-color-adjust:exact;-webkit-print-color-adjust:exact}.prep{border-top:1px solid #bbc1aa;margin-top:12px;padding-top:10px}.prep p{font-size:11.5pt;line-height:1.2;margin:0}.note{font-size:10pt;color:#984f37;font-style:italic}.folio{position:absolute;bottom:.4in;left:0;right:0;text-align:center;color:#a94a2e;font-size:10pt}.index h1{border-bottom:1px solid #899776;padding-bottom:8px}.index h2{font-size:13pt;margin:6px 0 1px}.index li{display:flex;justify-content:space-between;font-size:10pt;line-height:1.05}.index ul{padding:0 0 0 10px;margin:0;list-style:none}'''.replace('FONT',fonts).replace('BOLD',bold)
index='<section class="index"><h1>Índice</h1>'
for sec in ['Entrantes','Platos principales','Postres']:
 index+=f'<h2>{sec}</h2><ul>'
 for i,x in enumerate(r):
  if x['section']!=sec:continue
  num=i+6 if i<2 else (i+8 if i<20 else i+12)
  index+=f'<li><span>{e(x["title"])}</span><span>{num}</span></li>'
 index+='</ul>'
index+='<h2>Mis recetas <span style="float:right">41–53</span></h2></section>'
pages=[index]
for i,x in enumerate(new):
 ing='<br>'.join(e(a) for a in x['ingredients'].splitlines()); prep='<br><br>'.join(e(a) for a in x['preparation'].splitlines()); note=e(x['note']);
 pages.append(f'<section><h1>{e(x["title"])}</h1><div class="meta">POSTRES · {e(x["origin"])}</div><div class="top"><div><h2>Ingredientes</h2><p>{ing}</p></div><div class="art" style="background-image:url(data:image/png;base64,{img});background-position:{(i%2)*100}% {(i//2)*100}%"></div></div><div class="prep"><h2>Preparación</h2><p>{prep}</p></div><p class="note">{("Para revisar: "+note) if note else ""}</p><div class="folio">{35+i}</div></section>')
(p/'maquetacion'/'maquetacion-postres.html').write_text('<!doctype html><meta charset="utf-8"><style>'+css+'</style>'+''.join(pages),encoding='utf8')
