from pathlib import Path
import base64
p=Path('/Users/marmota/Documents/Recetario-previsualizaciones/maquetas')
art=base64.b64encode((p/'ilustraciones.png').read_bytes()).decode()
frame=base64.b64encode((p/'marco-tradicional.png').read_bytes()).decode()
for style in ('tradicional','moderno'):
 s=(p/f'recetario-{style}.html').read_text()
 s=s.replace("url('ilustraciones.png')", "url('data:image/png;base64,"+art+"')")
 notes='<section class="page notas"><h1 contenteditable="true">Mis recetas</h1><p contenteditable="true" class="nombre">Nombre: ____________________________________</p><div class="renglones"></div></section>'
 s=s.replace('<section class="page blank" aria-label="Página en blanco para nuevas recetas"></section>',notes)
 s=s.replace('<body class="'+style+'">','<body class="'+style+'"><div class="toolbar"><strong>Recetario editable</strong><span>Haz clic en los textos para modificarlos.</span><button onclick="guardar()">Guardar copia editable</button><button onclick="window.print()">Imprimir / Guardar PDF</button></div>')
 s=s.replace('<h1>', '<h1 contenteditable="true">').replace('<h2>', '<h2 contenteditable="true">').replace('<li>', '<li contenteditable="true">').replace('<div class="meta">','<div class="meta" contenteditable="true">')
 extra='''
<style>
.toolbar{position:sticky;top:0;z-index:100;display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:12px 18px;background:#304038;color:white;font:14px Arial,sans-serif;box-shadow:0 2px 7px #0003}.toolbar button{border:0;border-radius:4px;background:#fff;color:#27382d;padding:9px 12px;cursor:pointer}.toolbar button:hover{background:#ece9da}[contenteditable=true]:hover{outline:1px dashed #a4623f;outline-offset:2px}[contenteditable=true]:focus{outline:2px solid #6f824f;outline-offset:3px}.notas h1{margin:.6in 0 .35in;color:#8e412b}.notas .nombre{font-style:italic;color:#646d3d;margin:0 0 .25in;font-size:14pt}.renglones{height:5.2in;background:repeating-linear-gradient(to bottom,transparent 0,transparent 24px,#aeb597 25px,transparent 26px)}.moderno .notas{border-top:.12in solid #647044}.moderno .notas h1{color:#647044}.tradicional .page:not(.blank){background:#fdf9ef url('data:image/png;base64,FRAME') center/100% 100% no-repeat}.tradicional .page:not(.blank):before{display:none}.tradicional .recipe h1,.tradicional .index h1{margin-top:.32in}.tradicional .notas h1{margin-top:.75in}.tradicional .cover{padding-top:1.45in}@media print{.toolbar{display:none!important}[contenteditable=true]:hover,[contenteditable=true]:focus{outline:none}.page{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
</style>
<script>
function guardar(){document.activeElement.blur();let contenido='<!doctype html>\\n'+document.documentElement.outerHTML;let blob=new Blob([contenido],{type:'text/html;charset=utf-8'});let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='recetario-ESTILO-editado.html';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
</script>'''.replace('FRAME',frame).replace('ESTILO',style)
 s=s.replace('</head>',extra+'</head>')
 (p/f'recetario-{style}-editable.html').write_text(s,encoding='utf8')
 print(style, len(s))
