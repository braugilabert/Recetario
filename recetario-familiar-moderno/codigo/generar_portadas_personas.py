import json,html
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno'); groups=json.loads((p/'datos'/'recetas-organizadas-por-persona.json').read_text(encoding='utf8')); e=html.escape
pages={'Croquetas de bacalao':6,'Croquetas de carne':7,'Libro de ternera':10,'Arroz con pie y oreja':11,'Gachamiga':12,'Gazpachos manchegos':13,'Arroz con pollo':14,'Arroz con pescado':15,'Arroz tonto':16,'Redondo de ternera':17,'Pelotas Teresa':18,'Cocido con pelotas':19,'Potaje de calabaza':20,'Caldo colorado con bacalao':21,'Cordero al horno':22,'Migas de pan':23,'Arroz con conejo y caracoles':24,'Arroz de vigilia':25,'Arroz al horno':26,'Michirones (habas hervidas)':27,'Flan de huevo':32,'Buñuelos de viento':33,'Pudin de manzanas':34,'Sopada':35,'Plato ligero':36,'Suflé':37,'Pan de higo':38}
assert sum(map(len,groups.values()))==27
positions={};number=3
for name,recipes in groups.items():
 positions[name]=number;number+=1
 for recipe in recipes:recipe['new_page']=number;recipe['old_page']=pages[recipe['title']];number+=1
assert number==34
(p/'datos'/'orden-por-persona.json').write_text(json.dumps(groups,ensure_ascii=False,indent=2),encoding='utf8')
css='''@page{size:7.5in 9.25in;margin:0}*{box-sizing:border-box}body{margin:0;color:#302922;font-family:"Baskerville Old Face",Georgia,serif}section{width:7.5in;height:9.25in;padding:45pt 58pt;position:relative;overflow:hidden;break-after:page}h1{font-size:35pt;color:#a94a2e;font-weight:normal;margin:0}h2{font-size:14pt;color:#5d6e41;font-weight:normal;margin:6pt 0 0}.index h1{border-bottom:1pt solid #899776;padding-bottom:8pt}.index ul{padding:0 0 0 10pt;margin:0;list-style:none}.index li{display:flex;justify-content:space-between;font-size:10.1pt;line-height:1.04}.cover{padding:118pt 85pt}.cover h1{font-size:40pt;margin:48pt 0 22pt}.kicker{font:10pt Arial;color:#68784d;letter-spacing:.04em}.tag{border-top:1pt solid #899776;padding-top:16pt;font-style:italic;font-size:16pt;color:#67784d}.photo{margin:36pt auto 0;width:235pt;height:200pt;border:1pt solid #bbc1aa;display:flex;align-items:center;justify-content:center;color:#8a947e;font:italic 13pt Georgia;text-align:center}'''
index='<section class="index"><h1>Índice</h1>'
for name,recipes in groups.items():
 index+=f'<h2>{e(name)}</h2><ul>'
 for r in recipes:index+=f'<li><span>{e(r["title"])}</span><span>{r["new_page"]}</span></li>'
 index+='</ul>'
index+='<h2>Mis recetas <span style="float:right">34–46</span></h2></section>'
covers=[]
for name in groups:
 covers.append(f'<section class="cover"><div class="kicker">RECETAS DE NUESTRA FAMILIA</div><h1>{e(name)}</h1><div class="tag">Sabores para compartir</div><div class="photo">Espacio para la fotografía</div></section>')
(p/'maquetacion'/'portadas-por-persona.html').write_text('<!doctype html><meta charset="utf-8"><style>'+css+'</style>'+index+''.join(covers),encoding='utf8')
