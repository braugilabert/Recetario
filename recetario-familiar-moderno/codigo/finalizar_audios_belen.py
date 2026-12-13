import json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno'); f=p/'datos'/'transcripciones-belen.json'; d=json.loads(f.read_text(encoding='utf8')); lines=[]
for name,segments in d.items():
 lines.extend([name,'Transcripción automática; pendiente de revisión auditiva.',''])
 for x in segments:lines.append('[%02d:%02d] %s'%(int(x['inicio']//60),int(x['inicio']%60),x['texto']))
 lines.extend(['',''])
(p/'transcripciones-belen.txt').write_text('\n'.join(lines),encoding='utf8')
f=p/'datos'/'recetas-familiares.json';r=json.loads(f.read_text(encoding='utf8'));n=json.loads((p/'datos'/'recetas-belen-audios.json').read_text(encoding='utf8'))
for x in n:
 if not any(y['title']==x['title'] for y in r):r.append(x)
f.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
