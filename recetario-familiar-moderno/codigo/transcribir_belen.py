from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
from faster_whisper import WhisperModel
import json
folder=Path('recetario-familiar-moderno/audios de recetas belén'); model=WhisperModel('C:/Users/Usuario/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3/snapshots/edaa852ec7e145841d8ffdb056a99866b5f0a478',device='cuda',compute_type='int8_float16',local_files_only=True)
result={}
for f in sorted(folder.glob('*.ogg')):
 print('Transcribiendo:',f.name,flush=True)
 segments,info=model.transcribe(str(f),language='es',beam_size=5,vad_filter=True)
 result[f.name]=[{'inicio':round(s.start,2),'fin':round(s.end,2),'texto':s.text.strip()} for s in segments]
 print(' '.join(s['texto'] for s in result[f.name]),flush=True)
 Path('recetario-familiar-moderno/datos/transcripciones-belen.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
