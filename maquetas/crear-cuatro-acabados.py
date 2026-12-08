from pathlib import Path
import base64,re
p=Path('/Users/marmota/Documents/Recetario-previsualizaciones/maquetas')
s=(p/'maquetar-tradicional-retocado.swift').read_text()
s=s.replace('let headers = NSImage', '''let rosemaryFrame = NSImage(contentsOf: root.appendingPathComponent("papel-romero-y-lavanda.png"))!
let poppyFrame = NSImage(contentsOf: root.appendingPathComponent("papel-amapolas-y-trigo.png"))!
let headers = NSImage''')
s=s.replace('   recipeFrame.draw(in:bounds,from:.zero,operation:.sourceOver,fraction:0.72,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])\n   drawHeader(page-2,NSRect(x:135,y:20,width:270,height:50))', '''   let frameChoice = (page-2) % 3
   let frame = [vintageFrame,recipeFrame,rosemaryFrame][frameChoice]
   frame.draw(in:bounds,from:.zero,operation:.sourceOver,fraction:0.72,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
   if frameChoice != 0 { drawHeader(page-2,NSRect(x:135,y:20,width:270,height:50)) }''')
s=s.replace('  } else if traditional {\n   vintageFrame.draw(in:bounds,from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])\n  }', '''  } else if traditional {
   let frame = page >= 12 ? [vintageFrame,recipeFrame,rosemaryFrame,poppyFrame][(page-12)%4] : vintageFrame
   frame.draw(in:bounds,from:.zero,operation:.sourceOver,fraction:0.72,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
  }''')
s=s.replace('   label("Mis recetas",NSRect(x:70,y:95,width:400,height:40)', '   label("Mis recetas",NSRect(x:70,y:(traditional && page >= 12 && (page-12)%4 == 3) ? 125 : 95,width:400,height:40)')
s=s.replace('"recetario-tradicional-v3-retocado.pdf"','"recetario-tradicional-cuatro-acabados.pdf"')
(p/'maquetar-cuatro-acabados.swift').write_text(s)
t=(p/'recetario-tradicional-v3-retocado-editable.html').read_text()
for i,m in reversed(list(enumerate(re.finditer(r'<section class="page recipe layout-[012]">',t)))):
 tag=m.group().replace('layout-',f'finish-{i%3} layout-'); t=t[:m.start()]+tag+t[m.end():]
for i,m in reversed(list(enumerate(re.finditer(r'<section class="page notas">',t)))):
 tag=m.group().replace('page notas',f'page notas finish-{i%4}'); t=t[:m.start()]+tag+t[m.end():]
files=['marco-tradicional.png','papel-tradicional-ilustrado.png','papel-romero-y-lavanda.png','papel-amapolas-y-trigo.png']
css='<style>'
for i,f in enumerate(files):
 data=base64.b64encode((p/f).read_bytes()).decode()
 css+=f'.tradicional .page.finish-{i}'+'{background:linear-gradient(rgba(255,255,255,.28),rgba(255,255,255,.28)),url("data:image/png;base64,'+data+'") center/100% 100% no-repeat!important}'
css+='''.tradicional .page[class*="finish-"]:before{display:none!important}.tradicional .recipe.finish-0 .cabecera{visibility:hidden}.tradicional .notas.finish-3 h1{margin-top:1.1in}@media print{.tradicional .page[class*="finish-"]{print-color-adjust:exact;-webkit-print-color-adjust:exact}}</style>'''
t=t.replace('</head>',css+'</head>').replace('recetario-tradicional-retocado-editado.html','recetario-tradicional-cuatro-acabados-editado.html')
(p/'recetario-tradicional-cuatro-acabados-editable.html').write_text(t)
