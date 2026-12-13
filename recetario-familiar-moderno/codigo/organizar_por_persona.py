import json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno'); data=json.loads((p/'datos'/'recetas-familiares.json').read_text(encoding='utf-8')); groups={'Belén':[],'Teresa':[],'Tía Maruja':[],'Tía Gracia':[]}
for recipe in data:
 r=recipe.copy(); origin=r['origin']; origin=origin.replace('mamá','Belén').replace('Mamá','Belén').replace('Mi suegra','Teresa'); r['origin']=origin
 group='Belén' if 'Belén' in origin else 'Teresa' if 'Teresa' in origin else 'Tía Maruja' if 'Maruja' in origin else 'Tía Gracia' if 'Gracia' in origin else None
 if group is None: raise ValueError(origin)
 groups[group].append(r)
for v in groups.values():v.sort(key=lambda x:['Entrantes','Platos principales','Postres'].index(x['section']))
(p/'datos'/'recetas-organizadas-por-persona.json').write_text(json.dumps(groups,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for k,v in groups.items():print(k,len(v))
