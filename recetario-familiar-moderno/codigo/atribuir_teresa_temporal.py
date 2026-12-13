import json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno/datos/recetas-familiares.json'); r=json.loads(p.read_text(encoding='utf8')); titles={'Sopada','Plato ligero','Suflé','Pan de higo'}
for x in r:
 if x['title'] in titles: x['origin']='Teresa'
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for x in r:
 if x['title'] in titles or x['title'] in {'Arroz con conejo y caracoles','Arroz de vigilia','Arroz al horno','Michirones (habas hervidas)','Cocido con pelotas','Potaje de calabaza','Caldo colorado con bacalao','Cordero al horno','Migas de pan'}: print(x['title'],x['origin'])
