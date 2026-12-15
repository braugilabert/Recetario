import json
from pathlib import Path
p=Path(__file__).resolve().parent.parent
recipes=json.loads((p/'datos'/'recetas-familiares.json').read_text(encoding='utf8'))
pages=[{'kind':'cover'},{'kind':'blank'},{'kind':'index'}]
for section in ['Entrantes','Platos principales','Postres','Mis recetas']:
 while (len(pages)+1)%2 != 0: pages.append({'kind':'blank'})
 pages.append({'kind':'blank'})
 assert (len(pages)+1)%2 == 1
 pages.append({'kind':'section','title':section})
 if section=='Mis recetas':
  pages.extend({'kind':'notes'} for _ in range(12))
 else:
  pages.extend({'kind':'recipe','index':i} for i,r in enumerate(recipes) if r['section']==section)
if len(pages)%2: pages.append({'kind':'blank'})
(p/'datos'/'paginacion.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
for i,x in enumerate(pages,1):
 if x['kind'] in ('index','section'): print(i,x)
print(len(pages),'páginas')
