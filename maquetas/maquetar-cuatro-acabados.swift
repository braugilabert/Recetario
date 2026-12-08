import AppKit
import PDFKit

struct Recipe: Codable { let titulo: String; let raciones: String; let ingredientes: String; let pasos: String }
let root = URL(fileURLWithPath: "/Users/marmota/Documents/Recetario-previsualizaciones/maquetas")
let recipes = try JSONDecoder().decode([Recipe].self, from: Data(contentsOf: root.appendingPathComponent("recetas.json")))
let vintageFrame = NSImage(contentsOf: root.appendingPathComponent("marco-tradicional.png"))!
let recipeFrame = NSImage(contentsOf: root.appendingPathComponent("papel-tradicional-ilustrado.png"))!
let rosemaryFrame = NSImage(contentsOf: root.appendingPathComponent("papel-romero-y-lavanda.png"))!
let poppyFrame = NSImage(contentsOf: root.appendingPathComponent("papel-amapolas-y-trigo.png"))!
let headers = NSImage(contentsOf: root.appendingPathComponent("cabeceras-tradicionales.png"))!
let artwork = NSImage(contentsOf: root.appendingPathComponent("ilustraciones.png"))!
let width: CGFloat = 540, height: CGFloat = 666
let rust = NSColor(calibratedRed: 0.60, green: 0.23, blue: 0.13, alpha: 1)
let olive = NSColor(calibratedRed: 0.34, green: 0.37, blue: 0.20, alpha: 1)
let ink = NSColor(calibratedRed: 0.20, green: 0.17, blue: 0.14, alpha: 1)
func font(_ name: String, _ size: CGFloat) -> NSFont { NSFont(name: name, size: size) ?? NSFont.systemFont(ofSize: size) }
func label(_ s: String, _ rect: NSRect, _ f: NSFont, _ c: NSColor = ink, align: NSTextAlignment = .left, line: CGFloat = 3) {
 let p = NSMutableParagraphStyle(); p.alignment = align; p.lineSpacing = line
 (s as NSString).draw(in: rect, withAttributes: [.font:f, .foregroundColor:c, .paragraphStyle:p])
}
func rule(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ color: NSColor, _ thickness: CGFloat = 0.6) {
 color.setStroke(); let p=NSBezierPath(); p.lineWidth=thickness; p.move(to:NSPoint(x:x,y:y)); p.line(to:NSPoint(x:x+w,y:y)); p.stroke()
}
final class PageView: NSView {
 let page: Int; let traditional: Bool
 init(_ page: Int, _ traditional: Bool) { self.page=page; self.traditional=traditional; super.init(frame:NSRect(x:0,y:0,width:width,height:height)) }
 required init?(coder: NSCoder) { fatalError() }
 override var isFlipped: Bool { true }
 override func draw(_ dirtyRect: NSRect) {
  NSColor.white.setFill(); bounds.fill()
  if traditional && page >= 2 && page < 12 {
   let frameChoice = (page-2) % 3
   let frame = [vintageFrame,recipeFrame,rosemaryFrame][frameChoice]
   frame.draw(in:bounds,from:.zero,operation:.sourceOver,fraction:0.72,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
   if frameChoice != 0 { drawHeader(page-2,NSRect(x:135,y:20,width:270,height:50)) }
   ornament(page-2)
  } else if traditional {
   let frame = page >= 12 ? [vintageFrame,recipeFrame,rosemaryFrame,poppyFrame][(page-12)%4] : vintageFrame
   frame.draw(in:bounds,from:.zero,operation:.sourceOver,fraction:0.72,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
  }
  if page >= 12 {
   if !traditional { rule(65,75,410,olive.withAlphaComponent(0.6)) }
   label("Mis recetas",NSRect(x:70,y:(traditional && page >= 12 && (page-12)%4 == 3) ? 125 : 95,width:400,height:40),font(traditional ? "Baskerville-SemiBoldItalic" : "Baskerville",26),traditional ? rust : olive)
   label("Nombre:",NSRect(x:70,y:155,width:390,height:25),font("Baskerville-Italic",13),olive)
   rule(135,174,325,olive.withAlphaComponent(0.45),0.5)
   for i in 0..<17 { rule(70,205+CGFloat(i)*21,390,olive.withAlphaComponent(0.3),0.4) }
   if !traditional { rule(65,600,410,olive.withAlphaComponent(0.6)) }
   return
  }
  let titleFont = traditional ? "Baskerville-SemiBoldItalic" : "Baskerville"
  let subFont = traditional ? "Baskerville-SemiBoldItalic" : "Baskerville-SemiBold"
  if page == 0 {
   label("UN RECETARIO PARA COMPARTIR",NSRect(x:55,y:105,width:430,height:24),font("Helvetica",10),olive,align:.center)
   label("Recetas de\nnuestra cocina",NSRect(x:55,y:155,width:430,height:130),font(titleFont,42),rust,align:.center,line:2)
   rule(195,310,150,olive)
   label("Sabores de siempre",NSRect(x:55,y:328,width:430,height:25),font("Baskerville-Italic",17),olive,align:.center)
   drawArt(2, NSRect(x:145,y:380,width:250,height:155))
   label("EDICIÓN DE MUESTRA",NSRect(x:55,y:585,width:430,height:16),font("Helvetica",9),olive,align:.center)
  } else if page == 1 {
   label("Índice",NSRect(x:70,y:62,width:400,height:55),font(titleFont,35),rust)
   rule(70,124,400,olive)
   for (i,r) in recipes.enumerated() {
    let y: CGFloat = 151 + CGFloat(i)*34
    label(r.titulo,NSRect(x:75,y:y,width:350,height:25),font("Baskerville",15),ink)
    label("\(i+3)",NSRect(x:420,y:y,width:40,height:25),font("Baskerville",14),rust,align:.right)
    rule(75,y+25,385,olive.withAlphaComponent(0.23),0.3)
   }
   label("Páginas para nuevas recetas",NSRect(x:75,y:500,width:345,height:25),font("Baskerville-Italic",15),olive)
   label("13–24",NSRect(x:420,y:500,width:40,height:25),font("Baskerville",14),rust,align:.right)
  } else {
   let i=page-2, r=recipes[i]
   label(r.titulo,NSRect(x:55,y:77,width:435,height:40),font(titleFont,r.titulo.count > 20 ? 27 : (traditional ? 31 : 34)),rust)
   label(r.raciones.uppercased(),NSRect(x:57,y:120,width:420,height:18),font("Helvetica",9),olive)
   rule(57,137,426,olive.withAlphaComponent(0.8))
   let leftArt = i % 3 == 1
   let ingredientX: CGFloat = leftArt ? 280 : 57
   let artX: CGFloat = leftArt ? 57 : 292
   let artY: CGFloat = i % 3 == 2 ? 192 : 157
   label("Ingredientes",NSRect(x:ingredientX,y:150,width:205,height:25),font(subFont,18),olive)
   label(r.ingredientes,NSRect(x:ingredientX+1,y:181,width:205,height:160),font("Baskerville",12.5),ink,line:2.0)
   drawArt(i,NSRect(x:artX,y:artY,width:190,height:130))
   rule(57,350,426,olive.withAlphaComponent(0.65))
   label("Preparación",NSRect(x:57,y:365,width:400,height:30),font(subFont,19),olive)
   label(r.pasos,NSRect(x:57,y:402,width:422,height:194),font("Baskerville",12.5),ink,line:3)
   label("\(page+1)",NSRect(x:240,y:615,width:60,height:18),font("Baskerville",10),rust,align:.center)
  }
 }
 func drawHeader(_ index: Int, _ target: NSRect) {
  let sz=headers.size, cw=sz.width/2, ch=sz.height/5
  let source=NSRect(x:CGFloat(index%2)*cw,y:sz.height-CGFloat(index/2+1)*ch,width:cw,height:ch)
  headers.draw(in:target,from:source,operation:.multiply,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
 }
 func ornament(_ i: Int) {
  let colors = [rust, olive, NSColor(calibratedRed:0.52,green:0.38,blue:0.58,alpha:1), NSColor(calibratedRed:0.70,green:0.48,blue:0.22,alpha:1)]
  let c=colors[i % colors.count]; c.withAlphaComponent(0.8).setStroke()
  let branch=NSBezierPath(); branch.lineWidth=0.7; branch.move(to:NSPoint(x:40,y:615)); branch.curve(to:NSPoint(x:95,y:625),controlPoint1:NSPoint(x:55,y:620),controlPoint2:NSPoint(x:70,y:625)); branch.stroke()
  for j in 0..<4 { let x=CGFloat(52+j*10), y=CGFloat(614+j*2); c.withAlphaComponent(0.6).setFill(); NSBezierPath(ovalIn:NSRect(x:x,y:y-4,width:7,height:4)).fill(); NSBezierPath(ovalIn:NSRect(x:x+4,y:y+4,width:7,height:4)).fill() }
 }
 func drawArt(_ index: Int, _ target: NSRect) {
  let sz=artwork.size, cw=sz.width/2, ch=sz.height/5
  let source=NSRect(x:CGFloat(index%2)*cw,y:sz.height-CGFloat(index/2+1)*ch,width:cw,height:ch)
  artwork.draw(in:target,from:source,operation:traditional ? .multiply : .sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
 }
}
for (name, traditional) in [("recetario-tradicional-cuatro-acabados.pdf",true)] {
 let doc=PDFDocument()
 for i in 0..<24 {
  let v=PageView(i,traditional); let data=v.dataWithPDF(inside:v.bounds)
  guard let page=PDFDocument(data:data)?.page(at:0) else { fatalError("page \(i)") }
  doc.insert(page,at:i)
 }
 guard doc.write(to:root.appendingPathComponent(name)) else { fatalError("cannot write") }
 print("\(name): \(doc.pageCount) pages")
}
