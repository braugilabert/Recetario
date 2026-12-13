import AppKit
import PDFKit
struct Recipe: Codable { let section: String; let title: String; let origin: String; let ingredients: String; let preparation: String; let note: String }
let root=URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent()
let recipes=try JSONDecoder().decode([Recipe].self,from:Data(contentsOf:root.appendingPathComponent("datos/recetas-familiares.json")))
struct PageSpec: Codable { let kind: String; let title: String?; let index: Int? }
let pages=try JSONDecoder().decode([PageSpec].self,from:Data(contentsOf:root.appendingPathComponent("datos/paginacion.json")))
let sheets=["ilustraciones-entrantes-y-principales.png","ilustraciones-principales-y-postres.png"].map{NSImage(contentsOf:root.appendingPathComponent("ilustraciones").appendingPathComponent($0))!}
let rust=NSColor(calibratedRed:0.66,green:0.27,blue:0.16,alpha:1)
let olive=NSColor(calibratedRed:0.35,green:0.40,blue:0.24,alpha:1)
let ink=NSColor(calibratedRed:0.18,green:0.16,blue:0.14,alpha:1)
func f(_ name:String,_ size:CGFloat)->NSFont { NSFont(name:name,size:size) ?? .systemFont(ofSize:size) }
func attrs(_ font:NSFont,_ color:NSColor,_ gap:CGFloat=2)->[NSAttributedString.Key:Any] { let p=NSMutableParagraphStyle();p.lineSpacing=gap; return [.font:font,.foregroundColor:color,.paragraphStyle:p] }
func text(_ s:String,_ rect:NSRect,_ font:NSFont,_ color:NSColor=ink,_ gap:CGFloat=2) { (s as NSString).draw(in:rect,withAttributes:attrs(font,color,gap)) }
func measured(_ s:String,_ width:CGFloat,_ font:NSFont,_ gap:CGFloat=2)->CGFloat { ceil((s as NSString).boundingRect(with:NSSize(width:width,height:2000),options:[.usesLineFragmentOrigin,.usesFontLeading],attributes:attrs(font,ink,gap)).height) }
func line(_ x:CGFloat,_ y:CGFloat,_ width:CGFloat,_ color:NSColor=olive,_ thickness:CGFloat=0.5) { color.setStroke();let p=NSBezierPath();p.lineWidth=thickness;p.move(to:NSPoint(x:x,y:y));p.line(to:NSPoint(x:x+width,y:y));p.stroke() }
final class Page:NSView {
 let n:Int
 init(_ n:Int){self.n=n;super.init(frame:NSRect(x:0,y:0,width:540,height:666))}
 required init?(coder:NSCoder){fatalError()}
 override var isFlipped:Bool { true }
 func art(_ i:Int,_ r:NSRect) {
  let img=sheets[i/8], j=i%8, sz=img.size, cw=sz.width/2, ch=sz.height/4
  let source=NSRect(x:CGFloat(j%2)*cw,y:sz.height-CGFloat(j/2+1)*ch,width:cw,height:ch)
  img.draw(in:r,from:source,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])
 }
 override func draw(_ dirtyRect:NSRect) {
  NSColor.white.setFill();bounds.fill()
  let spec=pages[n]
  if spec.kind == "blank" { return }
  if spec.kind == "cover" {
   text("RECETAS Y RECUERDOS",NSRect(x:95,y:110,width:350,height:18),f("Helvetica",10),olive)
   text("Recetas de\nnuestra familia",NSRect(x:92,y:155,width:390,height:130),f("Baskerville",43),rust)
   line(95,308,175)
   text("Platos que nos acompañan",NSRect(x:95,y:327,width:360,height:25),f("Baskerville-Italic",17),olive)
   art(5,NSRect(x:125,y:385,width:290,height:155))
   text("EDICIÓN DE TRABAJO",NSRect(x:95,y:594,width:300,height:18),f("Helvetica",9),olive)
  } else if spec.kind == "index" {
   text("Índice",NSRect(x:58,y:49,width:420,height:48),f("Baskerville",35),rust)
   line(60,102,420)
   var y:CGFloat=118
   for section in ["Entrantes","Platos principales","Postres"] {
    text(section,NSRect(x:62,y:y,width:400,height:20),f("Baskerville-SemiBold",15),olive);y += 23
    for (i,r) in recipes.enumerated() where r.section==section {
     text(r.title,NSRect(x:73,y:y,width:365,height:18),f("Baskerville",12.5))
     let recipePage=pages.firstIndex(where: { $0.kind == "recipe" && $0.index == i })! + 1
     text("\(recipePage)",NSRect(x:453,y:y,width:30,height:18),f("Baskerville",12),rust)
     y += 21
    }
    y += 8
   }
   line(62,y+2,420,olive.withAlphaComponent(0.35))
   text("Mis recetas",NSRect(x:62,y:y+14,width:300,height:18),f("Baskerville-Italic",13),olive)
   let start=pages.firstIndex(where: { $0.kind == "section" && $0.title == "Mis recetas" })! + 1
   let end=pages.lastIndex(where: { $0.kind == "notes" })! + 1
   text("\(start)–\(end)",NSRect(x:440,y:y+14,width:45,height:18),f("Baskerville",12),rust)
  } else if spec.kind == "section" {
   let title=spec.title!
   let index: Int = title == "Entrantes" ? 0 : title == "Platos principales" ? 5 : title == "Postres" ? 12 : 14
   text("RECETAS DE NUESTRA FAMILIA",NSRect(x:85,y:118,width:400,height:20),f("Helvetica",10),olive)
   let titleSize: CGFloat = title == "Platos principales" ? 34 : 43
   text(title,NSRect(x:85,y:175,width:400,height:70),f("Baskerville",titleSize),rust)
   line(85,270,160)
   let phrase = title == "Mis recetas" ? "Para seguir escribiendo nuestra historia" : "Sabores para compartir"
   text(phrase,NSRect(x:85,y:290,width:385,height:28),f("Baskerville-Italic",16),olive)
   art(index,NSRect(x:125,y:355,width:290,height:180))
  } else if spec.kind == "recipe" {
   let i=spec.index!, r=recipes[i], reversed=i%3==1
   let titleSize:CGFloat=r.title.count>21 ? 27:31
   text(r.title,NSRect(x:56,y:48,width:430,height:43),f("Baskerville",titleSize),rust)
   text(r.section.uppercased()+" · "+r.origin,NSRect(x:58,y:95,width:425,height:24),f("Helvetica",9),olive)
   line(58,125,424,olive.withAlphaComponent(0.8))
   let ix:CGFloat=reversed ? 274:58, ax:CGFloat=reversed ? 58:288
   text("Ingredientes",NSRect(x:ix,y:139,width:210,height:25),f("Baskerville-SemiBold",18),olive)
   let ingredientHeight=measured(r.ingredients,210,f("Baskerville",12),1.5)
   text(r.ingredients,NSRect(x:ix,y:169,width:210,height:ingredientHeight+5),f("Baskerville",12),ink,1.5)
   art(i,NSRect(x:ax,y:170,width:195,height:140))
   let sep=max(CGFloat(327), 180+ingredientHeight)
   line(58,sep,424,olive.withAlphaComponent(0.55))
   text("Preparación",NSRect(x:58,y:sep+12,width:300,height:25),f("Baskerville-SemiBold",18),olive)
   var size:CGFloat=12.3
   let available:CGFloat=590-(sep+44)-(r.note.isEmpty ? 0:58)
   while measured(r.preparation,424,f("Baskerville",size),3)>available && size>10.5 {size -= 0.3}
   let h=measured(r.preparation,424,f("Baskerville",size),3)
   if h>available { print("REVISAR DESBORDAMIENTO \(r.title): \(h) > \(available)") }
   text(r.preparation,NSRect(x:58,y:sep+44,width:424,height:h+5),f("Baskerville",size),ink,3)
   if !r.note.isEmpty {
    let noteY=sep+44+h+13
    line(58,noteY-3,424,rust.withAlphaComponent(0.28))
    let ns="Para revisar: "+r.note
    let nh=measured(ns,420,f("Baskerville-Italic",10.5),1)
    if noteY+nh>605 {print("REVISAR NOTA \(r.title)")}
    text(ns,NSRect(x:58,y:noteY,width:420,height:nh+3),f("Baskerville-Italic",10.5),rust,1)
   }
   text("\(n+1)",NSRect(x:263,y:625,width:30,height:16),f("Baskerville",10),rust)
  } else {
   line(65,75,410,olive.withAlphaComponent(0.6))
   text("Mis recetas",NSRect(x:70,y:94,width:370,height:42),f("Baskerville",28),olive)
   text("Nombre:",NSRect(x:70,y:151,width:100,height:20),f("Baskerville-Italic",13),olive)
   line(135,169,325,olive.withAlphaComponent(0.4))
   for i in 0..<18 {line(70,199+CGFloat(i)*21,390,olive.withAlphaComponent(0.27),0.4)}
   line(65,600,410,olive.withAlphaComponent(0.6))
  }
 }
}
let doc=PDFDocument()
for i in 0..<pages.count {let v=Page(i);let data=v.dataWithPDF(inside:v.bounds);guard let pg=PDFDocument(data:data)?.page(at:0) else {fatalError()};doc.insert(pg,at:i)}
guard doc.write(to:root.appendingPathComponent("recetario-familiar-moderno.pdf")) else {fatalError()}
print("PDF: \(doc.pageCount) páginas")
