import json,html,re,base64,math
from pathlib import Path
p=Path('recetario-familiar-moderno');rec=json.loads((p/'datos/recetas-teresa-diciembre.json').read_text(encoding='utf8'));lines=[x.strip() for x in Path('indice_original_temporal.txt').read_text(encoding='utf8').splitlines() if x.strip() and not x.startswith('Índice')];rows=[]
for line in lines:
 m=re.match(r'^(.*) (\d+)$',line)
 if m:
  n=int(m.group(2));n+=int(n>=52)+int(n>=62)+int(n>=67);line=m.group(1)+' '+str(n)
 rows.append(line)
 if line.startswith('Recetas de Teresa (Manolo) '):rows.extend(['Entrantes','Empanada de tomate 52'])
 if line.startswith('Michirones (habas hervidas) '):rows.append('Estofado de pulpo 63')
 if line.startswith('Pastel de Teresa Zaplana '):rows.append('Tarta de galletas y chocolate 69')
assert math.ceil(len(rows)/20)==9,(len(rows),math.ceil(len(rows)/20))
img=base64.b64encode((p/'ilustraciones/ilustraciones-teresa-pulpo-empanada-tarta.png').read_bytes()).decode();e=html.escape
css='''@page{size:7.5in 9.25in;margin:0}*{box-sizing:border-box}body{margin:0;color:#302922;font-family:"Baskerville Old Face",Georgia,serif}section{width:7.5in;height:9.25in;padding:.55in .8in;position:relative;overflow:hidden;break-after:page}h1{font-size:30pt;line-height:1.04;font-weight:normal;color:#a94a2e;margin:0}h2{font-size:17pt;color:#5d6e41;font-weight:normal;margin:0 0 8px}.meta{font:9pt Arial;color:#68784d;border-bottom:1px solid #899776;margin-top:12px;padding-bottom:12px}.top{display:grid;grid-template-columns:65% 35%;padding-top:12px;min-height:1.95in}.top p{font-size:10.7pt;line-height:1.15;margin:0}.art{height:1.8in;background-size:200% 200%;background-repeat:no-repeat;print-color-adjust:exact;-webkit-print-color-adjust:exact}.prep{border-top:1px solid #bbc1aa;margin-top:12px;padding-top:10px}.prep p{font-size:11.2pt;line-height:1.18;margin:0}.note{font-size:10pt;color:#984f37;font-style:italic}.folio{position:absolute;bottom:.4in;left:0;right:0;text-align:center;color:#a94a2e;font-size:10pt}.index h1{font-size:30pt;border-bottom:1px solid #899776;padding-bottom:8pt;margin-bottom:12pt}.row{display:flex;justify-content:space-between;font-size:13pt;line-height:1.33}.group{color:#5d6e41}.category{color:#5d6e41;font-size:12pt}'''
pages=[]
for i in range(9):
 h='<section class="index"><h1>'+('Índice' if i==0 else 'Índice · continuación')+'</h1>'
 for line in rows[i*20:(i+1)*20]:
  m=re.match(r'^(.*) (\d+)$',line)
  if m: h+=f'<div class="row"><span>{e(m.group(1))}</span><span>{m.group(2)}</span></div>'
  else:h+=f'<div class="row category">{e(line)}</div>'
 pages.append(h+'</section>')
for i,x in enumerate(rec):
 ing='<br>'.join(e(a) for a in x['ingredients'].splitlines());prep='<br><br>'.join(e(a) for a in x['preparation'].splitlines());j=[1,0,2][i];n=[52,63,69][i]
 pages.append(f'<section><h1>{e(x["title"])}</h1><div class="meta">{e(x["section"].upper())} · {e(x["origin"])}</div><div class="top"><div><h2>Ingredientes</h2><p>{ing}</p></div><div class="art" style="background-image:url(data:image/png;base64,{img});background-position:{(j%2)*100}% {(j//2)*100}%"></div></div><div class="prep"><h2>Preparación</h2><p>{prep}</p></div><p class="note">Para revisar: {e(x["note"])}</p><div class="folio">{n}</div></section>')
(p/'maquetacion/teresa-diciembre.html').write_text('<!doctype html><meta charset="utf-8"><style>'+css+'</style>'+''.join(pages),encoding='utf8')
