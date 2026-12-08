from pathlib import Path
import base64,re
p=Path('/Users/marmota/Documents/Recetario-previsualizaciones/maquetas')
s=(p/'maquetar-v2.swift').read_text()
s=s.replace('let artwork = NSImage', 'let headers = NSImage(contentsOf: root.appendingPathComponent("cabeceras-tradicionales.png"))!\nlet artwork = NSImage')
s=s.replace('  if traditional {\n   vintageFrame.draw', '  if traditional && page >= 2 && page < 12 {\n   NSColor(calibratedRed:0.994,green:0.983,blue:0.955,alpha:1).setFill(); bounds.fill()\n   rust.withAlphaComponent(0.55).setStroke(); let border=NSBezierPath(rect:NSRect(x:25,y:25,width:490,height:616)); border.lineWidth=0.75; border.stroke()\n   drawHeader(page-2,NSRect(x:135,y:20,width:270,height:50))\n   ornament(page-2)\n  } else if traditional {\n   vintageFrame.draw')
s=s.replace('   label("Ingredientes",NSRect(x:57,y:150,width:205,height:25),font(subFont,18),olive)\n   label(r.ingredientes,NSRect(x:58,y:181,width:237,height:160),font("Baskerville",12.5),ink,line:2.0)\n   drawArt(i,NSRect(x:292,y:157,width:190,height:130))', '''   let leftArt = i % 3 == 1
   let ingredientX: CGFloat = leftArt ? 280 : 57
   let artX: CGFloat = leftArt ? 57 : 292
   let artY: CGFloat = i % 3 == 2 ? 192 : 157
   label("Ingredientes",NSRect(x:ingredientX,y:150,width:205,height:25),font(subFont,18),olive)
   label(r.ingredientes,NSRect(x:ingredientX+1,y:181,width:205,height:160),font("Baskerville",12.5),ink,line:2.0)
   drawArt(i,NSRect(x:artX,y:artY,width:190,height:130))''')
s=s.replace(' func drawArt(_ index: Int, _ target: NSRect) {', ''' func drawHeader(_ index: Int, _ target: NSRect) {
  let sz=headers.size, cw=sz.width/2, ch=sz.height/5
  let source=NSRect(x:CGFloat(index%2)*cw,y:sz.height-CGFloat(index/2+1)*ch,width:cw,height:ch)
  headers.draw(in:target,from:source,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
 }
 func ornament(_ i: Int) {
  let colors = [rust, olive, NSColor(calibratedRed:0.52,green:0.38,blue:0.58,alpha:1), NSColor(calibratedRed:0.70,green:0.48,blue:0.22,alpha:1)]
  let c=colors[i % colors.count]; c.withAlphaComponent(0.8).setStroke()
  let branch=NSBezierPath(); branch.lineWidth=0.7; branch.move(to:NSPoint(x:40,y:615)); branch.curve(to:NSPoint(x:95,y:625),controlPoint1:NSPoint(x:55,y:620),controlPoint2:NSPoint(x:70,y:625)); branch.stroke()
  for j in 0..<4 { let x=CGFloat(52+j*10), y=CGFloat(614+j*2); c.withAlphaComponent(0.6).setFill(); NSBezierPath(ovalIn:NSRect(x:x,y:y-4,width:7,height:4)).fill(); NSBezierPath(ovalIn:NSRect(x:x+4,y:y+4,width:7,height:4)).fill() }
 }
 func drawArt(_ index: Int, _ target: NSRect) {''')
s=s.replace('"recetario-tradicional-v2.pdf"','"recetario-tradicional-v3.pdf"').replace('"recetario-moderno-v2.pdf"','"recetario-moderno-v3.pdf"')
(p/'maquetar-v3.swift').write_text(s)
headers=base64.b64encode((p/'cabeceras-tradicionales.png').read_bytes()).decode()
for style in ('tradicional','moderno'):
 text=(p/f'recetario-{style}-editable.html').read_text()
 matches=list(re.finditer(r'<section class="page recipe">',text))
 for i,m in reversed(list(enumerate(matches))):
  tag='<section class="page recipe layout-'+str(i%3)+'">'
  if style=='tradicional': tag+='<div class="cabecera" style="background-position:'+str(100*(i%2))+'% '+str(25*(i//2))+'%"></div>'
  text=text[:m.start()]+tag+text[m.end():]
 extra='''<style>.recipe.layout-1 .top>div:first-child{order:2}.recipe.layout-1 .top .art{order:1;margin-left:-3px}.recipe.layout-2 .top .art{margin-top:44px}.moderno .recipe h1{font-size:32pt;color:#ae4c2b}.moderno .recipe .meta{border-color:#b56b4b}.moderno .recipe h2{font-size:18pt;color:#727a46}.tradicional .recipe{background:#fdf9ef!important}.tradicional .recipe:before{display:block!important;border:1px solid #b46b4e!important;outline:1px solid #e1cdb6;outline-offset:-5px}.tradicional .recipe .cabecera{height:.75in;width:3.6in;margin:-.45in auto .03in;background-image:url("data:image/png;base64,HEADERS");background-size:200% 500%;background-repeat:no-repeat}.tradicional .recipe h1{margin-top:0!important}.tradicional .recipe .top{height:2.8in}.tradicional .recipe h1{font-size:27pt}@media print{.tradicional .recipe{print-color-adjust:exact;-webkit-print-color-adjust:exact}}</style>'''.replace('HEADERS',headers)
 text=text.replace('</head>',extra+'</head>')
 text=text.replace(f'recetario-{style}-editado.html',f'recetario-{style}-v3-editado.html')
 (p/f'recetario-{style}-v3-editable.html').write_text(text)
 print(style, len(matches))
